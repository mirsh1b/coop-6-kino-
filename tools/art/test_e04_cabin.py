"""The two visual profiles agree about metric close-props. Not a viewing test."""
import json,unittest,sys,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'tools/qa'))
from stage_contract import graph,gltf
class E04Cab(unittest.TestCase):
 def test_named_measured_props_glass_and_working_shape(self):
  c=json.loads((ROOT/'tools/art_units/e04_anchors.json').read_text())['cabin']
  for level in ('','lod/'):
   j=gltf(ROOT/f'assets/visual/{level}e04_cabin.glb');has,_=graph(j);ns={n.get('name'):n for n in j['nodes']}
   for name,(x,y,z) in c['props'].items():
    n=ns[name];self.assertEqual(has(name)[0],1);self.assertLess(math.dist(n['translation'],[x,z,-y]),.00002);self.assertTrue(n['extras']['stageGrantOnly'])
   self.assertEqual(has('e04_cab_towel')[1],{'wrap'});self.assertEqual(has('e04_cab_ticket')[1],{'open'})
   self.assertEqual(ns['e04_cab_radio']['extras']['stageReplaces'],'vera:radio');self.assertEqual(len([v for v in ns if v and v.startswith('cab_part_')])>=12,True)
   self.assertEqual(len([m for m in j['materials'] if m.get('name')=='clear_glass']),1);self.assertTrue(any('woven' in i.get('name','') and 'bufferView' in i for i in j['images']))
   self.assertTrue(all('uri' not in b for b in j['buffers']))
if __name__=='__main__':unittest.main()
