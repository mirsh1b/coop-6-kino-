"""A single pair follows physical trajectories; no prefabricated animation or cross-cut reset."""
import sys,json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'tools/art_support'))
from e05_perform import produce,lookup,M,L,PIV
class Gloves(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows,cls.clips=produce(7)
        cls.c=lambda self,n:self.clips[self.rows[f'E05.S07.P{n:02}']['clip']]
    def test_all_eight_seat_tickets_are_the_authored_numbers_and_time(self):
        actual=json.loads((ROOT/'art/units/E05.json').read_text())['shots'];self.assertEqual(len(self.rows),8)
        for sid,rec in self.rows.items():
            self.assertEqual(actual[sid],rec);self.assertEqual(self.clips[rec['clip']],json.loads((ROOT/rec['clip']).read_text()))
        for i in [1,3,5,7]:self.assertNotEqual(self.c(i)['camera'],self.c(i+1)['camera'])
        self.assertEqual(sum(self.c(i)['duration'] for i in [1,3,5,7]),60)
    def test_real_glove_origins_tracking_and_bag_release(self):
        a,b,c,last=[self.c(i) for i in (1,3,5,7)]
        self.assertEqual(set(k for k in a['props'] if k.startswith('mitten_')),{'mitten_l','mitten_r'})
        self.assertLess(lookup(a['props']['mitten_l']['visible'],10)[0],.1)
        self.assertGreater(lookup(a['props']['mitten_r']['visible'],10)[0],.9)
        self.assertLess(lookup(b['props']['mitten_l']['visible'],6)[0],.1)
        self.assertGreater(lookup(b['props']['mitten_l']['visible'],11)[0],.9)
        for n in ('mitten_l','mitten_r'):
            row=last['props'][n];self.assertTrue(any(x['actor']==M and x['hand']=='r' for x in row['holdChain']))
            self.assertEqual(lookup(row['visible'],2)[0],1);self.assertEqual(lookup(row['visible'],4)[0],0)
            q=lookup(row['transform'],4);pos=[x+y for x,y in zip(PIV[n],q[:3])]
            self.assertLess(sum((x-y)**2 for x,y in zip(pos,(1.16,-.08,.94)))**.5,.04)
        self.assertEqual(set(x['actor'] for x in last['props']['pencil']['holdChain']),{L,M})
    def test_entrance_matches_both_previous_world_positions(self):
        old_rows,old_clips=produce(6);before=old_clips[old_rows['E05.S06.P07']['clip']]
        after=self.c(1)
        for r,v in before['actors'].items():self.assertEqual(v['root'][-1][1:],after['actors'][r]['root'][0][1:])
        self.assertEqual(before['props']['tea_cup']['transform'][-1][1:],after['props']['tea_cup']['transform'][0][1:])
