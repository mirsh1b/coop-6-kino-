import json,unittest
from pathlib import Path
from tools.art_support.test_e05_reading import glb
ROOT=Path(__file__).resolve().parents[2]
class ReaderDressing(unittest.TestCase):
 def test_dedicated_pbr_scene_and_controls(self):
  q=json.loads((ROOT/'art/support/e05_detail.json').read_text());d=glb(ROOT/q['asset'])
  who={n['name']:n for n in d['nodes']};self.assertEqual(who.keys(),q['pivots'].keys());self.assertEqual(len(who),8)
  for k,pos in q['pivots'].items():
   n=who[k];x,z,y=n['translation']
   self.assertTrue(all(abs(a-b)<.00001 for a,b in zip(pos,(x,-y,z))),msg=k)
  base={n['name'] for n in glb(ROOT/'assets/visual/e05_reading.glb')['nodes']};self.assertFalse(base&who.keys());self.assertEqual(len(d['images']),2);self.assertTrue(all('bufferView' in v and 'uri' not in v for v in d['images']))
  lamp=next(m for m in d['materials'] if m['name']=='reading_red');self.assertGreater(max(lamp['emissiveFactor']),.4)
  pen=next(m for m in d['materials'] if m['name']=='reading_paper');self.assertIn('normalTexture',pen);self.assertIn('metallicRoughnessTexture',pen['pbrMetallicRoughness'])
