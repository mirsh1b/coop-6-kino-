"""Both legal E05 role cameras share a physical performer, not interchangeable tickets."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools' / 'art_units'))
sys.path.insert(0, str(ROOT / 'tools' / 'qa'))
from hand_pose_inputs import collect
from e05_s04_transfer_close import final, mid


def clip(n):
    return json.loads((ROOT / f'assets/visual/clips/e05_s04_transfer_{n}.json').read_bytes())


class SillClearanceTest(unittest.TestCase):
    def test_seam_grants_feet_and_bake(self):
        middle, close = mid()[0]['vera'], final()[0]['vera']
        for n in (3, 4, 5, 6):
            c = clip(n)
            self.assertEqual(c['actors']['vera'], middle if n < 5 else close)
        self.assertNotEqual(clip(5)['camera'], clip(6)['camera'])
        self.assertIn('transfer_timebound', clip(5)['props'])
        self.assertNotIn('transfer_timebound', clip(6)['props'])
        self.assertNotIn('transfer_duty_face', clip(5)['props'])
        self.assertIn('transfer_duty_face', clip(6)['props'])
        self.assertEqual(middle['root'][-1][1:], close['root'][0][1:])
        self.assertEqual(close['root'][-1], [17, 3.77, .68, 63])
        marks = {'l': [3.87654, .79548, .074], 'r': [3.74991, .5929, .074]}
        for side, mark in marks.items():
            self.assertEqual(middle['feet'][side][-1][1:], close['feet'][side][0][1:])
            self.assertEqual(close['feet'][side][-1][1:], mark)
            for performer in (middle, close):
                track = performer['feet'][side]
                for a, b in zip(track, track[1:]):
                    if a[3] == b[3] == .074:
                        self.assertEqual(a[1:3], b[1:3], 'sliding planted foot')

    @unittest.skipUnless(shutil.which('node'), 'production Three.js needs Node')
    def test_two_independent_projected_suits_have_no_deep_hand_entry(self):
        manifest = collect(ROOT, ['a'])
        self.assertFalse(manifest['incomplete'])
        manifest['rows'] = [r for r in manifest['rows'] if r['shot']['id'] in ('E05.S04.P05','E05.S04.P06')]
        self.assertEqual({r['seat'] for r in manifest['rows']}, {'denis','vera'})
        with tempfile.TemporaryDirectory() as d:
            src, dst = Path(d)/'in.json', Path(d)/'out.json'
            src.write_text(json.dumps(manifest))
            subprocess.run(['node', str(ROOT/'tools/qa/hand_pose_scan.mjs'), str(src), str(dst),
                            '--root='+str(ROOT), '--step=.125', '--torso=true'], check=True, capture_output=True)
            report = json.loads(dst.read_bytes())
        self.assertFalse(report['errors'])
        self.assertTrue(report['torsoSkin'])
        self.assertEqual(report['seatShots'], 2)
        for view in report['shots']:
            self.assertGreaterEqual(view['frames'], 136)
            self.assertIn('wristDeflectionDeg', view['peaks'])
            bad = [v for v in view['candidates'] if v['kind']=='ownTorsoSkinMm' and v['actor']=='vera']
            self.assertEqual(bad, [], 'more than 12 mm inside own deformed torso')


if __name__ == '__main__':
    unittest.main()
