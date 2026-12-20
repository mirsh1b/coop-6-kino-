"""Both mouth edge and metal pull move on one bag assembly, no second bag or cosmetic on/off substitution."""
import sys,unittest,struct,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class Zipper(unittest.TestCase):
 def test_actual_deltas_close_the_welt_and_slide_only_the_metal_handle(self):
  raw=(ROOT/'assets/visual/e05_hall_receipts.glb').read_bytes();n=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+n]);b=28+n
  m=g['meshes'][next(o['mesh'] for o in g['nodes'] if o['name']=='bag_zip')];self.assertEqual(m['extras']['targetNames'],['closed']);self.assertEqual(m['weights'],[0])
  extrema=[]
  for p in m['primitives']:
   a=g['accessors'][p['targets'][0]['POSITION']]
   if 'bufferView' not in a:continue
   v=g['bufferViews'][a['bufferView']];pos=b+v.get('byteOffset',0)+a.get('byteOffset',0)
   extrema.extend(struct.unpack_from('<3f',raw,pos+i*v.get('byteStride',12)) for i in range(a['count']))
  self.assertGreater(sum(x<-.16 for x,y,z in extrema),20);self.assertGreater(sum(abs(z)>.025 for x,y,z in extrema),12)
  earlier=(ROOT/'assets/visual/e05_hall_desk.glb').read_bytes();n=struct.unpack_from('<I',earlier,12)[0];e=json.loads(earlier[20:20+n])
  self.assertFalse(any('closed' in q.get('extras',{}).get('targetNames',[]) for q in e['meshes']))
