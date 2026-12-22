"""Offline gate before any optional two-client checkpoint run.

CLI performs only preparation and verification. The Python context manager yields
a *new* isolated Game and slot credentials in memory for a separately authorized
runner. Never pass it a user's saves. This module does not run an HTTP listener,
open a browser, start playback, print cookies, or change persistent play state.

    python tools/qa/checkpoint_preflight.py --scene E09.S06 --recipe a
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from dataclasses import dataclass, field
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
from typing import Iterator

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from server import playback_clock as playback_clock_runtime
from server import seat_projection as seat_projection_runtime
from server import catalog_files as catalog_files_runtime
from server import campaign as campaign_runtime, game as game_runtime, rules as rules_runtime, store as store_runtime
from server.campaign import Campaign
from server.game import Game, Reject
from server.rules import ROLES, initial_world
from server.store import SaveStore


class PreflightError(RuntimeError):
    """Sanitized failure; do not attach the underlying session payload."""


@dataclass(frozen=True, repr=False)
class ReadyCheckpoint:
    game: Game = field(repr=False)
    evidence: dict
    _tokens: dict[str, str] = field(repr=False)

    def credential_for(self, role: str) -> str:
        """For this isolated runner's own cookie only. Never log the return value."""
        if role not in ROLES:
            raise PreflightError("unknown role")
        return self._tokens[role]


def _exact_runtime(root: Path) -> None:
    for module in (game_runtime, playback_clock_runtime, seat_projection_runtime, store_runtime, campaign_runtime, catalog_files_runtime, rules_runtime):
        loaded = Path(module.__file__).resolve()
        try:
            same = loaded.read_bytes() == (root / "server" / loaded.name).read_bytes()
        except OSError:
            same = False
        if not same:
            raise PreflightError("run preflight with the exact selected build's server files")


def _prefix(campaign: Campaign, route: dict, target: str, *, extended_cut: bool = False) -> tuple[dict, int, int]:
    """Run only authored rule transitions up to target; never start the film."""
    if target not in campaign.scenes or not campaign.chapter_number(target):
        raise PreflightError("target not a chapter scene")
    world = initial_world()
    if not extended_cut:
        world["flags"]["edition.standard50"] = True
    scene, clock = campaign.start, 0
    visited: set[str] = set()
    while scene != target:
        if not scene or scene in visited:
            raise PreflightError("target not reached by recipe")
        visited.add(scene)
        world["visited"].append(scene)
        raw = campaign.scenes[scene]
        decision = raw.get("decision")
        answers: dict[str, str] = {}
        actors_at_choice = dict(world["actors"])
        if decision:
            key = decision["key"]
            answers = route.get(key, {})
            if not isinstance(answers, dict) or set(answers) != set(ROLES):
                raise PreflightError("recipe incomplete before target")
            order = decision.get("order", "parallel")
            first = "vera" if order == "veraFirst" else "denis"
            for seat in ROLES:
                known = {first: answers[first]} if order != "parallel" and seat != first else {}
                options = campaign.options(scene, seat, world, known)
                if answers[seat] not in {item["id"] for item in options["options"]}:
                    raise PreflightError("recipe answer not allowed before target")
        clock += raw["durationMs"]
        successor = campaign.transition(scene, world, answers)
        if decision:
            world["history"][decision["key"]] = {
                "scene": scene, "answers": dict(answers), "sceneRev": len(visited) + 1,
                "next": successor, "atMs": clock, "actors": actors_at_choice,
            }
        scene = successor
    return world, len(visited), clock


def _verify(campaign: Campaign, directory: Path, assets: Path,
            target: str, tokens: dict[str, str]) -> dict:
    chapter = campaign.scenes[target]["chapter"]
    paths = {
        "primary": directory / "session.json",
        "mirror": directory / "session.mirror.json",
        "chapter": directory / "chapters" / f"{chapter}.json",
    }
    copies = {}
    for kind, path in paths.items():
        try:
            copies[kind] = SaveStore._valid(path)
        except (OSError, ValueError, UnicodeError, KeyError, TypeError):
            raise PreflightError(f"{kind} checkpoint not readable") from None
    primary = copies["primary"]
    for kind, copy in copies.items():
        if copy != primary:
            raise PreflightError(f"{kind} checkpoint differs from primary")
        state = copy["state"]
        if (state.get("scene"), state.get("phase"), state.get("elapsedMs")) != (target, "loading", 0):
            raise PreflightError(f"{kind} checkpoint has the wrong scene or phase")
        if state["world"]["visited"].count(target) != 1:
            raise PreflightError("checkpoint scene history is inconsistent")
    if set(tokens) != set(ROLES) or len(set(tokens.values())) != len(ROLES):
        raise PreflightError("both role credentials must be distinct")
    loaded = Game(campaign, SaveStore(directory), assets)
    for role in ROLES:
        other = next(r for r in ROLES if r != role)
        entry = loaded.s.get("seats", {}).get(role)
        if not isinstance(entry, dict) or not entry.get("digest"):
            raise PreflightError(f"{role} not reserved before restore")
        try:
            identity = loaded.require(tokens[role])
            if identity != role:
                raise PreflightError(f"{role} restored as the wrong role")
            # This is the native recovery snapshot path, without starting a
            # loaded/armed rendezvous or acknowledging any displayed frames.
            snap = loaded.state(tokens[role], fresh=True)
        except Reject:
            raise PreflightError(f"{role} cannot resume") from None
        if not (snap.get("self", {}).get("role") == role
                and snap.get("partner", {}).get("role") == other
                and snap.get("self", {}).get("needsLoad") is True
                and snap.get("scene", {}).get("id") == target
                and snap.get("phase") == "loading"
                and snap.get("elapsedMs") == 0):
            raise PreflightError(f"{role} got the wrong resume snapshot")
    if loaded.s["display"]["confirmed"] or loaded.s["elapsedMs"] != 0:
        raise PreflightError("preflight unexpectedly advanced playback")
    if loaded.store.generation != primary["generation"]:
        raise PreflightError("resume check changed checkpoint generation")
    return {"scene": target, "chapter": chapter, "generation": primary["generation"],
            "primaryVerified": True, "mirrorVerified": True, "chapterVerified": True,
            "nativeReturn": {r: True for r in ROLES}, "elapsedMs": 0, "displayedFrames": 0}


@contextmanager
def prepare(root: Path, scene: str, recipe: str = "a", *, extended_cut: bool = False) -> Iterator[ReadyCheckpoint]:
    """Build and re-open a new temporary slot; discard it after the caller exits."""
    root = Path(root).resolve()
    _exact_runtime(root)
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,20}", recipe):
        raise PreflightError("unknown recipe")
    try:
        # Keep the canonical 17 edit recipes intact. Additional scene QA
        # recipes contain only ordinary answer pairs checked by _prefix.
        file = root / "story" / "tests" / "routes" / f"{recipe}.json"
        if not file.is_file():
            file = root / "tools" / "qa" / "scene_recipes" / f"{recipe}.json"
        route = json.loads(file.read_bytes())
    except (OSError, ValueError, UnicodeError):
        raise PreflightError("recipe not readable") from None
    if not isinstance(route, dict):
        raise PreflightError("invalid recipe")
    campaign = Campaign.from_disk(root)
    world, steps, clock = _prefix(campaign, route, scene, extended_cut=extended_cut)
    with TemporaryDirectory(prefix="p52-checkpoint-preflight-") as work:
        directory = Path(work) / "save"
        assets = root / "assets"
        seed = Game(campaign, SaveStore(directory), assets, extended_cut=extended_cut)
        # Native join is only permitted in lobby. Reserve both before _enter.
        tokens = {r: seed.join({"protocol": Game.VERSION, "nick": f"QA {i + 1}", "role": r})[0]
                  for i, r in enumerate(ROLES)}
        seed.s["world"] = world
        seed.s["sceneRev"] = steps + 1
        seed.s["metrics"]["cinemaMs"] = clock
        seed._enter(scene)
        seed._save(campaign.scenes[scene]["chapter"])
        evidence = _verify(campaign, directory, assets, scene, tokens)
        evidence.update(recipe=recipe, edition="extended" if extended_cut else "standard50", validatedTransitions=steps, prefixAuthoredMs=clock,
                        prefixDecisions=len(world["history"]), playbackStarted=False)
        # The disposable verifier touched only process-local presence. Return a
        # fresh restoration with neither participant seen by this host yet.
        game = Game(campaign, SaveStore(directory), assets, extended_cut=extended_cut)
        if any(value is not None for value in game.seen.values()):
            raise PreflightError("new host was not idle")
        yield ReadyCheckpoint(game, evidence, tokens)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--scene", required=True)
    parser.add_argument("--recipe", default="a")
    parser.add_argument("--extended-cut", action="store_true", help="prepare an archival/legacy route instead of the standard route")
    args = parser.parse_args()
    try:
        with prepare(args.root, args.scene, args.recipe, extended_cut=args.extended_cut) as checkpoint:
            print(json.dumps(checkpoint.evidence, ensure_ascii=False, indent=2))
    except PreflightError as exc:
        parser.exit(1, f"preflight failed: {exc}\n")


if __name__ == "__main__":
    main()
