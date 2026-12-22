"""Every published E04 lens must match its actual authoring source."""
import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/art_units'))
from e04_final_pharmacy import produce as pharmacy
from e04_final_cabin import produce as cabin
from e04_final_shelter_route import CAMS as shelter_lenses
from e04_duty_close import CAMS as duty_lenses


class AuthoredLenses(unittest.TestCase):
    def test_all_sourced_cameras_match_independent_published_clips(self):
        tracks = json.loads((ROOT / 'tools/art_units/e04_lenses.json').read_text())['tracks']
        expected = {}
        for shot, row in tracks.items():
            stem = 'e04_' + shot.lower().replace('.', '_')
            if 'variantTracks' in row:
                for variant, authored in row['variantTracks'].items():
                    expected[stem + '_' + variant.lower()] = authored['camera']
            else:
                expected[stem] = row['camera']
        # The final two scenes are authored by their own generators. Never skip
        # them or treat the published camera itself as the reference data.
        for producer in (pharmacy, cabin):
            for name, clip in producer(ROOT)[1].items():
                stem = pathlib.Path(name).stem
                self.assertNotIn(stem, expected)
                expected[stem] = clip['camera']

        # S05 has two more pairs after the cabin: the shelter and the duty desk.
        # Both published scores use these exact source constants, not the clip JSON.
        for pair in (shelter_lenses, duty_lenses):
            for number, camera in pair.items():
                stem = 'e04_e04_s05_p%02d' % number
                self.assertNotIn(stem, expected)
                expected[stem] = camera

        clips = {p.stem: p for p in (ROOT / 'assets/visual/clips').glob('e04_e04_s*_p*.json')}
        self.assertEqual(clips.keys(), expected.keys())
        for stem, p in clips.items():
            with self.subTest(clip=stem):
                clip = json.loads(p.read_bytes())
                camera = clip['camera']
                self.assertEqual(expected[stem], camera)
                self.assertTrue(all(len(r) == 8 for r in camera))
                ticks = [r[0] for r in camera]
                self.assertEqual(ticks, sorted(set(ticks)))
                self.assertEqual((ticks[0], ticks[-1]), (0, clip['duration']))
