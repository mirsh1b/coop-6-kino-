import json
import unittest
from pathlib import Path
from server.court_surround import city_for

ROOT=Path(__file__).resolve().parents[2]
class TerminalContinuity(unittest.TestCase):
    def test_only_exact_six_approaches_receive_the_common_exterior(self):
        shots=json.loads((ROOT/'art/units/E07.json').read_text())['shots']
        added={'model':'assets/visual/e07_airfield_atmosphere.glb'}
        for n in range(3,9):
            key=f'E07.S05.P{n:02d}';row=shots[key]
            self.assertEqual(city_for(key,row),added)
            self.assertIsNone(city_for('E07.S04.P07',row))
            for bad in ({'model':'assets/visual/e06_launch.glb'},{'dressing':added},{'set':'office'}):
                self.assertIsNone(city_for(key,{**row,**bad}))
            nextrow=shots['E07.S05.P'+('09' if n%2 else '10')]
            self.assertEqual(nextrow['dressing'],added)
            before=json.loads((ROOT/row['clip']).read_text())['camera'][-1][1:]
            after=json.loads((ROOT/nextrow['clip']).read_text())['camera'][0][1:]
            self.assertEqual(before,after)
        for key,row in shots.items():
            if key not in [f'E07.S05.P{n:02d}' for n in range(3,9)]:
                self.assertIsNone(city_for(key,row))

if __name__=='__main__':unittest.main()
