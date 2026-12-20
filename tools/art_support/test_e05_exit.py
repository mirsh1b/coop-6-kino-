"""Last cut: real source assets, three independent records, persistent possession, morphing one original garment, actual exit."""
import json,sys,math,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'tools/art_support'))
from e05_perform import D,V,L,M,Z,lookup,produce,location,EXTRA10
from e05_s10 import score
class FinalRoom(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.rows,cls.clips=produce(10);cls.a,cls.p,_,_=score()
 def clip(self,i):return self.clips[self.rows[f'E05.S10.P{i:02}']['clip']]
 def test_original_rigs_and_exact_externals_and_both_lenses(self):
  canonical=json.loads((ROOT/'art/units/E05.json').read_text())['shots'];self.assertEqual(len(self.rows),8)
  for s,r in self.rows.items():
   self.assertEqual(canonical[s],r);self.assertEqual(r['dressing']['model'],'assets/visual/e05_hall_receipts.glb')
   self.assertEqual(json.loads((ROOT/r['clip']).read_text()),self.clips[r['clip']]);self.assertEqual(set(x['role'] for x in r['cast']),{D,V,L,M,Z})
  for i in [1,3,5,7]:self.assertNotEqual(self.clip(i)['camera'],self.clip(i+1)['camera'])
  old,j=produce(9);last=j[old['E05.S09.P08']['clip']]
  for r,q in last['actors'].items():self.assertEqual(q['root'][-1][1:],self.clip(1)['actors'][r]['root'][0][1:])
  self.assertEqual(last['actors'][Z]['hands']['l']['keys'][-1][1:],self.clip(1)['actors'][Z]['hands']['l']['keys'][0][1:])
  self.assertEqual(sum(self.clip(i)['duration'] for i in [2,4,6,8]),60)
 def test_three_separate_owners_and_continuous_writing_marks(self):
  marks=['new_mark_m','mark_lev','mark_z'];paper=['fresh_receipt','common_form','card_vera'];windows=[(4.90,5.48),(14.88,15.36),(25.42,25.9)]
  for sign,form,(t0,t1) in zip(marks,paper,windows):
   self.assertEqual(lookup(self.p[sign]['visible'],t0),[0]);self.assertEqual(lookup(self.p[sign]['visible'],t1),[1])
   for t in (t1,11,24,52):self.assertLess(math.dist(location(self.p,form,t),location(self.p,sign,t)),.008)
  self.assertGreater(abs(location(self.p,'fresh_receipt',0)[1]-location(self.p,'card_denis',0)[1]),.13)
  self.assertEqual(location(self.p,'card_denis',0),location(self.p,'card_denis',60))
  self.assertGreater(lookup(self.p['fresh_receipt']['transform'],10.2)[4],179)
  self.assertEqual(sum(k.startswith('thimble') for k in self.p),1)
 def test_only_one_garment_one_bag_and_one_retained_palm(self):
  chain=self.p['thimble']['holdChain'];self.assertEqual([(h['actor'],h['hand']) for h in chain],[(Z,'l')]);self.assertEqual(lookup(chain[0]['weight'],0),[1]);self.assertEqual(lookup(chain[0]['weight'],60),[1])
  for sec in (0,10,26,38,43,50,59):self.assertGreater(lookup(self.a[Z]['hands']['l']['keys'],sec)[3],.95)
  m=self.p['wool_coat']['morph']['worn'];self.assertEqual(lookup(m,40),[0]);self.assertGreater(lookup(m,43.6)[0],.45);self.assertEqual(lookup(m,50),[1])
  for t in (46,50,53,56,59):
   x,y,z=location(self.p,'wool_coat',t);r=lookup(self.a[Z]['root'],t,True);self.assertLess(math.hypot(x-r[0],y-r[1]),.04)
  c=self.p['bag_zip']['morph']['closed'];self.assertEqual(lookup(c,44.5),[0]);self.assertEqual(lookup(c,46.7),[1])
  for g in ('mitten_l','mitten_r'):
   for t in (0,39,48,54,60):
    self.assertEqual(lookup(self.p[g]['visible'],t),[0]);b=location(self.p,'cloth_bag',t);a=location(self.p,g,t);self.assertAlmostEqual(a[0],b[0]);self.assertAlmostEqual(a[1],b[1]);self.assertLess(a[2]-b[2],.15)
 def test_same_sill_and_two_people_through_the_real_public_opening(self):
  self.assertEqual(location(self.p,'tea_cup',0),location(self.p,'tea_cup',60));self.assertGreater(location(self.p,'tea_cup',45.61)[2],location(self.p,'tea_cup',0)[2]+.16)
  door=self.p['hall_door']['transform'];self.assertEqual(lookup(door,0)[5],0);self.assertLess(lookup(door,8.9)[5],-72);self.assertEqual(lookup(door,57)[5],lookup(door,9)[5])
  for actor in (D,V,Z):
   path=self.a[actor]['root'];last=lookup(path,48,True);self.assertLess(last[1],3.5);self.assertGreater(lookup(path,59.9,True)[1],4.6)
   passed=False
   for i in range(480,600):
    cur=lookup(path,i/10,True)
    if last[1]<=3.59<cur[1]:self.assertTrue(1.7<cur[0]<2.93,actor);passed=True
    last=cur
   self.assertTrue(passed)
