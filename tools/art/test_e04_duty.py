"""Real metric endpoints and empty space are not a substitute for an artistic watch."""
import json,unittest,sys,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'tools/qa'))
from stage_contract import graph,gltf
class E04Duty(unittest.TestCase):
 def test_duty_set_has_two_independent_practicals_and_readable_measured_pivots(self):
  c=json.loads((ROOT/'tools/art_units/e04_anchors.json').read_text())['duty'];a,b=[c['stations'][q] for q in ('left_lamp','right_lamp')]
  self.assertGreater(math.dist(a,b),1.2)
  for level in ('','lod/'):
   j=gltf(ROOT/f'assets/visual/{level}e04_duty.glb');has,_=graph(j);ns={n.get('name'):n for n in j['nodes']}
   for name,(x,y,z) in c['props'].items():
    self.assertEqual(has(name)[0],1);self.assertLess(math.dist(ns[name]['translation'],[x,z,-y]),.00002)
   self.assertNotEqual(ns['e04_duty_letter']['mesh'],ns['e04_duty_sign']['mesh'])
   self.assertTrue(ns['e04_duty_log']['extras']['stageGrantOnly']);self.assertFalse(ns['e04_duty_switch'].get('extras',{}).get('stageGrantOnly',False));self.assertNotIn('sheet',ns)
   self.assertGreaterEqual(len(j.get('images',[])),3 if level else 8);self.assertTrue(all('bufferView' in i for i in j['images']))
if __name__=='__main__':unittest.main()
