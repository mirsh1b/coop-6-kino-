"""Verify the high set and its Blender-metre control points. Not an A/V acceptance."""
import json, struct, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]

def glb(path):
    raw=path.read_bytes()
    sig,version,n,size,kind=struct.unpack_from('<4sIIII',raw)
    assert (sig,version,n,kind)==(b'glTF',2,len(raw),0x4e4f534a)
    doc=json.loads(raw[20:20+size])
    length,kind=struct.unpack_from('<II',raw,20+size)
    assert kind==0x004e4942 and 28+size+length==n
    return doc

class ReadingHall(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.anchors=json.loads((ROOT/'art/support/e05_reading.json').read_text())
        cls.doc=glb(ROOT/cls.anchors['asset'])
        cls.nodes={n['name']:n for n in cls.doc['nodes']}
    def test_self_contained_surface_sources_and_real_geometry(self):
        d=self.doc
        self.assertTrue(all('uri' not in b for b in d['buffers']))
        self.assertEqual(len(d['images']),12)
        self.assertTrue(all('bufferView' in t and 'uri' not in t for t in d['images']))
        for key in ('oak','walnut','honey','chalk','sage','kraft','wool','bagcloth','linen'):
            mat=next(m for m in d['materials'] if m.get('name')==key)
            self.assertIn('baseColorTexture',mat['pbrMetallicRoughness'])
            self.assertIn('metallicRoughnessTexture',mat['pbrMetallicRoughness'])
            self.assertIn('normalTexture',mat)
            if key in ('kraft','bagcloth','wool'):self.assertLess(max(mat['pbrMetallicRoughness']['baseColorFactor'][:3]),.60)
        self.assertTrue({'table','mullions','arch_reveals','hallway','room_public_lettering','stacks',
                         'spine_foil','outside_depth','radiators','luminaires','archive_case','parquet'}<=self.nodes.keys())
    def test_unique_named_pivots_equal_z_up_contacts(self):
        self.assertEqual(len(self.nodes),len(self.doc['nodes']))
        self.assertEqual(len(self.anchors['pivots']),20)
        for key,p in self.anchors['pivots'].items():
            node=self.nodes[key];self.assertIn('mesh',node)
            x,z,y=node['translation']
            for a,b in zip(p[:3],(x,-y,z)):self.assertAlmostEqual(a,b,places=5,msg=key)
        self.assertEqual(sum(n.get('name')=='thimble' for n in self.doc['nodes']),1)
    def test_shared_coordinates_for_actor_marks_and_stool_contact(self):
        a=self.anchors
        self.assertEqual(set(a['floorMarks']),{'denis','vera','hall_lev','hall_zoya','hall_miron'})
        self.assertGreater(a['contacts']['window_sill'][0],3.7)
        self.assertAlmostEqual(a['contacts']['table_top'][2],a['pivots']['return_box'][2],places=5)
        for k,pos in a['floorMarks'].items():
            x,y,z=pos
            self.assertLessEqual(abs(x),4);self.assertLessEqual(abs(y),3.7);self.assertEqual(z,0)
            self.assertTrue(abs(x+.05)>1.55 or abs(y-.1)>.53,msg=k+' penetrates tabletop footprint')
if __name__=='__main__':unittest.main()
