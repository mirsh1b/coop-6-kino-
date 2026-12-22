"""Scope, real source textures, and same-architecture continuity; no film claim."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import json,shutil,struct,unittest
from PIL import Image
from io import BytesIO
from office_enclosure import AS, CATALOG, DRESSING, OPENING, ORIGINAL, PREFIX, RETURN, ROOT, apply_opening, enclosure
from e10_printer_tray import ORIGINAL as STOCK_SHA,shape


def glb(file):
 raw=file.read_bytes();magic,version,size,n,kind=struct.unpack_from('<5I',raw)
 assert (magic,version,size,kind)==(0x46546c67,2,len(raw),0x4e4f534a)
 return json.loads(raw[20:20+n]),raw[28+n:]


class Enclosure(unittest.TestCase):
 def test_no_scope_growth_and_original_immutable(self):
  assert sha256((ROOT/ORIGINAL).read_bytes()).hexdigest()==STOCK_SHA
  rows=json.loads((ROOT/CATALOG).read_text())['shots']
  assert set(k for k,r in rows.items() if (r.get('dressing') or {}).get('model')==DRESSING)==set(OPENING)
  for k in OPENING:assert rows[k]['model']==ORIGINAL and rows[k]['lite'].endswith('/lod/set01.glb')
  assert len([r for r in rows.values() if r['model']==RETURN])==36
  assert apply_opening(ROOT)==[] # idempotent and no write

 def test_geometry_and_adopted_original_maps(self):
  g,b=glb(ROOT/DRESSING);assert 8<=len(g['nodes'])<=16
  assert all(n['name'].startswith(PREFIX) for n in g['nodes'])
  assert not any(k in g for k in ('skins','animations','cameras'))
  assert len(g['images'])==3 and len(b)<250_000
  for im in g['images']:
   v=g['bufferViews'][im['bufferView']];off=v['byteOffset']
   with Image.open(BytesIO(b[off:off+v['byteLength']])) as t:
    assert t.size[0] in (384,512) and t.size[1] in (384,512);t.load()
  triangles=sum(g['accessors'][p['indices']]['count']//3 for m in g['meshes'] for p in m['primitives'])
  assert 800<=triangles<=1650,triangles
  q,d=glb(ROOT/RETURN);add=len(d)-len(b)
  assert d[add:]==b and [n['name'] for n in q['nodes'][-len(g['nodes']):]]==[n['name'] for n in g['nodes']]

 def test_bit_reproducible_append_with_unmodified_stock_tray_shape(self):
  with TemporaryDirectory(prefix='p52-room-proof-') as name:
   r=Path(name);(r/AS).mkdir(parents=True)
   shutil.copyfile(ROOT/ORIGINAL,r/ORIGINAL)
   enclosure(r).emit(r/DRESSING)
   assert (r/DRESSING).read_bytes()==(ROOT/DRESSING).read_bytes()
   assert shape(r)==5424
   assert (r/RETURN).read_bytes()==(ROOT/RETURN).read_bytes()

if __name__=='__main__':unittest.main()
