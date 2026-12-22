"""The carried ordinary scene's stationary alternatives belong in the Windows manifest."""
from collections import Counter
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZIP_DEFLATED, ZipFile

from server.campaign import Campaign
from server.media import MediaAccess
from server.rules import ROLES
from tools.qa.checkpoint_preflight import _prefix
from tools.release.candidate import include, published_visual_media

ROOT = Path(__file__).resolve().parents[2]
SCENE = "E06.S02"
SHOTS = {SCENE + ".P09": "d", SCENE + ".P10": "v", SCENE + ".P90": "t"}


def relative_paths(letter):
    return {
        "clipUrl": f"assets/visual/clips/e06_wait_fixed_{letter}.json",
        "modelUrl": f"assets/visual/e06_wait_fixed_{letter}.glb",
    }


FIXED = {p for x in SHOTS.values() for p in relative_paths(x).values()}


class CandidateStationaryPlatform(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.campaign = Campaign.from_disk(ROOT)
        cls.episodes = [json.loads(p.read_bytes()) for p in (ROOT / "story/episodes").glob("E*.json")]

    def test_exact_package_delta_and_no_new_development_inputs(self):
        old = {}
        for sid, v in self.campaign.visual.items():
            old[sid] = {k: val for k, val in v.items() if k != "stationaryPlatform"}
        ordinary, old_portraits = published_visual_media({"shots": old}, self.episodes)
        corrected, portraits = published_visual_media({"shots": self.campaign.visual}, self.episodes)
        self.assertEqual(corrected - ordinary, FIXED)
        self.assertEqual(ordinary - corrected, set())
        self.assertEqual(portraits, old_portraits)
        self.assertTrue(all(include(p) and (ROOT / p).is_file() for p in FIXED))
        # A marker on a shot outside the existing host allow-list cannot add files,
        # even if private authored data contains an additional unrelated field.
        row = dict(self.campaign.visual[SCENE + ".P09"], packAll="assets/visual/source-not-exported.glb")
        foreign, _ = published_visual_media({"shots": {"E06.S03.P90": row}}, [])
        self.assertFalse(FIXED & foreign)
        self.assertNotIn(row["packAll"], foreign)

    def test_real_checkpoint_grants_resolve_the_same_exact_paths_after_extraction(self):
        selected, _ = published_visual_media({"shots": self.campaign.visual}, self.episodes)
        # Reproduce just the six approved, relative release members with the
        # real contents. This is not a game ZIP, executable smoke, or screen.
        miniature = io.BytesIO()
        with ZipFile(miniature, "w", ZIP_DEFLATED) as out:
            for p in sorted(FIXED & selected):
                out.writestr("Patrol52/" + p, (ROOT / p).read_bytes())
        count = Counter()
        with TemporaryDirectory() as work, ZipFile(miniature) as file:
            self.assertEqual(set(file.namelist()), {"Patrol52/" + p for p in FIXED})
            file.extractall(work)
            game = Path(work) / "Patrol52"
            for p in FIXED:
                self.assertEqual((game / p).read_bytes(), (ROOT / p).read_bytes())
            for recipe in sorted((ROOT / "story/tests/routes").glob("*.json")):
                route = json.loads(recipe.read_bytes())
                for extended in (False, True):
                    w, rev, _ = _prefix(self.campaign, route, SCENE, extended_cut=extended)
                    if w["flags"]["brace.checked"]:
                        continue
                    access = MediaAccess(game / "assets")
                    for role in ROLES:
                        access.begin(role, rev)
                    for role in ROLES:
                        other = next(r for r in ROLES if r != role)
                        vm = self.campaign.project(
                            SCENE, role, w, {}, lambda p: access.issue(role, p),
                            lambda p: access.cache_key(role, p))
                        for shot in vm["shots"]:
                            letter = SHOTS.get(shot["id"])
                            if letter is None:
                                continue
                            v = shot["visual"]
                            expect = relative_paths(letter)
                            for key, grant in (("clipUrl", v["clipUrl"]), ("modelUrl", v["dressing"]["modelUrl"])):
                                proof = grant.rsplit("/", 1)[1]
                                parsed = access.resolve(role, proof)
                                self.assertIsNotNone(parsed)
                                self.assertEqual(parsed.relative_to(game).as_posix(), expect[key])
                                self.assertIsNone(access.resolve(other, proof))
                                self.assertNotIn(expect[key], str(v))
                            count[shot["id"]] += 1
        self.assertEqual(set(count), set(SHOTS))
        self.assertTrue(all(count[s] >= 2 for s in SHOTS))


if __name__ == "__main__":
    unittest.main()
