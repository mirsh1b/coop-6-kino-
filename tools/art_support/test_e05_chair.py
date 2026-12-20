"""E05 reading room, third minute: private performances, physical rail and buttons, no acknowledgement simulation."""
import json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'tools/art_support'))
from e05_perform import D,V,L,M,Z,lookup,produce,location,EXTRA
from e05_s08 import score
class Chair(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.rows,cls.clips=produce(8);cls.a,cls.p,_,_=score()
 def clip(self,n):
  return self.clips[self.rows[f'E05.S08.P{n:02}']['clip']]
 def test_physical_gated_room_and_eye_lines_are_present(self):
  active=json.loads((ROOT/'art/units/E05.json').read_text())['shots'];self.assertEqual(len(self.rows),8)
  for s,r in self.rows.items():
   self.assertEqual(active[s],r);self.assertEqual(json.loads((ROOT/r['clip']).read_text()),self.clips[r['clip']]);self.assertEqual(r['dressing']['model'],'assets/visual/e05_hall_desk.glb')
  for i in [1,3,5,7]:self.assertNotEqual(self.clip(i)['camera'],self.clip(i+1)['camera'])
  oldrows,oldcl=produce(7);last=oldcl[oldrows['E05.S07.P07']['clip']]
  for r,q in last['actors'].items():self.assertEqual(q['root'][-1][1:],self.clip(1)['actors'][r]['root'][0][1:])
  self.assertEqual(sum(self.clip(i)['duration'] for i in (2,4,6,8)),60)
 def test_occupied_chair_and_hidden_gloves_do_not_reset(self):
  for t in (0,15,19,21.8,29,44,55,60):self.assertEqual(location(self.p,'coat_chair',t),location(self.p,'coat_chair',0))
  self.assertEqual(location(self.p,'hall_chair',13.1),location(self.p,'hall_chair',0))
  self.assertNotEqual(location(self.p,'hall_chair',18.55),location(self.p,'hall_chair',0))
  self.assertGreater(lookup(self.a[M]['drop'],19)[0],-.15);self.assertLess(lookup(self.a[M]['drop'],22.6)[0],-.42)
  for side in ('r','l'):
   feet=self.a[M]['feet'][side];self.assertEqual(lookup(feet,28),lookup(feet,42));self.assertLess(.069,lookup(feet,42)[2]);self.assertNotEqual(lookup(feet,42),lookup(feet,50))
  bx,by,bz=location(self.p,'cloth_bag',10)
  self.assertLess(bz,.02)
  for g in ('mitten_l','mitten_r'):
   for t in (0,6,8,42,60):self.assertEqual(lookup(self.p[g]['visible'],t),[0])
   x,y,z=location(self.p,g,10);self.assertAlmostEqual(x,bx);self.assertAlmostEqual(y,by);self.assertTrue(.09<z-bz<.15)
 def test_personal_witnesses_and_no_foreign_prop_transforms(self):
  d=self.clip(5);v=self.clip(6);self.assertEqual(set(d['actors']),{D,L});self.assertEqual(set(v['actors']),{V,Z})
  self.assertTrue('transform' in d['props']['common_form'] and 'transform' not in v['props']['common_form'])
  self.assertTrue('transform' not in v['props']['column_stroke'] and 'transform' not in d['props']['coat_pocket_l'])
  for c in (d,v):
   for obj in c['props'].values():
    for link in obj.get('holdChain',[]):self.assertIn(link['actor'],c['actors'])
 def test_power_light_and_pressed_hand_synchronise(self):
  self.assertIn('mic_on',EXTRA);a=self.p['mic_on']['visible']
  self.assertEqual(lookup(a,43.77),[1]);self.assertEqual(lookup(a,43.80),[0]);self.assertEqual(lookup(a,59.9),[0])
  self.assertGreater(lookup(self.a[V]['hands']['r']['keys'],43.79)[3],.99)
