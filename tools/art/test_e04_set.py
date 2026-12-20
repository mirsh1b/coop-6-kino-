"""Only structural assertions. In-game motion and listening are distinct gates."""
import json,unittest,sys,struct,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'tools/qa'))
from stage_contract import graph,gltf
class E04Set(unittest.TestCase):
 def setUp(self):
  self.clips=[json.loads(p.read_text()) for p in (ROOT/'assets/visual/clips').glob('e04_*') if any('_s0'+n+'_' in p.name for n in '123')]
  self.assertGreaterEqual(len(self.clips),23)
 def test_every_directed_prop_is_a_unique_real_mesh_or_populated_group_in_both_profiles(self):
  for rel in ('assets/visual/e04_road.glb','assets/visual/lod/e04_road.glb'):
   j=gltf(ROOT/rel);has,_=graph(j);ns={o['name']:o for o in j['nodes'] if 'name' in o}
   self.assertEqual(len([v for v in ns if v.startswith('cab_part_')])>=12,True)
   self.assertGreaterEqual(len(j.get('images',[])),4)
   self.assertTrue(all('bufferView' in im and 'uri' not in im for im in j['images']))
   self.assertTrue(all('uri' not in b for b in j['buffers']))
   for cut in self.clips:
    for k,tr in cut['props'].items():
     n,m=has(k);self.assertEqual(n,1,(rel,k));self.assertTrue(set(tr.get('morph',{}))<=m,k)
     self.assertTrue('mesh' in ns[k] or ns[k].get('children'),k)
   self.assertEqual({m['name'] for m in j['materials'] if 'clear_glass' in m['name']},{'clear_glass'})
   self.assertTrue(ns['e04_letter']['extras']['stageGrantOnly'])
   self.assertFalse(ns['e04_pharmacy_door'].get('extras',{}).get('stageGrantOnly',False))
   self.assertLess(math.dist(ns['e04_pharmacy_door']['translation'],[-4.64,0,-3.54]),.00001)
   self.assertNotEqual(ns['e04_empty_chair']['translation'],ns['e04_indoor_chair']['translation'])
   self.assertEqual(has('e04_umbrella'),(1,{'fold'}))
   self.assertGreaterEqual(len([x for x in ns if x.startswith('backdrop_')]),4)
 def test_public_signs_chairs_and_real_sliding_door(self):
  zones=json.loads((ROOT/'tools/art_units/e04_anchors.json').read_text())['road']
  for level in ('','lod/'):
   j=gltf(ROOT/f'assets/visual/{level}e04_road.glb');has,_=graph(j);ns={o.get('name'):o for o in j['nodes']}
   for name,(x,y,z) in zones['props'].items():self.assertLess(math.dist(ns[name]['translation'],[x,z,-y]),.00002,name)
   for name in ('e04_wet_chair_l','e04_wet_chair_r'):self.assertEqual(has(name),(1,{'fold'}))
   self.assertTrue(all('mesh' in ns['readable_'+x] for x in ('pharmacy','door','shelter','way','info')))
   for name,owner in [('readable_door','e04_pharmacy_door'),('readable_way','e04_sign'),('readable_info','e04_folding_sign')]:self.assertIn(j['nodes'].index(ns[name]),ns[owner]['children'])
   self.assertTrue(ns['e04_van']['extras']['stageGrantOnly'] and ns['e04_van_door']['extras']['stageGrantOnly'])
if __name__=='__main__':unittest.main()
