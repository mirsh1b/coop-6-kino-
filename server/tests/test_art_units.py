"""Separate private chapter artwork reaches normal role projections, never the public directory."""
import json
import tempfile
import unittest
from pathlib import Path
from server.campaign import Campaign
from server.rules import initial_world, StoryError
from server.media import MediaAccess

ROOT = Path(__file__).resolve().parents[2]


class ArtUnits(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "story").mkdir()
        (self.root / "art/units").mkdir(parents=True)
        self.reg = self.root / "art/catalog.json"
        self.unit = self.root / "art/units/E04.json"
        sample = json.loads((ROOT / "shared/example.json").read_text())
        self.first = sample["scenes"][sample["start"]]["shots"]
        self.first[0]["id"], self.first[1]["id"] = "E04.S01.P01", "E04.S01.P02"
        (self.root / "story/campaign.json").write_text(json.dumps(sample))
        self.base = {"schema": 1, "shots": {"E04.S01.P01": {"set":"old", "model":"assets/visual/one.glb"}}}
        self.extra = {"schema": 1, "shots": {"E04.S01.P02": {"set":"added", "model":"assets/visual/two.glb"}}}
        self.reg.write_text(json.dumps(self.base))
        self.unit.write_text(json.dumps(self.extra))

    def test_scoped_unit_and_base_survive_disk_loading_together(self):
        c = Campaign.from_disk(self.root)
        access = MediaAccess(self.root / "assets")
        result = {}
        for seat in ("denis","vera"):
            access.begin(seat, ("example",2,seat))
            result[seat] = c.project(c.start, seat, initial_world(), {},
                lambda p: access.issue(seat,p), lambda p: access.cache_key(seat,p))
        d, v = (result[r]["shots"][0]["visual"] for r in ("denis","vera"))
        self.assertEqual((d["set"],v["set"]), ("old","added"))
        self.assertTrue(all(x["modelUrl"].startswith("/media/") for x in (d,v)))
        self.assertNotEqual(d["modelUrl"],v["modelUrl"])
        self.assertNotIn(v["modelUrl"],str(result["denis"]))
        self.assertNotIn("two.glb",str(result["vera"]))
        self.assertNotIn("art/units",str(result))
        self.assertEqual(json.loads(self.reg.read_text()), self.base)
        self.assertEqual(json.loads(self.unit.read_text()), self.extra)

    def test_conflict_wrong_chapter_schema_and_duplicate_key_fail_closed(self):
        invalid = [
            json.dumps({"schema":1,"shots":{"E04.S01.P01":{}}}),
            json.dumps({"schema":1,"shots":{"E05.S01.P02":{}}}),
            json.dumps({"schema":True,"shots":{"E04.S01.P02":{}}}),
            json.dumps({"schema":2,"shots":{}}),
            json.dumps({"schema":1,"shots":{"E04.S01.P02":[]}}),
            '{"schema":1,"shots":{"E04.S01.P02":{},"E04.S01.P02":{}}}',
        ]
        for body in invalid:
            with self.subTest(body=body):
                self.unit.write_text(body)
                with self.assertRaises(StoryError):Campaign.from_disk(self.root)

    def test_only_unit_and_legacy_no_units_are_supported(self):
        self.reg.unlink()
        (self.root / "art/units/E04.json.bak").write_text("not authored data")
        c = Campaign.from_disk(self.root)
        self.assertEqual(set(c.visual), {"E04.S01.P02"})
        self.unit.unlink()
        self.reg.write_text(json.dumps(self.base))
        self.assertEqual(set(Campaign.from_disk(self.root).visual), {"E04.S01.P01"})

if __name__ == "__main__":
    unittest.main()
