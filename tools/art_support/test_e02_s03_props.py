"""Role-specific issued GLB files carry the appropriate geometry, not a secretly hidden sister lens."""
from pathlib import Path
import struct,json,unittest
ROOT=Path(__file__).resolve().parents[2]
def doc(path):
 b=path.read_bytes(); n=struct.unpack_from('<I',b,12)[0];assert b[:4]==b'glTF' and struct.unpack_from('<I',b,8)[0]==len(b);return json.loads(b[20:20+n])
class ReceivingProps(unittest.TestCase):
 def test_physical_role_specificity_and_area_changes(self):
  for role in 'dv':
   for place in ('street','square'):
    d=doc(ROOT/f'assets/visual/e02_s03_{place}_{role}.glb');names={n['name'] for n in d['nodes']}
    self.assertEqual(len(names),len(d['nodes']));self.assertTrue({'street_driver','street_cover','sq_wrap','sq_buckle'}<=names)
    self.assertTrue(all('uri' not in x for x in d['buffers']))
    if place=='street':
     self.assertIn('street_signal',names);self.assertEqual('street_red_echo' in names,role=='v');self.assertNotIn('sq_lift',names)
    else:
     self.assertIn('sq_lift',names);self.assertIn('sq_hatch',names);self.assertIn('sq_pen',names)
     self.assertEqual('sq_phone_v' in names,role=='v');self.assertEqual('sq_phone_d' in names,role=='d');self.assertEqual('sq_arrow' in names,role=='d');self.assertEqual('sq_map' in names,role=='v');self.assertNotIn('street_reader',names)
 def test_lift_top_and_cover_real_unit_sizes(self):
  d=doc(ROOT/'assets/visual/e02_s03_square_d.glb');node=next(n for n in d['nodes'] if n['name']=='sq_lift');self.assertAlmostEqual(node['translation'][1],.728,3)
  for n in ('sq_lift','sq_wrap','sq_buckle'):
   q=next(m for m in d['nodes'] if m['name']==n);mesh=d['meshes'][q['mesh']];nverts=sum(d['accessors'][p['attributes']['POSITION']]['count'] for p in mesh['primitives']);self.assertGreater(nverts,80)
