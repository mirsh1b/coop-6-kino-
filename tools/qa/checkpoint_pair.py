"""Private, disposable two-browser review of an already reachable scene.

Run from a development checkout; never uses a real player's saves. Supply a
fresh directory outside the checkout for evidence. A successful exit confirms
a technical traversal, not review of the film by eyes and ears.
"""
from __future__ import annotations

import argparse
import asyncio
from contextlib import contextmanager
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
from types import SimpleNamespace


@contextmanager
def private_profiles(checkpoint, origin, revision, target):
    """duo requires two Playwright storage states. Keep them out of evidence."""
    from server.main import COOKIE
    from urllib.parse import urlsplit
    with tempfile.TemporaryDirectory(prefix="p52-pair-profiles-") as directory:
        folder = Path(directory)
        (folder / "checkpoint.json").write_text(json.dumps({
            "build": revision, "scene": target, "retailReopenAtMs": [0, 0],
        }), encoding="utf-8")
        for role in ("denis", "vera"):
            state = {"cookies": [{
                "name": COOKIE, "value": checkpoint.credential_for(role),
                "domain": urlsplit(origin).hostname, "path": "/", "expires": -1,
                "httpOnly": True, "secure": False, "sameSite": "Strict",
            }], "origins": []}
            (folder / (role + ".json")).write_text(json.dumps(state), encoding="utf-8")
        yield folder


def target_plan(root, name, raw, private_dir):
    """Use the legal recipe's two votes, but only for the target scene.

    film.drive correctly requires every serialized key to be visited at finish;
    feeding it the whole campaign would misclassify a one-scene review.
    """
    import re
    if not isinstance(name, str) or not re.fullmatch(r"[a-z0-9]{1,16}", name):
        raise ValueError("invalid QA recipe")
    decision = raw.get("decision")
    if not decision:
        return None
    path = root / "story/tests/routes" / (name + ".json")
    if not path.is_file():
        path = root / "tools/qa/scene_recipes" / (name + ".json")
    key = decision["key"]
    pair = json.loads(path.read_bytes()).get(key)
    if not isinstance(pair, dict) or set(pair) != {"denis", "vera"} or not all(isinstance(v, str) for v in pair.values()):
        raise ValueError("targeted choice missing in this QA recipe")
    out = private_dir / "target-plan.json"
    out.write_text(json.dumps({key: pair}), encoding="utf-8")
    return out

def run(args):
    root, output = args.root.resolve(), args.output.resolve()
    if output == root or root in output.parents or output.exists():
        raise ValueError("use a new evidence directory outside the checkout")
    for folder in (root, root / "tools/qa", root / "tests/integration"):
        sys.path.insert(0, str(folder))
    from checkpoint_preflight import prepare
    from server.main import LANServer
    import film
    revision = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
    if subprocess.check_output(["git","-C",str(root),"status","--porcelain","--",
                                "server","client","story","shared","assets","audio","art/catalog.json","art/units"], text=True).strip():
        raise ValueError("uncommitted game materials: cannot attribute review to HEAD")
    cut = {"extended_cut": True} if getattr(args, "extended_cut", False) else {}
    with prepare(root, args.scene, args.recipe, **cut) as ready:
        with LANServer(("127.0.0.1", 0), root, ready.game) as server:
            host = threading.Thread(target=server.serve_forever, daemon=True)
            host.start()
            origin = f"http://127.0.0.1:{server.server_port}"
            try:
                with private_profiles(ready, origin, revision, args.scene) as profiles:
                    opts = SimpleNamespace(
                        origin=origin, build=revision, output=output, checkpoint=profiles,
                        only_scene=args.scene, capture=args.capture, mode="targeted film",
                        native_diagnostics=getattr(args,"native_diagnostics",False),
                        browser=args.browser, indices=(), width=args.width, height=args.height,
                        load_timeout=args.load_timeout, budget_seconds=args.budget_seconds,
                        stall_seconds=args.stall_seconds, film_driver=film.drive,
                        last_option=False, live_choices=False,
                        plan=target_plan(root, args.recipe, ready.game.c.scenes[args.scene], profiles),
                    )
                    report = asyncio.run(film.duo.run(opts))
            finally:
                server.shutdown()
                host.join(timeout=5)
    done = bool(report.get("film", {}).get("endedOnBoth") or
                report.get("targetedReview", {}).get("leftOnBoth"))
    if report.get("initialScene") != args.scene or not done or report.get("runtimeErrors"):
        raise RuntimeError("paired target traversal incomplete; inspect technical.json")
    print("Paired target traversed; no automatic A/V acceptance.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--scene", required=True)
    p.add_argument("--recipe", default="a")
    p.add_argument("--browser", required=True)
    p.add_argument("--native-diagnostics", action="store_true", help="measure isolated host, callback and native High stage timings; does not drive the clock")
    p.add_argument("--extended-cut", action="store_true", help="specifically review a legacy extended route; the default mirrors a new game")
    p.add_argument("--capture", action="store_true")
    p.add_argument("--width", type=int, default=1280)
    p.add_argument("--height", type=int, default=720)
    p.add_argument("--load-timeout", type=int, default=100)
    p.add_argument("--stall-seconds", type=int, default=75)
    p.add_argument("--budget-seconds", type=int, default=240)
    run(p.parse_args())
