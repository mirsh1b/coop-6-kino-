"""Cross-build file compatibility, not a graphics, sound or Radmin test.

Pass an extracted older checkout via --old-root (including its published
server, story and catalogue files); --new-root defaults to this checkout.
Each executable is launched separately with its normal clock. The two HTTP
seats use only an isolated QA campaign created here. No personal save paths,
cookies or game content are accepted or emitted. Never set startReady or
send fabricated compositor acknowledgements: use the protocol-v1 fallback.
"""
from __future__ import annotations

import argparse
import contextlib
import json
import queue
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from server.tests.prepare_checkpoint import Peer, ROLES
from server.tests.native_saved_state import pair_result


def require(condition, label):
    if not condition:
        raise RuntimeError(label)


@contextlib.contextmanager
def host(root, directory):
    p = subprocess.Popen(
        [sys.executable, "-B", "-u", str(root / "server/main.py"), "--bind", "127.0.0.1",
         "--port", "0", "--no-browser", "--data-dir", str(directory)],
        cwd=root, stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.DEVNULL,
    )
    try:
        lines = queue.Queue()
        threading.Thread(target=lambda: lines.put(p.stdout.readline()), daemon=True).start()
        try:
            line = lines.get(timeout=12)
        except queue.Empty:
            raise RuntimeError("QA host did not start in time") from None
        port = re.search(rb"http://127\.0\.0\.1:(\d+)/", line)
        require(port, "QA host did not report a loopback port")
        yield int(port[1])
    finally:
        p.terminate()
        try:
            p.wait(4)
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait()
        p.stdout.close()
        p.stderr.close()


@contextlib.contextmanager
def seats(port, cookies=None):
    peers = {role: Peer(port, (cookies or {}).get(role, "")) for role in ROLES}
    try:
        yield peers
    finally:
        for peer in peers.values():
            peer.http.close()


def state(peers):
    return {role: peer.call("/api/state") for role, peer in peers.items()}


def wait_for_ballot(peers):
    end = time.monotonic() + 90
    while time.monotonic() < end:
        views = state(peers)
        if all(v["phase"] == "choice" and v["decision"] for v in views.values()):
            return views
        time.sleep(.25)
    raise RuntimeError("The opening did not reach a shared ballot")


def exercise(old, new):
    with tempfile.TemporaryDirectory(prefix="p52-two-builds-") as tmp:
        base, restored = Path(tmp) / "old", Path(tmp) / "copy"
        with host(old, base) as port, seats(port) as peers:
            for role, peer in peers.items():
                peer.call("/api/join", {"protocol": 1, "role": role, "nick": "QA " + role})
                peer.action("ready", value=True)
            rev = state(peers)["denis"]["sceneRev"]
            for peer in peers.values():
                peer.action("loaded", rev=rev)
            views = wait_for_ballot(peers)
            first = views["denis"]["decision"]
            scene_id = views["denis"]["scene"]["id"]
            actors = {r: v["self"]["character"] for r, v in views.items()}
            peers["denis"].action("choice", rev=rev, key=first["key"], option=first["options"][0]["id"])
            require(state(peers)["denis"]["self"]["submitted"], "First seat's answer was not saved")
            cookies = {role: peer.cookie for role, peer in peers.items()}
        # No writes to the older host's source; absence of the primary in
        # the second branch checks that the independently stored mirror works.
        for backup_only in (False, True):
            destination = restored / ("mirror" if backup_only else "pair")
            shutil.copytree(base, destination)
            if backup_only:
                (destination / "session.json").unlink()
            with host(new, destination) as port, seats(port, cookies) as peers:
                views = state(peers)
                require(all(v["phase"] == "choice" and v["sceneRev"] == rev and
                            v["scene"]["id"] == scene_id and v["self"]["role"] == role and
                            v["self"]["character"] == actors[role] for role, v in views.items()), "Restored seat/cut mismatch")
                require(views["denis"]["self"]["submitted"] and not views["vera"]["self"]["submitted"],
                        "Saved partial vote lost or duplicated")
                for peer in peers.values():
                    peer.action("loaded", rev=rev)
                second = state(peers)["vera"]["decision"]
                require(second["key"] == first["key"], "Ballot identity changed on restore")
                peers["vera"].action("choice", rev=rev, key=second["key"], option=second["options"][0]["id"])
                done = state(peers)
                require(all(v["sceneRev"] == rev+1 and v["scene"]["id"] != scene_id and
                            v["scene"]["id"] == done["denis"]["scene"]["id"] for v in done.values()), "Ballot did not advance exactly once")
            report = pair_result(destination)
            require(report["validCopies"] == 2 and report["sameSnapshot"] and
                    all(s["firstDecisionResolved"] for s in report["snapshots"]), "Copies disagree on committed outcome")
    return {"twoIndependentHTTPSeats": True, "oldHostPartialBallot": True,
            "restoredFromPairAndMirrorAlone": True, "bothSeatIdentitiesAndVotesPreserved": True,
            "advancedOnceWithMatchingReplicas": True, "acceptedScenes": 0}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--old-root", type=Path, required=True)
    cli.add_argument("--new-root", type=Path, default=Path(__file__).resolve().parents[2])
    args = cli.parse_args()
    print(json.dumps(exercise(args.old_root.resolve(), args.new_root.resolve()), sort_keys=True))
