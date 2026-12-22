"""Offline GLB binary and colour-map utilities for original local art."""
import io,json,struct
import numpy as np
from PIL import Image

class Glb:
 def __init__(self,source):
  magic,ver,total,n,t=struct.unpack_from('<4sIIII',source)
  assert (magic,ver,total,t)==(b'glTF',2,len(source),0x4e4f534a)
  self.doc=json.loads(source[20:20+n]);size,kind=struct.unpack_from('<II',source,20+n)
  assert (kind,size)==(0x004e4942,len(source)-28-n)
  assert len(self.doc['buffers'])==1 and 'uri' not in self.doc['buffers'][0]
  self.raw=bytearray(source[28+n:]);self.textures={};self.replacements={}
  assert not any(e in self.doc.get('extensionsUsed',[]) for e in ('EXT_meshopt_compression','KHR_draco_mesh_compression'))
  self.image_usage={}
  def tex_usage(obj):
   if isinstance(obj,dict):
    for k,v in obj.items():
     if k.endswith('Texture') and isinstance(v,dict) and 'index' in v:
      ix=self.doc['textures'][v['index']]['source'];self.image_usage[ix]=self.image_usage.get(ix,0)+1
     else:tex_usage(v)
   elif isinstance(obj,list):
    for v in obj:tex_usage(v)
  tex_usage(self.doc['materials'])

 def source_for(self,index):
  t=self.doc['textures'][index];img=self.doc['images'][t['source']]
  assert 'uri' not in img
  v=self.doc['bufferViews'][img['bufferView']];off=v.get('byteOffset',0)
  return Image.open(io.BytesIO(self.raw[off:off+v['byteLength']])).copy()
 def texture(self,content,mime,title,sampler_template=None):
  s=self.doc['textures'][sampler_template].get('sampler') if sampler_template is not None else None
  key=(content,mime,s)
  if key in self.textures:return self.textures[key]
  self.raw.extend(b'\0'*(-len(self.raw)%4));offset=len(self.raw);self.raw.extend(content)
  views=self.doc['bufferViews'];images=self.doc['images'];textures=self.doc['textures']
  vi=len(views);views.append(dict(buffer=0,byteOffset=offset,byteLength=len(content)))
  idx=len(images);images.append(dict(name=title,mimeType=mime,bufferView=vi))
  no=len(textures);tex={'source':idx}
  if s is not None:tex['sampler']=s
  textures.append(tex);self.textures[key]=no
  return no
 def replace_albedo(self,index,content,mime,title):
  img_idx=self.doc['textures'][index]['source']
  img=self.doc['images'][img_idx];view=img['bufferView']
  if self.image_usage.get(img_idx)==1 and sum(q.get('bufferView')==view for q in self.doc['images'])==1:
   assert not any(a.get('bufferView')==view for a in self.doc['accessors'])
   assert view not in self.replacements
   self.replacements[view]=content
   img.update(name=title,mimeType=mime)
   return index
  return self.texture(content,mime,title,index)
 def finish(self):
  if self.replacements:
   # Repack only non-overlapping glTF buffer views. No vertex/index/skin
   # or original unaffected map bytes get touched; only offsets can move.
   original=self.raw;fresh=bytearray();last=0
   data=sorted((v.get('byteOffset',0),i) for i,v in enumerate(self.doc['bufferViews']))
   for off,i in data:
    v=self.doc['bufferViews'][i];length=v['byteLength']
    assert v['buffer']==0 and off>=last and off+length<=len(original);last=off+length
    fresh.extend(b'\0'*(-len(fresh)%4));payload=self.replacements.get(i,original[off:last])
    v.update(byteOffset=len(fresh),byteLength=len(payload));fresh.extend(payload)
   self.raw=fresh
  self.raw.extend(b'\0'*(-len(self.raw)%4));self.doc['buffers'][0]['byteLength']=len(self.raw)
  d=json.dumps(self.doc,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
  d+=b' '*(-len(d)%4)
  return (struct.pack('<4sIIII',b'glTF',2,28+len(d)+len(self.raw),len(d),0x4e4f534a)+d
          +struct.pack('<II',len(self.raw),0x004e4942)+self.raw)

def packet(pix,alpha=None,quality=92):
 img=Image.fromarray(np.uint8(np.rint(np.clip(pix,0.,1.)*255)),'RGB')
 f=io.BytesIO()
 if alpha is not None:
  img.putalpha(Image.fromarray(np.uint8(np.rint(np.clip(alpha,0.,1.)*255)),'L'))
  img.save(f,'PNG',optimize=True);return f.getvalue(),'image/png'
 img.save(f,'JPEG',quality=quality,subsampling=0,optimize=True)
 return f.getvalue(),'image/jpeg'

def im_rgb(im):
 return np.asarray(im.convert('RGB'),dtype=np.float32)/255
def luma(x):
 return x@np.array([.2126,.7152,.0722],dtype='f')
def smooth(x,a,b):
 q=np.clip((x-a)/(b-a),0,1);return q*q*(3-2*q)
