"""Refit the existing actor08 braid over the actual jacket, not bare skin.

The CC0 braid's lower lobes used to lie inside the tailored coat in the
rear shot. Keep the original three strands, tie, skinning, scalp, fringe,
face and proportions. No new material, poly, or performer identity.
"""
from pathlib import Path
import argparse,json
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from glb_material_io import Glb,smooth
from real_wardrobe import arr

def put(g,i,value):
 a=g.doc['accessors'][i];v=g.doc['bufferViews'][a['bufferView']]
 data=np.asarray(value,dtype='<f4').tobytes();off=v.get('byteOffset',0)+a.get('byteOffset',0)
 assert a['componentType']==5126 and len(data)==a['count']*12 and off+len(data)<=len(g.raw)
 g.raw[off:off+len(data)]=data

def backs(tri, xs, ys):
 a=tri[:,0];b=tri[:,1]-a;c=tri[:,2]-a
 div=b[:,0]*c[:,1]-c[:,0]*b[:,1]
 keep=np.abs(div)>1e-8
 a,b,c,div=a[keep],b[keep],c[keep],div[keep]
 ret=[]
 for x,y in zip(xs,ys):
  d=x-a[:,0];e=y-a[:,1]
  f=(d*c[:,1]-e*c[:,0])/div;h=(b[:,0]*e-b[:,1]*d)/div
  ok=(f>=-1e-5)&(h>=-1e-5)&(f+h<=1.00001)
  z=(a[:,2]+f*b[:,2]+h*c[:,2])[ok]
  ret.append(float(z.min()) if len(z) else np.nan)
 return np.asarray(ret)

def refit(source,out):
 g=Glb(source);j=g.doc
 hair=next(n for n in j['nodes'] if n['name']=='actor08_hair')
 coat=next(n for n in j['nodes'] if n['name']=='actor08_male_casualsuit01')
 hp,=j['meshes'][hair['mesh']]['primitives'];cp,=j['meshes'][coat['mesh']]['primitives']
 p=arr(g,hp['attributes']['POSITION']);old=p.copy();idx=arr(g,hp['indices']).reshape(-1,3)
 q=arr(g,cp['attributes']['POSITION']);fi=arr(g,cp['indices']).reshape(-1,3);tris=q[fi]
 tris=tris[(np.min(tris[:,:,0],axis=1)<.064)&(np.max(tris[:,:,0],axis=1)>-.064)&
           (np.max(tris[:,:,1],axis=1)>.981)&(np.min(tris[:,:,1],axis=1)<1.279)]
 # No part of the crown/frontal comb is an eligible low hanging strand.
 unique,inv=np.unique(np.rint(p*100000).astype('i'),axis=0,return_inverse=True)
 f=inv[idx];a=np.concatenate([f[:,0],f[:,1],f[:,0]]);b=np.concatenate([f[:,1],f[:,2],f[:,2]])
 k,l=connected_components(coo_matrix((np.ones(a.size),(a,b)),shape=(len(unique),len(unique))),directed=False)
 labels=l[inv];mask=np.zeros(len(p),dtype=bool)
 for i in np.unique(labels):
  m=labels==i;xyz=p[m]
  if xyz[:,1].min()<1.095 and xyz[:,1].max()<1.279 and np.abs(xyz[:,0]).max()<.070:
   mask|=m
 assert 800<mask.sum()<4400 and all(p[mask,1]<1.279)
 ix=np.where(mask)[0];x,y,z=p[ix].T;wall=backs(tris,x,y);ok=np.isfinite(wall)
 # The upper tail near the nape is deliberately above the collar.
 assert ok[(y>=1.011)&(y<1.205)].mean()>.995 and ok.sum()>3000
 intrusion=np.where(ok,z-wall+.005,0)
 # Use one smooth fit curve for all three interlaced strands; preserving their
 # contact spacing avoids clipping a single lobe onto a flat sheet.
 knots=np.linspace(.986,1.279,50)
 depth=[]
 for r in knots:
  neighbourhood=(abs(y-r)<.014)&ok
  requested=max(0,float(np.quantile(intrusion[neighbourhood],.99))) if neighbourhood.any() else 0
  depth.append(min(.071,requested))
 depth=np.asarray(depth)
 if np.any(depth):depth=np.maximum(depth,np.r_[depth[0],depth[:-1]]*.94)
 bend=np.interp(y,knots,depth)*(1-smooth(y,1.216,1.270))
 # Interpolated contact fit deforms only back coordinates, never the existing
 # skull or eyes. Under a close-up the strand's oval is still present.
 p[ix,2]-=bend.astype('f')
 ac=j['accessors'][hp['attributes']['POSITION']];ac['min']=p.min(0).tolist();ac['max']=p.max(0).tolist()
 put(g,hp['attributes']['POSITION'],p)
 # Normal transform for z' = z - bend(y), using numerical smooth derivative.
 n=arr(g,hp['attributes']['NORMAL']);dy=np.gradient(depth,knots)
 f0=1-smooth(y,1.216,1.270);t=np.clip((y-1.216)/(.054),0,1)
 dd=np.interp(y,knots,dy)*f0-np.interp(y,knots,depth)*6*t*(1-t)/.054
 active=ix[bend>1e-5];slopes=dd[bend>1e-5]
 n[active,1]+=n[active,2]*slopes.astype('f');n[active]/=np.linalg.norm(n[active],axis=1,keepdims=True)
 put(g,hp['attributes']['NORMAL'],n)
 out.write_bytes(g.finish())
 t=y<1.215;baseline=int(np.count_nonzero(ok&t&(z>wall)));after=int(np.count_nonzero(ok&t&(p[ix,2]>wall)))
 assert after<baseline*.28,(baseline,after)
 return dict(verticesFitted=int(np.count_nonzero(bend>1e-5)),withBackSurface=int(ok.sum()),
             restClothPenetrationProbesBefore=baseline,restClothPenetrationProbesAfter=after,
             maxBackShiftMm=round(1000*float(bend.max()),2),groomTopAndSkinningUnchanged=True)

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('target',type=Path);a=p.parse_args()
 print(json.dumps(refit(a.source.read_bytes(),a.target)))
