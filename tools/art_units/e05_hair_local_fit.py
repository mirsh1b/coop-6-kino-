"""Refit exact positively identified cards, not the scalp, face, colours, screens or lighting.
A coarse original card can intersect the curved scalp BETWEEN cleared vertices.
Both fixed materials and feathered fibers from the prior grooming pass remain unchanged.
"""
from pathlib import Path
import argparse,struct,json
from collections import defaultdict
import numpy as np
from e05_hair_refine import ROOT,glb,primitive,array,rays,append,norm
# Face IDs from physical skinned-mesh rays in E05.S06.P01/02@0ms. Both sets were sampled
# through source RGB alpha; most disputed scalp points hit alpha 255 cards slightly behind skin.
PATCH={21:(210,222,223,346,347,348,356,357),
       22:(13,14,307,308,314,542,543,852,857,1118,1119,1120,1212,1550,1578,1812,1970,2057,2123,2137)}
def dump(doc,raw,path):
 while len(raw)%4:raw.append(0)
 doc['buffers'][0]['byteLength']=len(raw)
 j=json.dumps(doc,separators=(',',':'),allow_nan=False).encode();j+=b' '*((-len(j))%4)
 path.write_bytes(struct.pack('<III',0x46546c67,2,len(raw)+len(j)+28)+struct.pack('<II',len(j),0x4e4f534a)+j+struct.pack('<II',len(raw),0x004e4942)+raw)
def fit(source,target,i):
 doc,raw=glb(source);node,h=primitive(doc,f'actor{i}_hair');_,face=primitive(doc,f'actor{i}_face')
 old=bytes(raw);A=h['attributes'].copy();P0=array(doc,raw,A['POSITION']);N0=array(doc,raw,A['NORMAL']);U0=array(doc,raw,A['TEXCOORD_0'])
 J0=array(doc,raw,A['JOINTS_0']);W0=array(doc,raw,A['WEIGHTS_0']);F=array(doc,raw,h['indices']).reshape(-1,3)
 fp=array(doc,raw,face['attributes']['POSITION']);sf=fp[array(doc,raw,face['indices']).reshape(-1,3)]
 top=fp[:,1].max();skull=sf[sf[:,:,1].min(axis=1)>top-.234];base=np.array([0,top-.092,.056 if i==21 else .059])
 def geometric_edge(a,b):
  return tuple(sorted((tuple(round(float(x),5) for x in P0[a]),tuple(round(float(x),5) for x in P0[b]))))
 def edges(t):
  a,b,c=t
  return ((a,b),(b,c),(c,a))
 primary=set(PATCH[i]);physical=set(geometric_edge(a,b) for k in primary for a,b in edges(F[k]))
 P=P0.astype(float).tolist();N=N0.astype(float).tolist();U=U0.astype(float).tolist();J=J0.tolist();W=W0.tolist()
 P0=P0.astype(float);done={};mark=set();targeted={a for k in primary for a in map(int,F[k])}
 def make(parts):
  ids=list(parts);weights=np.array([parts[k] for k in ids])
  P.append((P0[ids]*weights[:,None]).sum(axis=0).tolist())
  N.append(norm((N0[ids]*weights[:,None]).sum(axis=0)).tolist())
  U.append((U0[ids]*weights[:,None]).sum(axis=0).tolist())
  joint_weights=defaultdict(float)
  for q,v in parts.items():
   for j,w in zip(J0[q],W0[q]):joint_weights[int(j)]+=float(w)*v
  top4=sorted(joint_weights.items(),key=lambda item:-item[1])[:4]
  top4+=[(0,0.)]*(4-len(top4))
  total=sum(v for _,v in top4)
  J.append([j for j,_ in top4]);W.append([v/total for _,v in top4]);return len(P)-1
 def mid(a,b):
  key=tuple(sorted((a,b)))
  if key not in done:done[key]=make({a:.5,b:.5})
  return done[key]
 out=[];selected_result=[];neighbors=0
 for k,t in enumerate(F):
  a,b,c=map(int,t);split=[geometric_edge(s,e) in physical for s,e in edges((a,b,c))]
  if not any(split):out.append([a,b,c]);continue
  if k in primary:
   x,y,z=mid(a,b),mid(b,c),mid(c,a);mark.update((x,y,z))
   # 12 triangles per struck card: not just cleared corners; keep the curved interior also outside.
   for uvtri in ([a,x,z],[x,b,y],[z,y,c],[x,y,z]):
    u,v,w=uvtri
    # Compute new interpolation from original (position and UV), including two already split edge points.
    if max(uvtri)>=len(P0):
     center_xyz=np.mean(np.array(P)[uvtri],axis=0);center_nor=norm(np.mean(np.array(N)[uvtri],axis=0));center_uv=np.mean(np.array(U)[uvtri],axis=0)
     joint_weights=defaultdict(float)
     for tt in uvtri:
      for j,f in zip(J[tt],W[tt]):joint_weights[int(j)]+=float(f)/3
     top4=sorted(joint_weights.items(),key=lambda item:-item[1])[:4]
     top4+=[(0,0.)]*(4-len(top4));total=sum(f for _,f in top4)
     P.append(center_xyz.tolist());N.append(center_nor.tolist());U.append(center_uv.tolist())
     J.append([j for j,_ in top4]);W.append([f/total for _,f in top4]);new=len(P)-1
    else:new=make({u:1/3,v:1/3,w:1/3})
    mark.add(new);out.extend([[u,v,new],[v,w,new],[w,u,new]]);selected_result.extend(out[-3:])
  else:
   neighbors+=1
   boundary=[]
   for (u,v),fl in zip(edges((a,b,c)),split):
    boundary.append(u)
    if fl:q=mid(u,v);boundary.append(q);mark.add(q)
   center=make({a:1/3,b:1/3,c:1/3});mark.add(center)
   out.extend([[u,v,center] for u,v in zip(boundary,boundary[1:]+boundary[:1])])
 # Bring on-target corners/midpoints outward only; deep tucked original roots outside
 # the measured local zone are untouched. UV texels, colours and materials are identical.
 P=np.asarray(P,dtype=float);move=np.zeros(len(P));ids=np.asarray(sorted(mark|targeted));values=P[ids]
 oldg=rays(values,base,skull)
 # If the measured surface shows a deep internal anchor, leave it in place.
 ms=np.where(oldg>-.009,np.maximum(0,(.00205 if i==21 else .00145)-oldg),0)
 ms=np.minimum(ms,.0052 if i==21 else .00445)
 P[ids]+=norm(P[ids]-base)*ms[:,None];move[ids]=ms
 cams=np.asarray(selected_result,dtype=int);r0=np.array([.50,.25,.25])
 read=P[cams];samples=np.concatenate((read.mean(axis=1),read[:,0]*r0[0]+read[:,1]*r0[1]+read[:,2]*r0[2]))
 resulting=rays(samples,base,skull)
 assert resulting.min()>-.0047
 h['indices']=append(doc,raw,np.asarray(out).reshape(-1),'SCALAR',5123,34963)
 for key,value,fmt in [('POSITION',P,'VEC3'),('NORMAL',N,'VEC3'),('TEXCOORD_0',U,'VEC2'),('JOINTS_0',J,'VEC4'),('WEIGHTS_0',W,'VEC4')]:
  c=doc['accessors'][A[key]]['componentType'];h['attributes'][key]=append(doc,raw,value,fmt,c,34962,key=='POSITION')
 assert np.isclose(np.asarray(W).sum(axis=1),1,atol=.0002).all() and raw[:len(old)]==old
 dump(doc,raw,target)
 return {'actor':i,'selectedCards':len(primary),'tJunctionsAvoidedAtAdjacentCards':neighbors,'maxShiftMm':round(1000*float(move.max()),3),
  'insideSamplesAfter':int((resulting<0).sum()),'checkedInteriorProbes':len(resulting),'newTriangles':len(out)-len(F),'oldBinaryExact':True,'textureAndShadeUntouched':True}
if __name__=='__main__':
 arg=argparse.ArgumentParser();arg.add_argument('--root',type=Path,default=ROOT);arg.add_argument('--before',type=Path,required=True);q=arg.parse_args()
 print(json.dumps([fit(q.before/f'actor{i}.glb',q.root/'assets/visual'/f'actor{i}.glb',i) for i in [21,22]]))
