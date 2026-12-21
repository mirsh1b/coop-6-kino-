"""One continuous opt-in 38s bodycam. Only common public dressing is ever built
for this observer. It tracks the people; the two playable views keep their own cuts."""
from pathlib import Path
from copy import deepcopy
from math import hypot,sin,dist
from tempfile import TemporaryDirectory
import json
from e04_balance import vector
from e04_reels import at
from e06_relief_transfer import layer
from e06_wait_at_ramp import pose
from e06_wait_sling import append as append_sling,mix,add
from e06_wait_props import append as append_fixed
from e06_stationary_platform import load,write,V,MOBILE
from merge_unit import write as merge
ROOT=Path(__file__).resolve().parents[2];SID='E06.S02.P90'
def track(v):return isinstance(v,list) and v and isinstance(v[0],list)
def stack(a,b,trail=()):
 if isinstance(a,dict) or isinstance(b,dict):
  a=a or {};b=b or {};return {k:stack(a.get(k),b.get(k),trail+(k,)) for k in sorted(a.keys()|b.keys())}
 if track(a) or track(b):
  a=a or [];b=b or []
  left=deepcopy(a or [[0,*b[0][1:]]]);right=[[round(22+row[0],6),*row[1:]] for row in b]
  if right and left[-1][0]==right[0][0]:left.pop()
  rows=left+right
  if len(rows)>192:
   # Remove only redundant exact holds, never reducing distinct motion keys.
   rows=[v for i,v in enumerate(rows) if i in (0,len(rows)-1) or v[1:]!=rows[i-1][1:] or v[1:]!=rows[i+1][1:]]
  if len(rows)>192 and any(k.startswith('shelter_drizzle_') for k in trail) and trail[-1]=='transform':
   # Threshold keys delimiting visibility repeat the falling position within
   # 1 ms. Coalesce only submillimetre neighbours; keep every position reset.
   keep=[rows[0]]
   for row in rows[1:-1]:
    if row[0]-keep[-1][0]<.004 and max(abs(r-q)for r,q in zip(row[1:],keep[-1][1:]))<.003:continue
    keep.append(row)
   rows=keep+[rows[-1]]
  if len(rows)>192 and any(k.startswith('shelter_drizzle_') for k in trail) and trail[-1]=='visible':
   # A subframe hide on each falling droplet only. Three keys encode each
   # occluded reset and stay within the renderer's 192-key limit at 38s.
   seq={0:rows[0][1],38:rows[-1][1]};start=None
   for j,row in enumerate(rows):
    if row[1]==0 and start is None:start=row[0]
    if start is not None and (row[1]!=0 or j+1==len(rows)):
     end=rows[j-1][0] if row[1] else row[0];mid=(start+end)/2;gap=max(.013,end-start)
     for tt,value in ((mid-gap,1),(mid,0),(mid+gap,1)):
      if 0<tt<38:seq[round(tt,6)]=value
     start=None
   rows=[[tt,v]for tt,v in sorted(seq.items())]
  if len(rows)>192:raise ValueError('track exceeds production budget: '+'.'.join(trail))
  return rows
 if a is not None and b is not None and a!=b:raise ValueError('incompatible property at the live join')
 return deepcopy(a if a is not None else b)
def capture(root,path,grant):
 lm=pose(root,path,grant);who,helper=lm['anton'],lm['porterb'];left,right=who['shoulder_l'],who['shoulder_r'];dx=left[0]-right[0];dy=left[1]-right[1];r=hypot(dx,dy);sx,sy=dx/r,dy/r
 def off(anchor,side,front,z):return add(anchor,[sx*side+sy*front,sy*side-sx*front,z])
 shoulder=off(left,.033,.025,.045);states=[shoulder,off(shoulder,.072,.062,.015),off(shoulder,.155,.095,-.142),off(shoulder,.245,.11,-.310)]
 original=json.loads(path.read_bytes());used=original['actors']['porterb'].get('hands',{})
 side=min('lr',key=lambda s:dist(helper['palm_'+s],states[-1])+(10 if used.get(s,{}).get('keys',[[0,0,0,0,0]])[-1][-1]>.6 else 0))
 return states,mix(helper['palm_'+side],helper['shoulder_'+side],.21),1 if dx>0 else -1
def backing(head,tail,fixed):
 clean=lambda q:{k:v for k,v in q.items() if not k.startswith(('d_','v_'))};a=stack(head['actors'],tail['actors']);p=stack(clean(head['props']),clean(tail['props']))
 # No POV actor head, helmet, private writing, or first-person feed from another seat.
 observer=a.pop('timur')
 return a,p,observer
def compile_clip(head,tail,fixed):
 a,p,observer=backing(head,tail,fixed);off=.61 if fixed else 0.
 # The common kit was constructed on neutral geometry: no opposing seat's
 # private note/earpiece embedded, even in an unused texture or mesh.
 p['relief_wet_sling']['visible']=[[0,0],[21.999,0],[22,1],[38,1]]
 # The sign sits on the same board while moving, including before the shared hold.
 chassis=head['props']['shelter_folded_platform']['transform'];p.setdefault('relief_route_plate',{})['transform']=[[t,0,round(y-4,6),0,0,0,0,1]for t,x,y,*_ in chassis]+[[38,0,-off,0,0,0,0,1]]
 # Alternately frame escort, waiting line and volunteer's face; stop before
 # looking past the rear of the other participant's confidential tablet.
 aim=[(0,1.63,5.74,1.31,46),(2.4,1.74,5.58,1.38,45),(4.9,1.88,5.6,1.27,43),
      (7.2,2.61,4.35,1.33,44),(9.8,1.41,3.54,1.1,43),(12.3,.77,2.85-off*.32,1.18,41),
      (15.8,.78,3.07-off*.73,1.18,39),(18.8,1.73,3.14-off*.89,1.24,43),(21.1,2.23,4.39,1.43,43),
      (23.5,2.19,4.41,1.36,44),(25.8,1.71,3.22-off,1.25,44),(28.4,.88,3.28-off,1.22,40),
      (32,.79,3.28-off,1.2,39),(34.5,1.04,3.62-off,.88,41),(36.3,.81,3.29-off,1.27,40),(38,.81,3.29-off,1.30,40)]
 cam=[]
 for t in sorted({i/4 for i in range(153)}|{k[0]for k in aim}):
  x,y,_=vector(observer['root'],t);u,v,h,f=at(aim,t);s=max(.1,hypot(u-x,v-y));cam.append([t,x+.16*(u-x)/s,y+.16*(v-y)/s,1.55+.008*sin(1.7*t),u,v,h,f])
 return dict(version=1,clock='shot',baked=True,duration=38,camera=cam,actors=a,props=p)
def create(root=ROOT,source_root=None):
 root=Path(root);src=Path(source_root or root);cat=load(src,'art/units/E06.json')['shots'];ordinary=cat['E06.S02.P05'];gr={k:v for k,v in ordinary.items() if k not in ('clip','dressing','cast')};gr['cast']=[r for r in ordinary['cast'] if r['role']!='timur']
 cp=V+'clips/e06_wait_observer.json';mp=V+'e06_wait_observer.glb';fixed=V+'e06_wait_fixed_t.glb';ap=src/ordinary['clip']
 with TemporaryDirectory() as work:
  blank=Path(work)/'neutral.glb';layer('neutral').emit(blank);states,far,sgn=capture(src,ap,ordinary)
  append_sling(blank,root/mp,states,far,sgn,(.44,4));append_fixed(root/mp,root/fixed)
 for mode,mid,end,out in [(False,ordinary['clip'],cat['E06.S02.P09']['clip'],cp),(True,cat['E06.S02.P07']['performances']['B2']['clip'],V+'clips/e06_wait_fixed_d.json',V+'clips/e06_wait_fixed_t.json')]:
  write(root,out,compile_clip(load(src,mid),load(src,end),mode))
 gr.update(clip=cp,dressing={'model':mp},stationaryPlatform=True);merge(root,'E06',dict(schema=1,shots={SID:gr}),[SID])
if __name__=='__main__':
 import sys
 create(*sys.argv[1:])
