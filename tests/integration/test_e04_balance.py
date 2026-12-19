import sys,pathlib,math,unittest,copy,json
P=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(P/'tools/art_units'))
from e04_reels import at,produce
from e04_balance import bake
from e04_score import s01
from e04_second import s02,s02_common,extend_encounter
class Gait(unittest.TestCase):
 def test_continuous_stance_even_at_waypoint(self):
  a=s01()[0]['vera'];foot=bake(a,46)
  for side,rows in foot.items():
   for t in (2.1,4.7,7.1,9.4,11.1,15,17.3,20.8,22.55,26.3,28.1):
    before,after=at(rows,t-.001),at(rows,t+.001)
    self.assertLess(math.dist(before,after),.018)
   adjacent=list(zip(rows,rows[1:]));self.assertTrue(any(y[0]-x[0]>.25 and x[1:]==y[1:] for x,y in adjacent))
   self.assertTrue(any(row[3]>.105 for row in rows))
 def test_dry_shelter_and_bench_are_different_until_return(self):
  v=s02();sh=s02_common()
  for name in ('R1','R2'):
   actors,_=extend_encounter(name,sh,v);old=actors['older']
   self.assertEqual(old['root'][0][1:],v[name][0]['older']['root'][-1][1:])
   self.assertLess(math.dist(at(old['root'],26.6)[:2],[-3.12,2.43]),.09)
   self.assertEqual('asya' in actors,name=='R2')
 def test_actual_projected_assets_and_eyes(self):
  unit,reels=produce(P);clipped={k:v for k,v in reels.items() if '_s02_' in k}
  self.assertEqual(len(clipped),10);self.assertEqual(len([v for k,v in reels.items() if '_s01_' in k]),6)
  self.assertTrue(all(v['props']['e04_van']['visible'][0][1]==0 for v in clipped.values()))
  for p,clip in clipped.items():
   self.assertEqual(clip['camera'][0][0],0);self.assertTrue(all(len(x)<=192 for a in clip['actors'].values() for x in a['feet'].values()))
   self.assertTrue((P/p).is_file());self.assertNotIn('when',clip)
