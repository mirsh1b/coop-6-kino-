"""The E09.S06 backing is append-only and clear of the actual camera/action."""
import io,json,struct,sys,unittest
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/art_units'))
from e09_return_envelope import BASE,OUT,ROOM,PREF,NODE

def unpack(name):
 b=(ROOT/name).read_bytes();n=struct.unpack_from('<I',b,12)[0]
 return json.loads(b[20:20+n]),b[28+n:]

class ReturnEnvelope(unittest.TestCase):
 def test_original_nodes_and_bytes_preserved(self):
  old,a=unpack(BASE);new,b=unpack(OUT)
  self.assertEqual(b[:len(a)],a)
  for key in ('nodes','meshes','materials','accessors','bufferViews','images','textures'):
   existing=old.get(key,[])
   self.assertEqual(new[key][:len(existing)],existing,key)
  addition=new['nodes'][len(old['nodes']):]
  self.assertEqual([x['name'] for x in addition],[NODE])
  geom=new['meshes'][addition[0]['mesh']]['primitives']
  self.assertLessEqual(sum(new['accessors'][p['indices']]['count']/3 for p in geom),3000)
  pixels=0
  for x in new['images'][len(old['images']):]:
   self.assertEqual(x['mimeType'],'image/jpeg')
   v=new['bufferViews'][x['bufferView']];i=v['byteOffset'];q=b[i:i+v['byteLength']]
   im=Image.open(io.BytesIO(q));self.assertEqual(im.size,(768,768));pixels+=im.width*im.height
  self.assertEqual(pixels,4*768*768)
  self.assertLess(len(b)-len(a),550000)

 def test_only_twenty_return_views_get_layer(self):
  units=json.loads((ROOT/'art/units/E09.json').read_bytes())['shots']
  ids={k for k,v in units.items() if v.get('model')==OUT}
  self.assertEqual(ids,{f'{PREF}{i:02}' for i in range(1,21)})
  x0,x1,y0,y1,z0,z1=ROOM
  for k in ids:
   q=json.loads((ROOT/units[k]['clip']).read_bytes())
   for _,x,y,z,*_ in q['camera']:
    self.assertGreater(min(x-x0,x1-x,y-y0,y1-y,z-z0,z1-z),.70,k)
   for a in q['actors'].values():
    for _,x,y,*_ in a['root']:
     self.assertGreater(min(x-x0,6.52-x,y+5.25,4.47-y),.75,k)

if __name__=='__main__':unittest.main()
