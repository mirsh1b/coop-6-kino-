"""Wind-swept forward fringe fitted to the E08.T01 courtyard take.

The published actor is unchanged; the short take uses this limited shape in
both cameras and throughout the adjoining portions of the same take.
"""
import argparse,json,struct
from pathlib import Path
import numpy as np
from fit_actor08_fringe import smooth

MODEL='assets/visual/actor07_e08_take.glb'
TAKE_SHOTS={'E08.T01.'+c for c in 'KMRV'}

def fit(source,target,strength=.55):
 blob=bytearray(source.read_bytes());length=struct.unpack_from('<I',blob,12)[0]
 doc=json.loads(blob[20:20+length]);start=28+length
 hair=next(n for n in doc['nodes'] if n.get('name')=='actor07_hair')
 primitive,=doc['meshes'][hair['mesh']]['primitives']
 attrib=primitive['attributes']
 def v3(index):
  a=doc['accessors'][index];v=doc['bufferViews'][a['bufferView']]
  assert (a['type'],a['componentType'],v.get('byteStride',12))==('VEC3',5126,12)
  return np.ndarray((a['count'],3),dtype='<f4',buffer=blob,
       offset=start+v.get('byteOffset',0)+a.get('byteOffset',0))
 pos=v3(attrib['POSITION']);nor=v3(attrib['NORMAL']);old=pos.copy()
 x,y,z=old.T;y0=1.392;z0=.067
 forward=smooth(.064,.135,z)
 side=1-smooth(-.015,.043,x)
 rise=smooth(1.355,1.379,y)*(1-smooth(1.408,1.466,y))
 angle=.70*strength*forward*side*rise
 c=np.cos(angle);s=np.sin(angle);changed=angle>1e-6
 dy=y-y0;dz=z-z0
 pos[changed,1]=(y0+dy*c+dz*s)[changed]
 pos[changed,2]=(z0+dz*c-dy*s)[changed]
 nx,ny,nz=nor.copy().T
 nor[changed,1]=(ny*c+nz*s)[changed]
 nor[changed,2]=(nz*c-ny*s)[changed]
 ac=doc['accessors'][attrib['POSITION']]
 ac['min']=pos.min(0).tolist();ac['max']=pos.max(0).tolist()
 data=json.dumps(doc,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
 data+=b' '*(-len(data)%4);raw=blob[start:]
 target.write_bytes(struct.pack('<III',0x46546c67,2,len(raw)+len(data)+28)
  +struct.pack('<II',len(data),0x4e4f534a)+data
  +struct.pack('<II',len(raw),0x004e4942)+raw)
 return {'meshVertices':len(pos),'changed':int(changed.sum()),
         'maxMoveMm':round(float(np.linalg.norm(pos-old,axis=1).max()*1000),2)}

def activate_catalog(root):
 p=root/'art/catalog.json';doc=json.loads(p.read_bytes())
 for sid in sorted(TAKE_SHOTS):
  a,=(a for a in doc['shots'][sid]['cast'] if a['role']=='timur')
  assert a['model'] in ('assets/visual/actor07.glb',MODEL)
  a['model']=MODEL
 p.write_text(json.dumps(doc,separators=(',',':'),ensure_ascii=False,allow_nan=False)+'\n')

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('target',type=Path)
 p.add_argument('--strength',type=float,default=.55);p.add_argument('--activate-catalog',type=Path)
 a=p.parse_args();print(fit(a.source,a.target,a.strength))
 if a.activate_catalog:activate_catalog(a.activate_catalog)
