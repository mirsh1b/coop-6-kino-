"""Spoiler-free clock for the committed full-route recipes; no simulated waiting or QA sign-off.
Run: python story/tests/test_route_pacing.py [--discussion-seconds 15]
Two players answer one joint prompt: count that wall interval once, not once per seat.
"""
import argparse
import hashlib
import json
import re
import unittest
from collections import Counter, defaultdict

from route_oracle import BASE, SEATS, World, active_timeline, load, play, ranges_ms, visible


def route_summary(recipe, discussion_ms=15000, root=BASE, *, extended=False):
    if discussion_ms < 0:
        raise ValueError("negative discussion allowance")
    chapters = defaultdict(Counter)
    audible_guests = set()
    participation_chapters = set()

    def visit(scene, world):
        c = chapters[scene["chapter"]]
        # Follow the normal picture for each seat, not alternative cameras. The
        # oracle rejects a gap/overlap or a cut ending before its companion.
        ends = [active_timeline(scene, world, seat)[-1][1] for seat in SEATS]
        c["film_ms"] += max(ends)
        for cue in scene["cues"]:
            if cue.get("lineId") and re.fullmatch(r"g[0-9]{2}", cue.get("speaker", "")):
                if any(visible(cue, world, seat) for seat in SEATS):
                    audible_guests.add(cue["speaker"])
        counted = ranges_ms(scene["edit"].get("participation", {}).get("g02", []))
        c["principal_screen_ms"] += counted
        if counted:
            participation_chapters.add(scene["chapter"])
        c["action_film_ms"] += ranges_ms(scene["edit"]["action"])
        choice = scene.get("decision")
        if choice:
            c["followups" if choice.get("parentKey") else "primary"] += 1
            if scene["edit"].get("decisionAction"):
                c["action_prompts"] += 1
        # The credit cards share a clock, but either personal sequence must cover it.
        credit = []
        for seat in SEATS:
            intervals = [(sh["atMs"], sh["atMs"] + sh["durationMs"])
                         for sh in scene["shots"] if not sh.get("alternate")
                         and (sh.get("insert") or {}).get("kind") == "credits"
                         and visible(sh, world, seat)]
            credit.append(ranges_ms(intervals))
        if credit[0] != credit[1]:
            raise ValueError("role credits differ in duration")
        c["credits_in_film_ms"] += credit[0]

    play(recipe, world=World() if extended else None, root=root, snapshot=visit)
    total = sum(chapters.values(), Counter())
    discussion = (total["primary"] + total["followups"]) * discussion_ms
    return {"chapters": {ep: dict(c) for ep, c in sorted(chapters.items())},
            "film_ms": total["film_ms"], "credits_in_film_ms": total["credits_in_film_ms"],
            "audible_guest_count": len(audible_guests),
            "principal_appearance_chapters": len(participation_chapters),
            "principal_screen_ms": total["principal_screen_ms"],
            "primary": total["primary"], "followups": total["followups"],
            "assumed_discussion_ms": discussion, "projected_ms": total["film_ms"] + discussion,
            "action_film_ms": total["action_film_ms"],
            "action_with_assumed_discussion_ms": total["action_film_ms"] + total["action_prompts"] * discussion_ms}


def report(discussion_ms=15000, root=BASE, *, extended=False):
    manifest, _ = load(root)
    recipes = sorted((root / "tests" / "routes").glob("*.json"))
    if not recipes:
        raise ValueError("no full-route recipes")
    paths = [root / "campaign.json", *(root / ep for ep in manifest["episodes"]), *recipes]
    h = hashlib.sha256()
    for path in paths:
        h.update(path.relative_to(root).as_posix().encode() + b"\0")
        h.update(hashlib.sha256(path.read_bytes()).digest())
    routes = {p.stem: route_summary(json.loads(p.read_bytes()), discussion_ms, root, extended=extended) for p in recipes}
    outcomes = defaultdict(list)
    for name, row in routes.items():
        outcomes[row["projected_ms"]].append(name)
    return {"method": "Authored shared timeline, including credits; one assumption per actual prompt including follow-ups. No measured gameplay or acceptance.",
            "edition": "extended" if extended else "standard",
            "story_and_recipe_sha256": h.hexdigest(), "assumption_per_prompt_ms": discussion_ms,
            "actual_playthrough_ms": None, "recipes_by_projected_ms": dict(sorted(outcomes.items())), "routes": routes}


class RoutePacing(unittest.TestCase):
    def test_primary_and_conditional_clock(self):
        for name, count in (("a", 0), ("k2a", 1)):
            with self.subTest(route=name):
                recipe = json.loads((BASE / "tests" / "routes" / (name + ".json")).read_bytes())
                r = route_summary(recipe)
                self.assertEqual(len(r["chapters"]), 10)
                self.assertEqual((r["audible_guest_count"], r["principal_appearance_chapters"],
                                  r["principal_screen_ms"]), (15, 5, 840000))
                self.assertEqual((r["film_ms"], r["credits_in_film_ms"]), (2400000, 28000))
                self.assertEqual((r["primary"], r["followups"]), (40, count))
                self.assertEqual(r["projected_ms"], 3000000 + count * 15000)
                self.assertEqual(route_summary(recipe, 0)["projected_ms"], r["film_ms"])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--discussion-seconds", type=int, default=15)
    p.add_argument("--detail", action="store_true", help="include per-chapter numbers for each recipe")
    p.add_argument("--extended-cut", action="store_true", help="include the five complete extended-edit scenes")
    opts = p.parse_args()
    if opts.discussion_seconds < 0:
        p.error("discussion seconds must be nonnegative")
    r = report(opts.discussion_seconds * 1000, extended=opts.extended_cut)
    if not opts.detail:
        r.pop("routes")
    print(json.dumps(r, ensure_ascii=False, indent=2))
