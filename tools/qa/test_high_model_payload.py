import io,json,struct,unittest
from PIL import Image
from high_model_payload import inspect_bytes
def make(raw,off=0):
 d={'asset':{'version':'2.0'},'buffers':[{'byteLength':len(raw)}],'bufferViews':[{'buffer':0,'byteOffset':off,'byteLength':len(raw)}],'images':[{'mimeType':'image/png','bufferView':0}]};j=json.dumps(d).encode()
 def chunk(tag,data,pad):
  data+=pad*((-len(data))%4);return struct.pack('<II',len(data),tag)+data
 x=chunk(0x4e4f534a,j,b' ')+chunk(0x004e4942,raw,b'\0');return struct.pack('<4sII',b'glTF',2,len(x)+12)+x
class Integrity(unittest.TestCase):
 def test_valid_real_png_and_checksum_reuse(self):
  f=io.BytesIO();Image.new('RGB',(2,3),'white').save(f,format='PNG');seen=set();self.assertEqual(inspect_bytes(make(f.getvalue()),seen),(1,1));self.assertEqual(len(seen),1);self.assertEqual(inspect_bytes(make(f.getvalue()),seen),(1,1))
 def test_valid_scene_json_cannot_hide_broken_texture(self):
  with self.assertRaises((ValueError,OSError)):inspect_bytes(make(b'not an image'))
 def test_long_view_and_truncated_bin(self):
  with self.assertRaises(ValueError):inspect_bytes(make(b'abcd',4))
  with self.assertRaises(ValueError):inspect_bytes(make(b'abcd')[:-2])
if __name__=='__main__':unittest.main()
