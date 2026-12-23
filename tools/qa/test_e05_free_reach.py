"""The opening free reach must not tunnel through its own torso before the real film pickup."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'tools/qa'))
sys.path.insert(0, str(ROOT/'tools/art_units'))
from hand_pose_inputs import collect
from e05_s04_transfer_open import opening


class FreeReachTest(unittest.TestCase):
    def test_authored_handover_both_cameras(self):
        hand = opening()[0]['vera']['hands']['r']
        self.assertEqual(hand['keys'][0][-1], 0)
        self.assertEqual(next(k for k in hand['keys'] if k[0] == 3.92), [3.92, 3.144, -.762, 1.015, 1])
        for n in (1, 2):
            c = json.loads((ROOT/f'assets/visual/clips/e05_s04_transfer_{n}.json').read_bytes())
            self.assertEqual(c['actors']['vera']['hands']['r'], hand)
            self.assertEqual(c['duration'], 19)
            self.assertEqual(c['clock'], 'shot')

    @unittest.skipUnless(shutil.which('node'), 'production Three.js needs Node')
    def test_first_3920ms_both_tickets(self):
        m = collect(ROOT, ['a'])
        self.assertFalse(m['incomplete'])
        m['rows'] = [r for r in m['rows'] if r['shot']['id'] in ('E05.S04.P01','E05.S04.P02')]
        self.assertEqual({r['seat'] for r in m['rows']}, {'denis','vera'})
        # Only the free approach is under test. Clock=shot means the original
        # 0..3.92 s track plays verbatim, not rescaled to this observation span.
        for r in m['rows']:
            self.assertEqual(r['shot']['atMs'], 0)
            r['shot']['durationMs'] = 3920
        with tempfile.TemporaryDirectory() as d:
            inp, out = Path(d)/'in.json', Path(d)/'out.json'
            inp.write_text(json.dumps(m))
            subprocess.run(['node', str(ROOT/'tools/qa/hand_pose_scan.mjs'), str(inp), str(out),
                            '--root='+str(ROOT), '--step=.04', '--torso=true'], check=True, capture_output=True)
            q = json.loads(out.read_bytes())
        self.assertFalse(q['errors']); self.assertEqual(q['seatShots'], 2)
        for v in q['shots']:
            self.assertGreaterEqual(v['frames'],98)
            self.assertIn('wristDeflectionDeg',v['peaks'])
            self.assertFalse(any(c['kind']=='ownTorsoSkinMm' and c['actor']=='vera' and c['hand']=='r' for c in v['candidates']))

if __name__ == '__main__':
    unittest.main()
