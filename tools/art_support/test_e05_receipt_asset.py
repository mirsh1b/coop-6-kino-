"""Last minute has a truly unused, original blank slip. Earlier private shots must not grant the extra asset."""
import json,struct,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class ReceiptLayer(unittest.TestCase):
 def test_dedicated_ship_only_layer_not_a_replacement_for_earlier_private_plan(self):
  old=json.loads((ROOT/'art/support/e05_detail.json').read_text());end=json.loads((ROOT/'art/support/e05_receipts.json').read_text())
  self.assertNotEqual(old['asset'],end['asset']);self.assertEqual({k:end['pivots'][k] for k in old['pivots']},old['pivots']);self.assertEqual(set(end['pivots'])-set(old['pivots']),{'fresh_receipt','new_mark_m','mark_lev'})
  for meta in [old,end]:
   b=(ROOT/meta['asset']).read_bytes();n=struct.unpack_from('<I',b,12)[0];g=json.loads(b[20:20+n]);self.assertEqual(set(meta['pivots']),{node['name'] for node in g['nodes']})
   self.assertTrue(all('uri' not in im for im in g['images']));self.assertTrue(all('uri' not in v for v in g['buffers']))
  x,y,z=end['pivots']['fresh_receipt'];oldx,oldy,oldz=old['pivots']['mark_m'];self.assertGreater(abs(y-oldy),.13)
  actual=json.loads((ROOT/'art/units/E05.json').read_text())
  for k,o in actual['shots'].items():
   if k.startswith(('E05.S08.','E05.S09.')):self.assertEqual(o['dressing']['model'],old['asset'])
