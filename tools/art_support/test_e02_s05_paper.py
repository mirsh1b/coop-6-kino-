import json,struct,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def layer(place,seat):
 b=(ROOT/f'assets/visual/e02_s05_{place}_{seat}.glb').read_bytes();assert b[:4]==b'glTF' and struct.unpack_from('<I',b,8)[0]==len(b);g=json.loads(b[20:20+struct.unpack_from('<I',b,12)[0]]);return g,{x['name']:(i,x) for i,x in enumerate(g['nodes'])},len(b)
class Stock(unittest.TestCase):
 def test_early_outcome_receives_no_future_ink(self):
  for seat in 'dv':
   g,n,l=layer('yard',seat);self.assertNotIn('s05_carbon',n);self.assertLess(l,3300000)
   for side in ['left','right']:
    i,door=n['s05_rear_'+side];self.assertIn(i,n['arrival_car'][1]['children']);self.assertAlmostEqual(abs(door['translation'][0]),.835,3);self.assertAlmostEqual(door['translation'][1],.65,3);self.assertAlmostEqual(door['translation'][2],-.287,3);self.assertIn('s05_arch_'+side,n)
   self.assertEqual(g['meshes'][n['decision_note'][1]['mesh']]['extras']['targetNames'],['raise','fold'])
 def test_small_separate_insert_with_real_branch_local_meshes(self):
  for seat in 'dv':
   g,n,l=layer('copy',seat);self.assertLess(l,220000);self.assertEqual(len(n),8);self.assertTrue({'s05_carbon','s05_folder','s05_sleeve','s05_marker','s05_fieldboard'}<=set(n))
   m=g['meshes'][n['s05_carbon'][1]['mesh']];self.assertIn('curl',m['extras']['targetNames']);w={g['materials'][p['material']]['name'].split('.')[0] for p in m['primitives']};self.assertEqual('decision_cupmark'in w,seat=='d');self.assertEqual('decision_print'in w,seat=='v');self.assertGreater(len(m['primitives']),2)
if __name__=='__main__':unittest.main()
