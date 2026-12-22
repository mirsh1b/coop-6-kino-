"""Both lawful native grants for one existing shared courtyard lens."""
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
SCENE = "E06.S02"
SHOT = SCENE + ".P90"
MODEL = "e06_s02_transfer_context.glb"
ORIGINALS = {True: "e06_wait_observer", False: "e06_wait_fixed_t"}


class ObserverYard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.campaign = Campaign.from_disk(ROOT)

    def test_both_real_overlay_paths_and_no_other_shot_changed(self):
        cache = Counter()
        recipes = sorted((ROOT / "story/tests/routes").glob("*.json"))
        self.assertGreaterEqual(len(recipes), 17)
        for f in recipes:
            route = json.loads(f.read_bytes())
            for extended in (False, True):
                w, rev, _ = _prefix(self.campaign, route, SCENE, extended_cut=extended)
                model_name = ORIGINALS[w["flags"]["brace.checked"]]
                media = MediaAccess(ROOT / "assets")
                for role in ROLES:
                    media.begin(role, rev)
                for role in ROLES:
                    other = next(r for r in ROLES if r != role)
                    p = self.campaign.project(
                        SCENE, role, w, {}, lambda asset: media.issue(role, asset),
                        lambda asset: media.cache_key(role, asset))
                    cache["projections"] += 1
                    seen = []
                    for s in (s for s in p["shots"] if s.get("kind") == "stage"):
                        v = s["visual"]
                        token = v["modelUrl"].rsplit("/", 1)[1]
                        path = media.resolve(role, token)
                        self.assertIsNotNone(path)
                        self.assertEqual(path.name == MODEL, s["id"] == SHOT)
                        self.assertIsNone(media.resolve(other, token))
                        if s["id"] != SHOT:
                            continue
                        overlay = v["dressing"]["modelUrl"].rsplit("/", 1)[1]
                        clip = v["clipUrl"].rsplit("/", 1)[1]
                        seen.extend((token, overlay, clip))
                        self.assertEqual(media.resolve(role, overlay).name, model_name + ".glb")
                        self.assertEqual(media.resolve(role, clip).name, model_name + ".json")
                        self.assertNotIn(MODEL, repr(v))
                        self.assertIsNone(media.resolve(other, overlay))
                        self.assertIsNone(media.resolve(other, clip))
                        cache[model_name] += 1
                    media.begin(role, rev + 1)
                    self.assertTrue(all(media.resolve(role, t) is None for t in seen))
        self.assertEqual(cache["projections"], len(recipes) * 4)
        self.assertTrue(all(cache[n] for n in ORIGINALS.values()))

    def test_portable_selects_new_stage_without_removing_shared_original(self):
        episodes = [json.loads(p.read_bytes()) for p in (ROOT / "story/episodes").glob("E*.json")]
        files, _ = published_visual_media({"shots": self.campaign.visual}, episodes)
        required = {"assets/visual/e06_shelter.glb", "assets/visual/" + MODEL,
                    "assets/visual/e06_wait_observer.glb", "assets/visual/clips/e06_wait_observer.json"}
        self.assertTrue(required <= files)


if __name__ == "__main__":
    unittest.main()
