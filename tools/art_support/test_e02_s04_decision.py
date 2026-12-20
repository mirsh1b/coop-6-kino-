from pathlib import Path
import json,struct,unittest
ROOT=Path(__file__).resolve().parents[2]
class Layers(unittest.TestCase):
 def test_hinges_real_glass_and_role_ink(self):
  for seat in 'dv':
   b=(ROOT/f'assets/visual/e02_s04_decision_{seat}.glb').read_bytes();g=json.loads(b[20:20+struct.unpack_from('<I',b,12)[0]]);ns={v['name']:(i,v) for i,v in enumerate(g['nodes'])}
   self.assertEqual(len(b),struct.unpack_from('<I',b,8)[0]);self.assertEqual(len(ns),len(g['nodes']))
   c=ns['arrival_car'][1];l=ns['decision_leftdoor'][1];r=ns['decision_rightdoor'][1]
   self.assertTrue(all(ns[x][0] in c['children'] for x in ('decision_leftdoor','decision_rightdoor')));self.assertIn(ns['decision_pane'][0],l['children']);self.assertNotIn('cab_part_3',ns);self.assertNotIn('cab_part_5',ns)
   self.assertAlmostEqual(l['translation'][0],-.835,3);self.assertAlmostEqual(r['translation'][0],.835,3)
   def materials(n):return {g['materials'][p['material']]['name'].split('.')[0] for p in g['meshes'][ns[n][1]['mesh']]['primitives']}
   self.assertTrue(any('clear_glass' in n for n in materials('decision_pane')));self.assertFalse(any('clear_glass'in n for n in materials('decision_leftdoor')))
   self.assertTrue({'decision_open_sign','decision_watch','decision_note'}<=set(ns))
   self.assertEqual('decision_tick' in ns,seat=='d');self.assertEqual('decision_drops'in ns,seat=='d');self.assertEqual('decision_signpaint' in materials('decision_open_sign'),seat=='v');self.assertEqual('decision_ink' in materials('decision_note'),seat=='d')
if __name__=='__main__':unittest.main()
