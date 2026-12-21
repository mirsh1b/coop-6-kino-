"""E07.S02 ordinary paired primary 17-second garage shot. Same civil performance, genuinely different optics."""
import math
from pathlib import Path
from e02_street_reels import MODELS,rig,hand,tr,write
from e04_balance import bake
from e07_civic_link import ROOT,V,LAMP,JOURNAL
from e07_civic_auto import WHEELS,MIRROR,SEAL,PHOTO,CARD,SEAT
from merge_unit import write as merge
CAR=[(0,-.45,-1.34,0),(.68,-.45,-1.34,0),(2,-.30,-.83,0),(3.2,.08,-.02,0),(4.5,.37,.71,0),(5.45,.42,.84,0),(17,.42,.84,0)]
DUR=17
def curve(seq,t):
 for a,b in zip(seq,seq[1:]):
  if t<=b[0]:
   u=max(0,(t-a[0])/(b[0]-a[0]));u=u*u*(3-2*u);return [x+(y-x)*u for x,y in zip(a[1:],b[1:])]
 return seq[-1][1:]
def rn(a):return [round(float(x),5) for x in a]
def way(points,t):return curve(points,t)
def turn(points,t):return curve(points,t)
def cut_frame(t,eye,aim):return rn([t,*curve(eye,t),*curve(aim,t)])
def set_props(props,n,rows):
 props[n]=tr(*[rn(v) for v in rows])
def att(a,side,track,grip):
 hand(a,side,[rn(k) for k in track],grip);a['hands'][side]['pad']='palm_locked'
def car_tracks(tables,times,path):
 props={n:[] for n in ('civic_wagon','civic_windows','civic_mirror',*(f'civic_wheel_{n}' for n in WHEELS))}
 last=None;roll=0
 for t in times:
  x,y,yaw=way(path,t)
  if last:roll+=math.hypot(x-last[0],y-last[1])
  last=x,y
  for n in ('civic_wagon','civic_windows','civic_mirror'):props[n].append((t,x,y,0,0,0,yaw))
  for key,(a,b,c) in WHEELS.items():
   r=math.radians(yaw);props['civic_wheel_'+key].append((t,x+a*math.cos(r)-b*math.sin(r),y+a*math.sin(r)+b*math.cos(r),c,-math.degrees(roll/.307),0,yaw))
 for n,rows in props.items():set_props(tables,n,rows)
 return tables
def common_cabin(props,times,path):
 for n,local in [('civic_clock',(.302,.667,1.159)),('civic_dash_reflect',(.251,.835,1.181)),('civic_crate_a',(-.285,-.84,.77)),('civic_crate_b',(.225,-.89,.77))]:
  rows=[(t,x+local[0],y+local[1],local[2],(-15 if n=='civic_dash_reflect' else 0),0,(0 if n!='civic_crate_b' else 7)) for t in times for x,y,_ in [way(path,t)]];set_props(props,n,rows)
 return props
def score():
 poses={
 'denis':([(0,-2.16,-.77,-164),(2.3,-1.92,-.45,-160),(4.25,-1.67,-.017,-136),(5.26,-1.54,.050,-136),(9.5,-1.54,.05,-136),(12.47,-1.55,.14,176),(15.1,-1.58,.22,167),(17,-1.59,.23,164)],
 [(0,2,9,0),(2.3,1,16,2),(4.4,8,-14,2),(5.7,17,0,-1),(7.5,12,4,0),(10.1,14,9,0),(11.3,9,-14,0),(14.6,4,16,0),(17,1,4,0)]),
 'vera':([(0,2.50,-2.17,-22),(2.5,2.19,-1.49,-46),(4.85,2.03,-.57,-48),(7.3,2.02,.34,-61),(9.37,2.14,.91,-79),(12.8,2.28,1.56,-91),(15.85,2.50,2.08,-74),(17,2.53,2.18,-71)],
 [(0,8,-12,0),(2.6,9,-1,-1),(4.84,8,7,0),(6.1,12,-10,0),(8.2,17,-12,1),(9.45,14,1,-1),(12.4,4,16,0),(14.7,9,-7,0),(17,7,4,0)]),
 'lida':([(0,-2.90,.11,118),(3.2,-2.79,.30,106),(6.9,-2.70,.47,90),(8.3,-2.68,.46,83),(12.2,-2.68,.46,84),(15,-2.71,.56,110),(17,-2.73,.63,109)],
 [(0,3,-12,2),(3.2,3,7,0),(6.3,8,18,0),(8.3,21,0,3),(10.1,12,6,0),(13,8,-6,0),(15,5,4,0),(17,4,-5,0)]),
 'timur':([(0,.96,2.88,-55),(2.3,.96,2.88,-50),(6.2,1.12,2.91,-8),(9.3,1.16,3.01,-16),(13.5,1.06,3.44,-167),(16.4,.95,3.79,-176),(17,.95,3.79,-176)],
 [(0,4,3,0),(3.27,5,-12,1),(6.55,2,10,-1),(9,9,3,0),(12.7,4,-8,0),(16,2,5,0),(17,2,6,0)]),
 'asya':([(0,3.00,2.51,153),(3.1,3.04,2.54,151),(5.6,3.04,2.59,141),(9.7,3.03,2.63,-118),(12.4,3.07,2.67,-124),(17,3.08,2.72,-136)],
 [(0,8,-9,0),(3.2,6,9,0),(6.6,11,4,1),(9.1,5,12,0),(12.7,13,5,0),(15.3,8,-11,0),(17,6,4,0)])}
 actors={};props={};T=sorted({i/8 for i in range(137)}|{q[0] for q in CAR}|{5.83,6.17,6.57,8.35,9.44,9.78,10.15,11.44,12.37,13.48,14.23})
 for i,(r,(root,neck)) in enumerate(poses.items()):
  sp=[(0,0,0,0),(3.4,2,1,0),(5.7,7,-2.4,1),(8.6,6,2,-1),(11,3,-3,0),(14.4,2,1,0),(17,1,0,0)]
  base=rig(root,neck,sp);bake(base,DUR);actors[r]=base
 clipC=rig([[t,*[q+v for q,v in zip(way(CAR,t),[*SEAT[:2],180])]] for t in T],
    [(0,4,1,0),(2.9,5,5,1),(5.1,3,-17,0),(8.5,3,-13,0),(11.2,4,4,0),(13.5,5,13,0),(17,2,-4,0)],
    [(0,0,0,0),(17,1,0,0)],[(0,-.573),(17,-.573)])
 f={s:[] for s in ('l','r')};dr={s:[] for s in f}
 for t in T:
  x,y,yaw=way(CAR,t)
  for s,sg in [('l',-1),('r',1)]:
   f[s].append(rn([t,x+SEAT[0]+sg*.118,y+.515,.427]));dr[s].append(rn([t,x+SEAT[0]+sg*.111,y+.718,.995,1]))
 clipC['feet']=f
 for s in f:att(clipC,s,dr[s],[[0,.54],[17,.54]])
 actors['gleb']=clipC
 car_tracks(props,T,CAR);common_cabin(props,T,CAR)
 # Reach is not driven by the camera: bench L side; the seal moves with a real palm and is the same on both tickets.
 sealpts=[(0,*SEAL),(5.82,*SEAL),(6.22,-1.622,.416,1.139),(7.0,-1.634,.423,1.281),(8.39,-1.684,.444,1.317),(9.42,-1.685,.472,1.308),(10.28,-1.669,.445,1.282),(11.09,-1.637,.418,1.128),(11.40,*SEAL),(17,*SEAL)]
 notepts=[(0,CARD[0]-.028,CARD[1]+.015,CARD[2]+.005),(9.40,CARD[0]-.028,CARD[1]+.015,CARD[2]+.005),(10.15,CARD[0]-.029,CARD[1]+.032,CARD[2]+.056),(10.96,CARD[0]-.122,CARD[1]+.128,CARD[2]+.105),(11.64,CARD[0]-.217,CARD[1]+.138,CARD[2]+.061),(12.23,CARD[0]-.233,CARD[1]+.135,CARD[2]),(17,CARD[0]-.233,CARD[1]+.135,CARD[2])]
 sl=[];nl=[];sh=[];nh=[]
 for t in T:
  x,y,z=curve(sealpts,t);mx,my,mz=curve(notepts,t)
  f=curve([(0,0),(4.9,0),(5.79,1),(11.41,1),(12.0,0),(17,0)],t)[0]
  g=curve([(0,0),(8.58,0),(9.36,1),(12.28,1),(13.22,0),(17,0)],t)[0]
  sl.append((t,x,y,z,8*f,-6*f,12*f));nl.append((t,mx,my,mz,13*g,-6*g,-8*g))
  sh.append((t,x+.012,y-.005,z+.018,f));nh.append((t,mx,my+.007,mz+.012,g))
 att(actors['denis'],'r',sh,[[0,0],[5.75,.71],[10.95,.58],[12.3,0],[17,0]])
 att(actors['lida'],'r',nh,[[0,0],[9.36,.63],[12.23,.51],[13.2,0],[17,0]])
 set_props(props,'civic_wet_seal',sl);set_props(props,'civic_bench_photo',[(0,*PHOTO,0,0,9),(17,*PHOTO,0,0,9)])
 set_props(props,'civic_card_note',nl);set_props(props,'civic_card',[(0,*CARD,0,0,-7),(17,*CARD,0,0,-7)])
 return actors,props
def lens(side):
 if side=='d':
  # Participant sees the driver-side glass close; the mirror/lamp edit is eye-level, then the lens follows the shared check.
  eye=[(0,-2.37,-1.12,1.598),(2.6,-2.10,-.58,1.578),(4.3,-1.48,-.043,1.442),(5.42,-1.42,.022,1.431),(6.65,-1.44,.095,1.466),(9.4,-1.43,.101,1.476),(11.5,-1.44,.14,1.478),(13.70,-1.49,.21,1.546),(17,-1.50,.34,1.547)]
  aim=[(0,-.38,-.72,1.05,27),(2.4,-.78,.11,1.10,33),(4.35,-.65,1.40,1.16,54),(5.45,-.642,1.56,1.172,57),(6.68,-1.66,.446,1.27,38),(7.8,-1.68,.456,1.321,43),(9.66,-1.79,.459,1.27,35),(11.20,-2.32,.56,1.11,34),(13.35,-.37,1.08,1.07,30),(15.9,1.53,2.49,1.31,29),(17,1.31,3.44,1.25,28)]
 else:
  eye=[(0,2.42,-2.29,1.635),(2.45,2.19,-1.57,1.593),(4.84,1.99,-.67,1.554),(7.3,1.97,.245,1.557),(9.34,2.04,.87,1.584),(12.7,2.20,1.44,1.605),(15.85,2.405,1.98,1.594),(17,2.47,2.03,1.599)]
  aim=[(0,-.32,-1.61,.80,25),(2.45,-.01,-.40,.79,27),(4.7,.45,.90,.86,28),(6.6,1.31,-.86,.907,41),(8.4,.98,.46,.91,31),(10.8,2.83,2.71,1.19,32),(13.4,2.94,2.72,1.18,30),(15.25,2.80,2.71,1.29,34),(17,1.49,3.79,1.33,26)]
 return [cut_frame(t,eye,aim) for t in sorted({i/4 for i in range(69)}|{q[0] for q in eye+aim})]
def pair(root,actors,props,script):
 keys={}
 for tag,num,view in script:
  p=V+'clips/ce07s02p'+num+'.json';write(root/p,dict(version=1,clock='shot',baked=True,duration=view[-1][0],camera=view,actors=actors,props=props))
  keys['E07.S02.P'+num]=dict(set='courtyard',setup='measured',model=V+'e07_civic_link.glb',dressing={'model':V+'e07_civic_auto.glb'},cast=[dict(role=r,model=V+MODELS[r]+'.glb') for r in actors],clip=p)
 merge(root,'E07',{'schema':1,'shots':keys},keys)
 return keys
def create(root=ROOT):
 root=Path(root);a,p=score();return pair(root,a,p,[(tag,num,lens(tag)) for tag,num in [('d','01'),('v','02')]])
if __name__=='__main__':
 import sys
 create(*sys.argv[1:])
