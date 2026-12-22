"""A two-seat ordinary route can reload on both sides of the published K2 payoff.

Uses virtual film time, real HTTP packets and temporary local saves; no render or sound claim.
"""
import json
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
from route_probe import run


class LatePayoffReopen(unittest.TestCase):
    def test_vote_boundary_and_subsequent_witness_survive_reload(self):
        recipe = json.loads((ROOT / "story/tests/routes/k2b.json").read_bytes())
        row = run(ROOT, recipe, choice_ms=0, payoff_anchors=("E09.C03", "E10.S01"))
        self.assertEqual(row["verifiedPayoffReopens"], 3)
        self.assertTrue(row["confirmedCleanNewCampaign"])
        self.assertEqual(row["acceptedScenes"], 0)


if __name__ == "__main__":
    unittest.main()
