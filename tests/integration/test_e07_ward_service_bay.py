"""Existing E07 branches keep the same scenery grants on both seats."""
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
SCENE = "E07.S05"
PREFIX = "assets/visual/"
ORIGINAL = ("e07_followup_h1", "e07_followup_h2", "e07_open_ward")
BACKDROP = {f"{SCENE}.P{i:02}": ORIGINAL[(i - 3) // 2] + "_bay.glb" for i in range(3, 9)}


class WardServiceBay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.campaign = Campaign.from_disk(ROOT)

    def test_isolated_witnesses_have_only_their_unchanged_branch_plus_bay(self):
        recipes = sorted((ROOT / "story/tests/routes").glob("*.json"))
        self.assertGreaterEqual(len(recipes), 17)
        # Supplementary ordinary-route proof for the third authored cut;
        # the canonical seventeen cover only the other two at this scene.
        recipes.append(ROOT / "tools/qa/scene_recipes/w701.json")
        count = Counter()
        for recipe in recipes:
            route = json.loads(recipe.read_bytes())
            for extended in (False, True):
                world, rev, _ = _prefix(self.campaign, route, SCENE, extended_cut=extended)
                media = MediaAccess(ROOT / "assets")
                for role in ROLES:
                    media.begin(role, rev)
                for role in ROLES:
                    pair = next(r for r in ROLES if r != role)
                    project = self.campaign.project(
                        SCENE, role, world, {}, lambda p: media.issue(role, p),
                        lambda p: media.cache_key(role, p))
                    count["projections"] += 1
                    seen = []
                    for shot in (s for s in project["shots"] if s.get("kind") == "stage"):
                        visual = shot["visual"]
                        expect = BACKDROP.get(shot["id"])
                        model = visual["modelUrl"].rsplit("/", 1)[1]
                        self.assertIsNotNone(media.resolve(role, model))
                        self.assertIsNone(media.resolve(pair, model))
                        if expect is None:
                            if shot["id"].endswith((".P09", ".P10")):
                                self.assertNotIn("dressing", visual)
                            elif "dressing" in visual:
                                existing = visual["dressing"]["modelUrl"].rsplit("/", 1)[1]
                                self.assertNotIn(media.resolve(role, existing).name, set(BACKDROP.values()))
                            continue
                        bound = visual["dressing"]["modelUrl"].rsplit("/", 1)[1]
                        seen.append(bound)
                        self.assertEqual(media.resolve(role, bound).name, expect)
                        self.assertIsNone(media.resolve(pair, bound))
                        self.assertIsNone(media.resolve(role, visual["dressing"]["modelKey"]))
                        self.assertNotIn(expect, repr(visual))
                        count[shot["id"]] += 1
                    media.begin(role, rev + 1)
                    self.assertTrue(all(media.resolve(role, t) is None for t in seen))
        self.assertEqual(count["projections"], len(recipes) * 4)
        self.assertTrue(all(count[k] for k in BACKDROP))
        self.assertEqual(sum(count[k] for k in BACKDROP), len(recipes) * 4)

    def test_portable_package_has_each_variant_once(self):
        episodes = [json.loads(p.read_bytes()) for p in (ROOT / "story/episodes").glob("E*.json")]
        files, _ = published_visual_media({"shots": self.campaign.visual}, episodes)
        expected = {PREFIX + n + "_bay.glb" for n in ORIGINAL}
        self.assertEqual({f for f in files if f.endswith("_bay.glb") and "/e07_" in f}, expected)
        self.assertFalse({PREFIX + n + ".glb" for n in ORIGINAL} & files)


if __name__ == "__main__":
    unittest.main()
