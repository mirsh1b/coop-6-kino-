"""Both physical fittings belong to the existing public courtyard, not future tickets."""
import json,unittest,struct
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class CourtFittings(unittest.TestCase):
 def test_original_mounts_and_new_plain_pencil(self):
  raw=(ROOT/'assets/visual/e08_take_props.glb').read_bytes();n=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+n]);nodes=g['nodes'];idx={v['name']:i for i,v in enumerate(nodes)};scene=g['scenes'][g['scene']]['nodes']
  for name in ('take_sill_board','night_nina_page','night_hand_lamp','take_old_sign','take_lamp_dock','night_empty_chair'):self.assertIn(idx[name],scene)
  for parent,child in [('night_hand_lamp','night_hand_lamp_emitter'),('night_nina_page','take_graphite')]:
   self.assertIn(idx[child],nodes[idx[parent]]['children']);self.assertNotIn(idx[child],scene)
  for name in ('take_sill_board','take_graphite'):
   self.assertNotIn('extras',nodes[idx[name]])
   parts=g['meshes'][nodes[idx[name]]['mesh']]['primitives']
   self.assertGreaterEqual(len(parts),3)
  self.assertEqual(nodes[idx['take_cloth_edge']].get('extras'),{'stageGrantOnly':True})
  self.assertGreater(g['extensions']['KHR_lights_punctual']['lights'][0]['intensity'],0)
