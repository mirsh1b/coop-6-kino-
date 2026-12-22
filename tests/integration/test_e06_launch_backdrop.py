"""Both editions' lawful, per-seat launch tickets, not a screening."""
from collections import Counter
import json
from pathlib import Path
import unittest

from server.campaign import Campaign
from server.media import MediaAccess
from server.rules import ROLES
from tools.qa.checkpoint_preflight import _prefix
from tools.release.candidate import published_visual_media

ROOT = Path(__file__).resolve().parents[2]
SCENE = "E06.S05"
IDS = {f"{SCENE}.P{i:02}" for i in range(7, 11)}
MODEL = "e06_s05_basin.glb"
DRESSING = "e06_quay_outbox.glb"
REPLACED = "e06_launch.glb"


class LaunchBackdrop(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.campaign = Campaign.from_disk(ROOT)

    def test_role_different_history_and_edition_grants(self):
        recipes = sorted((ROOT / "story/tests/routes").glob("*.json"))
        self.assertGreaterEqual(len(recipes), 17)
        count = Counter()
        for recipe in recipes:
            route = json.loads(recipe.read_bytes())
            for extended in (False, True):
                world, rev, _ = _prefix(self.campaign, route, SCENE, extended_cut=extended)
                media = MediaAccess(ROOT / "assets")
                for role in ROLES:
                    media.begin(role, rev)
                for role in ROLES:
                    other = next(r for r in ROLES if r != role)
                    proj = self.campaign.project(
                        SCENE, role, world, {}, lambda p: media.issue(role, p),
                        lambda p: media.cache_key(role, p))
                    count["projections"] += 1
                    for shot in (s for s in proj["shots"] if s.get("kind") == "stage"):
                        visual = shot["visual"]
                        token = visual["modelUrl"].rsplit("/", 1)[1]
                        path = media.resolve(role, token)
                        self.assertIsNotNone(path)
                        self.assertIsNone(media.resolve(other, token))
                        self.assertIsNone(media.resolve(role, visual["modelKey"]))
                        self.assertNotIn(MODEL, repr(visual))
                        self.assertEqual(path.name == MODEL, shot["id"] in IDS)
                        if path.name != MODEL:
                            continue
                        count[shot["id"]] += 1
                        expected_dressing = shot["id"].endswith(("07", "08"))
                        self.assertEqual("dressing" in visual, expected_dressing)
                        if expected_dressing:
                            layer = visual["dressing"]["modelUrl"].rsplit("/", 1)[1]
                            self.assertEqual(media.resolve(role, layer).name, DRESSING)
                            self.assertIsNone(media.resolve(other, layer))
        self.assertEqual(count["projections"], len(recipes) * 4)
        self.assertTrue(all(count[k] for k in IDS))

    def test_portable_file_picks_composite_but_not_unreferenced_source(self):
        episodes = [json.loads(p.read_bytes()) for p in (ROOT / "story/episodes").glob("E*.json")]
        files, _ = published_visual_media({"shots": self.campaign.visual}, episodes)
        for name in (MODEL, DRESSING):
            self.assertIn("assets/visual/" + name, files)
        self.assertNotIn("assets/visual/" + REPLACED, files)


if __name__ == "__main__":
    unittest.main()
