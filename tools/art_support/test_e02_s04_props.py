"""The S04 private readings and the common cloth are actual geometry in the authorized GLB, not a caption."""
import json,struct,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def load(seat):
 b=(ROOT/f'assets/visual/e02_s04_room_{seat}.glb').read_bytes()
 assert b[:4]==b'glTF' and struct.unpack_from('<I',b,8)[0]==len(b)
 g=json.loads(b[20:20+struct.unpack_from('<I',b,12)[0]]);return g,{x['name']:x for x in g['nodes']}
def stats(g,n,name):
 m=g['meshes'][n[name]['mesh']]
 return {g['materials'][p['material']]['name'].split('.')[0]:g['accessors'][p['attributes']['POSITION']]['count'] for p in m['primitives']}
class Room(unittest.TestCase):
 def test_same_objects_different_ink(self):
  (d,dn),(v,vn)=map(load,'dv')
  for g,n in ((d,dn),(v,vn)):
   self.assertTrue({'room_stub','room_book','room_cover','room_clipboard','room_crate','room_fittings','street_bus','sq_hatch'}<=set(n))
   self.assertEqual(len(n),len(g['nodes']));self.assertTrue(all('uri' not in b for b in g['buffers']))
  self.assertGreater(stats(d,dn,'room_stub')['s04_ink'],60);self.assertNotIn('s04_ink',stats(v,vn,'room_stub'))
  self.assertGreater(stats(v,vn,'room_docket')['s04_ink'],60);self.assertNotIn('s04_ink',stats(d,dn,'room_docket'))
  self.assertGreater(stats(d,dn,'room_book')['s04_paper'],stats(v,vn,'room_book')['s04_paper'])
 def test_same_openable_cloth_topology_both_roles(self):
  for g,n in map(load,'dv'):
   m=g['meshes'][n['room_cover']['mesh']];self.assertEqual(m['extras']['targetNames'],['spread'])
   p=m['primitives'][0];src=g['accessors'][p['attributes']['POSITION']];delta=g['accessors'][p['targets'][0]['POSITION']]
   self.assertEqual(src['count'],delta['count']);self.assertGreaterEqual(src['count'],180)
   self.assertGreater(delta['max'][0]-delta['min'][0],.16);self.assertGreater(delta['max'][2]-delta['min'][2],.54);self.assertGreater(delta['max'][1],.50)
if __name__=='__main__':unittest.main()
