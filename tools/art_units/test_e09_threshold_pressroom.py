"""Public workshop geometry only; never certifies a motion/sound viewing."""
from pathlib import Path
import json,struct,sys
import numpy as np
from e09_threshold_pressroom import SHELL,IDS,PREFIX,read
R=Path(sys.argv[1] if len(sys.argv)>1 else Path(__file__).resolve().parents[2])
def tris(g,b,node):
 m=next(m for m in g['meshes'] if m['name']==node)
 def buf(i,ty,shape):
  a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];return np.frombuffer(b,dtype=ty,offset=v.get('byteOffset',0)+a.get('byteOffset',0),count=a['count']*shape).reshape(-1,shape)
 ps=[]
 for p in m['primitives']:
  xyz=buf(p['attributes']['POSITION'],'<f4',3)[:,[0,2,1]].astype(float);xyz[:,1]*=-1
  i=p['indices'];idx=buf(i,'<u2' if g['accessors'][i]['componentType']==5123 else '<u4',1).ravel()
  ps.append(xyz[idx].reshape(-1,3,3))
 return np.concatenate(ps)
def dist(a,origin,target):
 v=target-origin;v=v/np.linalg.norm(v);p0=a[:,0];e1=a[:,1]-p0;e2=a[:,2]-p0;h=np.cross(v,e2);det=np.einsum('ij,ij->i',e1,h);ok=np.abs(det)>1e-10
 inv=np.divide(1.,det,out=np.zeros_like(det),where=ok);s=origin-p0;u=inv*np.einsum('ij,ij->i',s,h);ok&=(u>=0)&(u<=1);q=np.cross(s,e1);w=inv*np.einsum('j,ij->i',v,q);ok&=(w>=0)&(u+w<=1);t=inv*np.einsum('ij,ij->i',e2,q);ok&=t>.01
 return t[ok].min()if np.any(ok)else np.inf
data=json.loads((R/'art/units/E09.json').read_bytes())['shots']
assert {k for k in data if k.startswith('E09.S05.')}==IDS and all(data[k]['model']==SHELL for k in IDS)
for seat in 'dv':
 g,b=read(R/f'assets/visual/e09_exit_{seat}.glb')
 only=[n['name']for n in g['nodes'] if n['name'].startswith(PREFIX)]
 assert len(only)==len(set(only))==4
 groups={n:tris(g,b,n)for n in ['press_quiet_room',*only]};stats={}
 for key,target,origin,ys,zs in [('inner','proof_press',(4.20,-2.62,1.54),[-2.8,-2.66,-2.50,-2.35,-2.23],[1.27,1.40,1.55,1.65]),('outer','cases',(4.25,-.30,1.50),[-.63,-.50,-.36,-.20,.06,.22,.33],[1.14,1.33,1.55,1.65])]:
  count=0;a=np.array(origin)
  for y in ys:
   for z in zs:
    dest=np.array([6.70,y,z]);first=sorted((dist(mesh,a,dest),n)for n,mesh in groups.items())[0]
    if np.isfinite(first[0])and first[1]==PREFIX+target:count+=1
  assert count>=5,(seat,key,count);stats[key]=count
 # A ray above the inner opening must still hit the physical wall; it is
 # not a deleted wall or a nearby coloured patch.
 a=np.array([4.3,-2.64,2.74]);t=np.array([6.8,-2.64,2.74]);d=dist(groups[PREFIX+'jamb'],a,t)
 assert 1.4<d<1.6
 # Bench/case geometry starts past x=6.06, beyond the original outer-zone
 # cast, not in the live worker's position at x~5.68.
 for k in ('proof_press','cases'):
  x=groups[PREFIX+k][:,:,0];assert x.min()>6.065 and x.max()<7.21
 print(seat,stats,'wall %.3f m'%d)
print('Two genuine unfilled sight openings, a retained wall and distinct native background equipment. Not A/V acceptance.')
