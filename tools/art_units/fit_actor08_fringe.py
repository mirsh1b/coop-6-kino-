"""Recomb the front of the authored braid locally over the brow. No UV, texture,
skin weights, skeleton, wardrobe or back of the braid is replaced."""
from pathlib import Path
import math, json, struct, argparse
import numpy as np

def smooth(a,b,x):
 q=np.clip((x-a)/(b-a),0,1);return q*q*(3-2*q)

def fit(source,target,strength=.65):
 blob=bytearray(source.read_bytes());ln=struct.unpack_from('<I',blob,12)[0];doc=json.loads(blob[20:20+ln]);bufStart=28+ln
 node=next(o for o in doc['nodes'] if o.get('name')=='actor08_hair');prim=doc['meshes'][node['mesh']]['primitives'][0];attrs=prim['attributes']
 def arr(i):
  ac=doc['accessors'][i];v=doc['bufferViews'][ac['bufferView']];assert ac['componentType']==5126 and ac['type']=='VEC3' and v.get('byteStride',12)==12
  return np.ndarray((ac['count'],3),dtype='<f4',buffer=blob,offset=bufStart+v.get('byteOffset',0)+ac.get('byteOffset',0))
 P=arr(attrs['POSITION']);N=arr(attrs['NORMAL']);old=P.copy();x,y,z=old.T;cy=1.332;cz=.047;dy=y-cy;dz=z-cz
 # Forward hair shape clears the brow; the longer braid, nape and crown keep
 # their original three-dimensional contours. Smooth across duplicated seams.
 forward=smooth(-.015,.043,z);temple=1-.28*smooth(.048,.092,np.abs(x))
 shoulder=smooth(1.235,1.29,y);crown=1-smooth(1.361,1.412,y)
 ang=(.72+ .04*np.tanh(x*28))*strength*forward*temple*shoulder*crown
 c=np.cos(ang);s=np.sin(ang);P[:,1]=cy+dy*c+dz*s;P[:,2]=cz+dz*c-dy*s
 moving=np.abs(ang)>1.e-6;P[~moving]=old[~moving]
 # Unit normals are affected by the same local sweep; unrelated normals unchanged.
 nv=N.copy();nx,ny,nz=nv.T;N[:,1]=ny*c+nz*s;N[:,2]=nz*c-ny*s;N[~moving]=nv[~moving]
 ac=doc['accessors'][attrs['POSITION']];ac['min']=P.min(0).tolist();ac['max']=P.max(0).tolist()
 j=json.dumps(doc,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode();j+=b' '*(-len(j)%4)
 raw=blob[bufStart:];target.write_bytes(struct.pack('<III',0x46546c67,2,len(raw)+len(j)+28)+struct.pack('<II',len(j),0x4e4f534a)+j+struct.pack('<II',len(raw),0x004e4942)+raw)
 return dict(vertices=len(P),changed=int(moving.sum()),maxMm=float(np.linalg.norm(P-old,axis=1).max()*1000))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('target',type=Path);p.add_argument('--strength',type=float,default=.65);a=p.parse_args();print(fit(a.source,a.target,a.strength))
