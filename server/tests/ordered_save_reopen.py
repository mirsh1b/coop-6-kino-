"""Optional cross-build, two-role recovery check. Pass --old-root /path/to/older/checkout.

Creates disposable slots only. Verifies a pending ordered ballot AND unfinished
radio receipt survive a restart and one truncated copy. Clocks and audio receipts
are simulated; requests use the real local host. Not a picture/audio/Radmin pass.
"""
import argparse
import contextlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading

ROLES = ("denis", "vera")
SCENES = ("E01.S04", "E07.S02")  # opposite first speakers, same route recipe
PREFIX = "p52-ordered-save-"


def need(ok, message):
    if not ok:
        raise RuntimeError(message)


def worker(step, checkout, slot, scene, packet):
    # The worker must never alter a real player's slot.
    base = slot.resolve().parent
    need(base.parent == Path(tempfile.gettempdir()).resolve() and base.name.startswith(PREFIX)
         and (base / ".fixture").is_file() and not slot.is_symlink(), "not a disposable slot")
    sys.path.insert(0, str(checkout))
    from server.campaign import Campaign
    from server.game import Game
    from server.main import COOKIE, LANServer
    from server.store import SaveStore, SaveError
    from server.tests.prepare_checkpoint import Peer

    if step == "conflict":
        before = [(slot / f).read_bytes() for f in ("session.json", "session.mirror.json")]
        try:
            SaveStore(slot).load()
        except SaveError:
            after = [(slot / f).read_bytes() for f in ("session.json", "session.mirror.json")]
            need(before == after, "ambiguous replicas modified")
            return {}
        raise RuntimeError("divergent equal-generation saves silently accepted")
    if step == "seed":
        from tools.qa.checkpoint_preflight import prepare
        with prepare(checkout, scene, "a") as cp:
            packet = {"tokens": {r: cp.credential_for(r) for r in ROLES}}
            shutil.copytree(cp.game.store.directory, slot)
    clock = [40000]
    camp = Campaign.from_disk(checkout)
    game = Game(camp, SaveStore(slot), checkout / "assets", lambda: clock[0], lambda: clock[0])
    decision = camp.scenes[scene]["decision"]
    key = decision["key"]
    first = "vera" if decision["order"] == "veraFirst" else "denis"
    second = next(r for r in ROLES if r != first)
    with LANServer(("127.0.0.1", 0), checkout, game) as host, contextlib.ExitStack() as stack:
        thread = threading.Thread(target=host.serve_forever, kwargs={"poll_interval": .01}, daemon=True)
        thread.start()
        stack.callback(thread.join, 2)
        stack.callback(host.shutdown)
        peers = {r: Peer(host.server_port, COOKIE + "=" + packet["tokens"][r]) for r in ROLES}
        for p in peers.values():
            stack.callback(p.http.close)

        def views():
            return {r: p.call("/api/state?relay=1") for r, p in peers.items()}

        q = views()
        rev = q[first]["sceneRev"]
        need(all(v["self"]["role"] == r and v["scene"]["id"] == scene for r, v in q.items()), "seat or scene changed")
        for p in peers.values():
            p.action("loaded", rev=rev)
        if step == "seed":
            for _ in range(90):
                q = views()
                if q[first]["phase"] == "choice":
                    break
                clock[0] += 700
            need(q[first]["phase"] == "choice" and q[second]["decision"] is None, "ordered ballot not reached")
            return dict(packet, rev=rev)
        q = views()
        need(rev == packet["rev"], "checkpoint revision changed")
        if step == "seal":
            vote = q[first]["decision"]["options"][packet.get("index", 0)]["id"]
            peers[first].action("choice", rev=rev, key=key, option=vote)
            q = views()
            need(q[first]["self"]["submitted"] and not q[second]["self"]["submitted"], "first vote not saved")
            return dict(packet, vote=vote, generation=game.store.generation)
        need(step == "resume", "unknown step")
        history = len(game.s["world"]["history"])
        need(q[first]["self"]["submitted"] and not q[second]["self"]["submitted"]
             and game.s["answers"] == {first: packet["vote"]}, "pending ballot not preserved")
        # A resent first vote is idempotent. Completing the second vote must still
        # wait for the real protocol's relay receipt, not just for disk recovery.
        peers[first].action("choice", rev=rev, key=key, option=packet["vote"])
        vote = q[second]["decision"]["options"][0]["id"]
        need(q[first]["self"].get("relayNeedsAck") and q[second]["decision"].get("waitPeerAudio"), "relay not preserved")
        try:
            peers[second].action("choice", rev=rev, key=key, option=vote)
        except ValueError as exc:
            need("409: peer_audio" in str(exc), "unexpected relay response")
        else:
            raise RuntimeError("second vote committed before receipt")
        peers[first].action("relay_done", rev=rev, key=key)
        peers[second].action("choice", rev=rev, key=key, option=vote)
        q = views()
        need(all(v["sceneRev"] == rev + 1 and v["scene"]["id"] != scene for v in q.values())
             and len({v["scene"]["id"] for v in q.values()}) == 1, "did not advance together exactly once")
        ledger = game.s["world"]["history"]
        need(len(ledger) == history + 1 and ledger[key]["answers"] == {first: packet["vote"], second: vote}, "changed vote")
        need((slot / "session.json").read_bytes() == (slot / "session.mirror.json").read_bytes(), "replicas differ")
        return {}


def run(step, checkout, slot, scene, packet=None):
    # Credentials travel only through the private pipe, never in argv or public output.
    args = [sys.executable, "-B", __file__, "--worker", step, str(checkout), str(slot), scene]
    p = subprocess.run(args, input=json.dumps(packet or {}).encode(), capture_output=True, timeout=30)
    need(p.returncode == 0, "ordered recovery failed at " + step)
    return json.loads(p.stdout)


def exercise(old, new):
    with tempfile.TemporaryDirectory(prefix=PREFIX) as tmp:
        base = Path(tmp)
        (base / ".fixture").touch()
        for scene in SCENES:
            start, sealed = base / (scene + "-start"), base / (scene + "-sealed")
            creds = run("seed", old, start, scene)
            shutil.copytree(start, sealed)
            snapshot = run("seal", old, sealed, scene, creds)
            for damaged in (None, "session.json", "session.mirror.json"):
                slot = base / (scene + "-" + str(damaged))
                shutil.copytree(sealed, slot)
                if damaged:
                    p = slot / damaged
                    p.write_bytes(p.read_bytes()[:30])
                run("resume", new, slot, scene, snapshot)
            if scene == SCENES[0]:
                other, mixed = base / "fork", base / "conflict"
                shutil.copytree(start, other)
                twin = run("seal", old, other, scene, dict(creds, index=1))
                need(twin["generation"] == snapshot["generation"] and twin["vote"] != snapshot["vote"], "invalid fork")
                shutil.copytree(sealed, mixed)
                shutil.copyfile(other / "session.mirror.json", mixed / "session.mirror.json")
                run("conflict", new, mixed, scene)
    return {"orderedRestores": 6, "roleRejoins": 12, "relayGatesPreserved": 6,
            "ambiguousForkRefused": True, "acceptedScenes": 0}


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--worker":
        print(json.dumps(worker(sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4]), sys.argv[5], json.load(sys.stdin))))
    else:
        parser = argparse.ArgumentParser(description=__doc__)
        parser.add_argument("--old-root", type=Path, required=True)
        parser.add_argument("--new-root", type=Path, default=Path(__file__).resolve().parents[2])
        args = parser.parse_args()
        print(json.dumps(exercise(args.old_root.resolve(), args.new_root.resolve())))
