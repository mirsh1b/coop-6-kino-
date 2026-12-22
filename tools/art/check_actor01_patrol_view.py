"""Confirm the existing pilot lens and native costume grant, without rendering."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from server.campaign import Campaign
from server.media import MediaAccess
from tools.qa.checkpoint_preflight import _prefix

ACTOR01_V11 = "44b4d8080a96c6cc2291f8f6e483fa233824174670c4f43705fa70cc57937fb2"
FINAL_V16 = "c1f0971d1859be22e7beec6840db1c8c68ae82e7073772b0ef24336aa9510a80"
TARGET = "E06.S03.P02"


def verify(root, expected):
    root = root.resolve()
    c = Campaign.from_disk(root)
    target = TARGET.rsplit(".", 1)[0]
    route = json.loads((root / "story/tests/routes/a.json").read_bytes())
    for extended in (False, True):
        w, rev, _ = _prefix(c, route, target, extended_cut=extended)
        a = MediaAccess(root / "assets")
        a.begin("vera", rev)
        a.begin("denis", rev)
        v = c.project(target, "vera", w, {}, lambda p: a.issue("vera", p), lambda p: a.cache_key("vera", p))
        opposite = c.project(target, "denis", w, {}, lambda p: a.issue("denis", p), lambda p: a.cache_key("denis", p))
        stage = next(s["visual"] for s in v["shots"] if s["id"] == TARGET)
        assert not any(s["id"] == TARGET for s in opposite["shots"])
        actor = next(k for k in stage["cast"] if k["role"] == "denis")
        assert actor["uniformTier"] == "patrol"
        token = actor["modelUrl"].rsplit("/", 1)[1]
        grant = a.resolve("vera", token)
        assert grant.relative_to(root).as_posix() == "assets/visual/actor01.glb"
        assert hashlib.sha256(grant.read_bytes()).hexdigest() == expected
        assert a.resolve("denis", token) is None
        clip = stage["clipUrl"].rsplit("/", 1)[1]
        assert a.resolve("vera", clip).name == "ce06s03p02.json"
    return {"target": TARGET, "seat": "vera", "legalCuts": 2, "uniform": "patrol", "grantedSha256": expected}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, default=ROOT)
    p.add_argument("--arm", choices=("stock","candidate"), required=True)
    a=p.parse_args()
    print(json.dumps(verify(a.root, ACTOR01_V11 if a.arm=="stock" else FINAL_V16)))
