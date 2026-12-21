"""Decode the embedded image payloads actually fetched with a role's High GLB.
The structural graph alone cannot detect a truncated BIN chunk or unreadable
texture. No material is downloaded from an external origin by this local audit.
"""
from io import BytesIO
from pathlib import Path
import base64,hashlib,json,struct
from PIL import Image
JSON=0x4e4f534a;BINARY=0x004e4942
def inspect_bytes(data,decoded=None):
 def expect(v,n):
  if not v:raise ValueError(n)
 expect(len(data)>=20,'short-header');magic,ver,size=struct.unpack_from('<4sII',data);expect((magic,ver,size)==(b'glTF',2,len(data)),'wrong-length')
 chunks={};off=12
 while off<len(data):
  expect(off+8<=len(data),'short-chunk');n,k=struct.unpack_from('<II',data,off);off+=8
  expect(n%4==0 and n<=len(data)-off and k not in chunks,'bad-chunk');chunks[k]=memoryview(data)[off:off+n];off+=n
 expect(list(chunks) and next(iter(chunks))==JSON,'no-scene-document');doc=json.loads(bytes(chunks[JSON]))
 blobs=[]
 def data_uri(u):
  expect(isinstance(u,str) and u.startswith('data:') and ';base64,' in u,'unverified-external-dependency')
  return base64.b64decode(u.split(',',1)[1],validate=True)
 for i,b in enumerate(doc.get('buffers',[])):
  blob=data_uri(b['uri']) if 'uri' in b else chunks.get(BINARY) if i==0 else None;n=b['byteLength']
  expect(blob is not None and type(n) is int and 0<=n<=len(blob),'missing-buffer');blobs.append(blob[:n])
 views=[]
 for v in doc.get('bufferViews',[]):
  a=v.get('byteOffset',0);n=v['byteLength'];bi=v['buffer'];expect(type(bi) is int and 0<=bi<len(blobs) and type(a) is int and type(n) is int and a>=0 and n>=0 and a+n<=len(blobs[bi]),'invalid-buffer-view')
  views.append(blobs[bi][a:a+n])
 for im in doc.get('images',[]):
  vi=im.get('bufferView',-1)
  if 'uri' in im:payload=data_uri(im['uri'])
  else:expect(type(vi) is int and 0<=vi<len(views),'invalid-image-view');payload=views[vi]
  sig=hashlib.sha256(payload).hexdigest()
  if decoded is not None and sig in decoded:continue
  expect(not im.get('mimeType') or im['mimeType'] in ('image/jpeg','image/png','image/webp','image/avif'),'unhandled-image-codec')
  with Image.open(BytesIO(payload)) as picture:picture.load();expect(picture.width>0 and picture.height>0,'empty-image')
  if decoded is not None:decoded.add(sig)
 return len(views),len(doc.get('images',[]))
def inspect_file(p,decoded):return inspect_bytes(Path(p).read_bytes(),decoded=decoded)
