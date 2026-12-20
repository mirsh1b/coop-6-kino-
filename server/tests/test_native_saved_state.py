import copy
import json
import tempfile
import unittest
from pathlib import Path

from server.game import _fresh
from server.store import SaveStore
from server.tests.native_saved_state import pair_result


class LastHostReceipts(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "чистый сеанс"
        self.state = _fresh()
        self.state.update(phase="playing", sceneRev=2, elapsedMs=24000)
        self.state["world"]["visited"].append("E01.S01")
        self.state["display"]["confirmed"] = {"denis": 23157, "vera": 23712}
        self.state["seats"]["vera"] = {"nick": "PRIVATE_NAME", "digest": "PRIVATE_TOKEN_DIGEST"}
        self.state["world"]["flags"]["PRIVATE_STORY_FACT"] = True

    def test_absence_and_corruption_never_create_or_repair_files(self):
        r = pair_result(self.root)
        self.assertFalse(self.root.exists())
        self.assertEqual((r["validCopies"], r["sameSnapshot"]), (0, False))
        store = SaveStore(self.root)
        store.write(self.state)
        path = self.root / "session.json"
        body = json.loads(path.read_bytes())
        body["state"]["elapsedMs"] = 0  # altered without a corresponding generation/checksum
        path.write_text(json.dumps(body))
        before = path.read_bytes()
        r = pair_result(self.root)
        self.assertEqual((r["validCopies"], r["replicas"]), (1, {"primary":"invalid", "mirror":"valid"}))
        self.assertEqual(path.read_bytes(), before)

    def test_reports_only_progress_numbers_and_canonical_outcome(self):
        store = SaveStore(self.root)
        self.state["world"]["history"]["E01.C01"] = {"scene":"E01.S01", "sceneRev":2,
            "next":"E01.S02A", "answers":{"denis":"PRIVATE_OPTION", "vera":"PRIVATE_OPTION"},
            "actors":{"denis":"PRIVATE_CAST", "vera":"PRIVATE_CAST"}}
        store.write(self.state)
        r = pair_result(self.root)
        self.assertTrue(r["sameSnapshot"])
        self.assertEqual(r["validCopies"], 2)
        self.assertFalse(r["snapshots"][0]["firstDecisionResolved"])  # not yet an entered outcome
        self.state["world"]["visited"].append("E01.S02A")
        store.write(self.state)
        r = pair_result(self.root)
        self.assertEqual({s["outcomeCode"] for s in r["snapshots"]}, {"E01.S02A"})
        self.assertTrue(all(s["firstDecisionResolved"] for s in r["snapshots"]))
        self.assertNotIn("PRIVATE", json.dumps(r))

    def test_valid_but_different_generations_are_not_mirrored_evidence(self):
        store = SaveStore(self.root)
        store.write(self.state)
        m = self.root / "session.mirror.json"
        previous = m.read_bytes()
        new = copy.deepcopy(self.state)
        new["display"]["confirmed"]["vera"] = 23998
        store.write(new)
        m.write_bytes(previous)
        r = pair_result(self.root)
        self.assertEqual((r["validCopies"], r["sameSnapshot"]), (2, False))
        self.assertEqual([s["generation"] for s in r["snapshots"]], [2, 1])
        self.assertEqual([s["confirmed"]["vera"] for s in r["snapshots"]], [23998, 23712])
