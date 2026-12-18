import json
import tempfile
import unittest
from pathlib import Path

from server.campaign import Campaign
from server.rules import initial_world, StoryError

ROOT = Path(__file__).resolve().parents[2]


class BranchProjection(unittest.TestCase):
    def setUp(self):
        self.fixture = json.loads((ROOT / "shared/example.json").read_text())
        self.c = Campaign(self.fixture)
        self.w = initial_world()
        self.id = self.c.start

    def test_allowed_recipient_only_and_no_outcomes_or_ordered_data(self):
        parse = lambda role: self.c.project(self.id, role, self.w, {}, lambda _: "/media/opaque")
        d, v = parse("denis"), parse("vera")
        self.assertNotEqual(d["shots"][0]["id"], v["shots"][0]["id"])
        self.assertEqual(len(d["cues"]), 1)
        self.assertEqual(v["cues"], [])
        self.assertNotIn("outcomes", d)
        self.assertNotIn("decision", v)
        self.assertNotIn("visibility", d["shots"][0])

    def test_all_four_combinations_apply_one_outcome(self):
        for d in ("a", "b"):
            for v in ("a", "b"):
                w = initial_world()
                self.assertEqual(self.c.transition(self.id, w, {"denis": d, "vera": v}), "TEST.END")
                self.assertIs(w["flags"]["testMatched"], d == v == "a")

    def test_parallel_options_do_not_reveal_answer_through_disappearance(self):
        ds = self.c.scenes[self.id]["decision"]
        ds["vera"]["options"][1]["when"] = {"eq": ["answer.denis", "a"]}
        baseline = self.c.options(self.id, "vera", self.w, {})
        self.assertEqual(baseline, self.c.options(self.id, "vera", self.w, {"denis": "a"}))
        ds["order"] = "denisFirst"
        self.assertIsNone(self.c.options(self.id, "vera", self.w, {}))
        self.assertEqual(len(self.c.options(self.id, "vera", self.w, {"denis": "a"})["options"]), 2)

    def test_disk_manifest_and_rejected_missing_destination(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp) / "story"
            t.mkdir()
            (t / "campaign.json").write_text(json.dumps({"schema":1,"start":self.id,"episodes":["ep.json"]}))
            (t / "ep.json").write_text(json.dumps({"schema":1,"scenes":self.c.scenes}))
            self.assertEqual(Campaign.from_disk(t.parent).start, self.id)
            self.c.scenes[self.id]["outcomes"][0]["next"] = "ABSENT"
            (t / "ep.json").write_text(json.dumps({"schema":1,"scenes":self.c.scenes}))
            with self.assertRaises(StoryError):
                Campaign.from_disk(t.parent)
