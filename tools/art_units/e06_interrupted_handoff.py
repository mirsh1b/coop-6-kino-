"""E06.S04 R1/R2 only. The very same load is held by two people until the
handover is complete. The two witness lenses share actor and equipment clocks.
Neither route spends a second or answers a question on the player's behalf."""
from math import sin,cos,pi,radians,degrees,hypot
from pathlib import Path
from copy import deepcopy
from e02_street_reels import rig,hand,tr,write,MODELS,load
from e04_reels import at
from e04_balance import bake
from e06_relief_walk import bounded_linear
from e06_two_carriers import equipment, WHEELS
from e06_threshold import kit
from e06_relief_square import ROOT,V
from merge_unit import write as merge

D=23
T=sorted({i/6 for i in range(D*6+1)}|{1.7,2.1,2.3,2.65,3.55,4.35,5.1,6.45,7.6,8.35,9.1,10.45,11.3,12.15,13.45,14.4,15.2,16.3,17.1,18.55,19.8,20.8,21.5,22.4})
def detail():
 m=equipment()
 # The camera is a physical item, not the other player's archive. Both docks and
 # both device cases occupy their exact physical coordinates in the following cut.
 extra=kit('v')
 for n in ('shelter_camera_rack','dock_cam_1','dock_cam_2'):m.mesh[n]=extra.mesh[n]
 for k,v in extra.mats.items():m.mats.setdefault(k,v)
 m.mat('seatboard','938879',.82,.05);m.mat('canvasbinding','9ba797',.96,0)
 n='relief_safe_bench'
 for k in range(5):m.box(n,'seatboard',(-2.10,3.82+(k-2)*.07,.492),(.83,.066,.032))
 for x in [-2.42,-1.78]:
  for y in (3.715,3.925):
   m.tube(n,'rim',(x,y,.019),(x,y,.476),.016,12)
   m.box(n,'rubber',(x,y,.016),(.05,.05,.028))
 # A folded, neutral cuff with layered hems. World-space location comes from the
 # SAME active hand/forearm, not a second untracked costume mesh.
 for size,label in [(1,'relief_cloth_cuff'),(1.45,'relief_sleeve_wrap')]:
  n=label
  for i in range(20):
   a,b=2*pi*i/20,2*pi*(i+1)/20
   for j in range(6):
    y=(j-3)*.016
    def p(u,v):return (size*.058*cos(u),v,size*.053*sin(u))
    m.quad(n,'canvasbinding' if j in (0,5) else 'rag',p(a,y),p(b,y),p(b,y+.016),p(a,y+.016))
 return m
def actor_paths(r1,base):
 a={k:deepcopy(v) for k,v in base['actors'].items()}
 end={k:v['root'][-1][1:] for k,v in a.items()}
 start={k:v['root'][0][1:] for k,v in a.items()}
 # Approaches happen in the physical civic square. No change to the exits of the
 # next ten-second take or to the locations of the original entrance and rail.
 if r1:
  paths={'denis':[(2.1,-1.80,4.22,170),(2.65,-1.81,4.23,170),(3.55,-1.90,4.22,155),(5.1,-2.07,4.14,155),(7.6,-2.10,4.03,5),(9.1,-2.10,3.86,5),(12.15,-2.10,3.86,5),(14.4,-2.10,4.03,15),(16.3,-1.94,4.17,42),(19.8,-1.89,4.23,-66)],
  'vera':[(2.3,-1.82,5.54,-8),(4.35,-1.82,5.56,-8),(6.45,-1.83,5.56,-8),(8.35,-1.75,5.56,-6),(10.45,-1.53,5.63,-10),(12.15,-1.22,5.74,-32),(14.4,-1.32,5.77,-88),(18.55,-1.90,5.75,-77)],
  'worker':[(0,-.55,3.72,-81),(3.55,-1.31,3.84,-88),(6.45,-1.73,3.88,-100),(9.1,-1.64,3.85,-84),(12.15,-1.66,3.89,-81),(14.4,-1.55,4.00,51),(18.55,1.12,3.87,93),(21.5,3.02,4.89,144),(D,3.45,5.60,3)]}
 else:
  paths={'denis':[(2.1,-1.79,4.23,173),(4.35,-1.78,4.23,173),(6.45,-1.77,4.23,170),(8.35,-1.69,4.22,159),(10.45,-1.35,4.07,95),(12.15,-1.47,4.26,170),(14.4,-1.73,4.35,-95),(18.55,-2.01,4.28,-98)],
  'vera':[(2.1,-1.81,5.55,-9),(3.55,-2.00,5.68,-113),(5.1,-2.53,5.98,-143),(6.45,-2.477,6.275,155),(7.6,-2.477,6.275,155),(8.35,-2.35,6.00,-25),(10.45,-1.04,5.84,89),(12.15,.62,5.73,94),(13.45,.95,5.37,150),(15.2,1.13,5.425,173),(17.1,1.065,5.40,173),(18.55,.08,5.19,-70),(21.5,-1.69,5.31,-89)],
  'worker':[(0,2.75,5.93,-85),(5.1,1.08,6.32,-72),(8.35,.20,6.19,-84),(10.45,.13,6.06,78),(12.15,.84,6.02,80),(14.4,1.14,6.04,-3),(16.3,1.67,6.00,80),(19.8,2.83,5.85,105),(D,3.45,5.60,3)]}
 for r,ks in paths.items():
  rr=([[0,*start[r]]]+ks+[[D,*end[r]]]) if r in a else ks
  v=rig(rr,[(0,5,0,0),(2.3,14,-4,0),(3.55,21,7,1),(5.1,7,1,1),(7.6,16,-7,0),(9.1,11,7,-1),(12.15,8,2,0),(14.4,11,-7,1),(16.3,4,8,-1),(18.55,7,-2,0),(D,6,-5,0)])
  # In R1 the pelvis lowers onto an actual bench, not underground; soles stay down.
  if r1 and r=='denis':
   v['drop']=[[0,0],[2.1,0],[2.65,-.095],[3.55,-.075],[5.1,-.04],[7.6,-.07],[9.1,-.395],[12.15,-.395],[14.4,-.085],[16.3,0],[D,0]]
   v['spine']=[[0,0,0,0],[2.1,4,0,0],[2.65,18,6,0],[4.35,13,3,1],[9.1,5,0,0],[12.15,7,0,0],[14.4,14,-2,0],[16.3,3,0,0],[D,0,0,0]]
  if not r1 and r=='vera':
   v['drop']=[[0,0],[5.1,-.01],[6.45,-.08],[7.6,-.06],[8.35,-.04],[10.45,0],[13.45,-.04],[15.2,-.08],[17.1,-.143],[18.55,0],[D,0]]
   v['spine']=[[0,1,0,0],[5.1,4,-3,0],[6.45,7,-4,-8],[7.6,8,-4,-7],[8.35,5,-2,0],[12.15,4,0,0],[15.2,10,0,0],[17.1,5,0,0],[D,0,0,0]]
  if not r1 and r=='worker':v['drop']=[[0,0],[11.3,-.03],[12.15,-.14],[13.45,-.09],[14.4,-.05],[15.2,0],[D,0]]
  bake(v,D);v['feet']={k:bounded_linear(z) for k,z in v['feet'].items()};a[r]=v
 return a

def path(v,t):return at(v,t)
def prepare(r1,base):
 a=actor_paths(r1,base);p=deepcopy(base['props']);seq={};hands={}
 def prop(n,t,xyz):seq.setdefault(n,[]).append([t,*xyz])
 def ik(who,side,t,xyz,weight):hands.setdefault((who,side),[]).append([t,*xyz,weight])
 travel=[[0,-2.10,4.90],[2.65,-2.10,4.90],[6.45,-2.10,4.90],[8.35,-2.00,4.93],[10.45,-1.53,5.03],[12.15,-.90,5.11],[15.2,.06,5.12],[18.55,.57,5.10],[20.8,.61,5.09],[D,.61,5.09]]
 # Front wheel stays supported on its fork; wheel spin shares the actual path arc.
 prev=None;roll=0
 for t in T:
  x,y=at(travel,t);roll+=hypot(x-prev[0],y-prev[1]) if prev else 0;prev=x,y
  z=at([(0,0),(2.1,0),(2.65,-.021),(3.55,-.018),(5.1,-.012),(6.45,0),(D,0)],t)[0] if r1 else 0
  prop('handoff_dolly',t,[x,y,z])
  for n,(dx,dy) in WHEELS.items():prop('handoff_wheel_'+n,t,[x+dx,y+dy,.085+z*(1 if n=='se' else .5),0,degrees(roll/.085),0])
  for r,j,pad,s in [('gleb',-1,-.235,'r'),('marina',1,-.235,'l'),('denis',-1,.285,'l'),('vera',1,.285,'r')]:
   # The near or far helper is late only on their true route; the remaining
   # lead demonstrably keeps holding until the relief grips have landed.
   close=(6.45 if r=='gleb' else 7.6);late=close-.90
   w=at([(0,0),(late,0),(close,1),(D,1)],t)[0] if r in ('gleb','marina') else at([(0,1),(2.65 if (r1==(r=='denis')) else 8.35,1),(3.55 if (r1==(r=='denis')) else 9.1,0),(D,0)],t)[0]
   ik(r,s,t,[x+pad,y+j*.317,1.056+z],w)
  for r,j in [('gleb',-1),('marina',1)]:
   old=a[r]['root'];a[r].setdefault('_incoming',[]);d=at([(0,.67 if j<0 else .85),(3.55,.53),(5.1,.38),(6.45 if j<0 else 7.6,0),(D,0)],t)[0]
   a[r]['_incoming'].append([t,x-.22-.69*d,y+j*(.665+.32*d),153 if j<0 else 31])
  # Local neutral camera from dock 1, then back into exactly the same dock. Nadirs are
  # below both people's faces; returning to its rack is shown, never presumed.
  rack=[1.01,5.69,.881];cam=at([[0,*rack],[12.15,*rack],[13.45,1.038,5.70,1.16],[14.4,1.14,5.645,1.19],[15.2,1.18,5.605,1.065],[16.3,1.08,5.68,1.045],[17.1,*rack],[D,*rack]],t) if not r1 else rack
  prop('dock_cam_1',t,cam);prop('dock_cam_2',t,[1.33,5.69,.881])
  if not r1:
   ik('worker','r',t,[cam[0]+.033,cam[1]+.012,cam[2]-.008],at([(0,0),(11.3,0),(12.15,1),(13.45,1),(14.4,1),(15.2,0),(D,0)],t)[0])
   # Vera's existing r track releases the rail earlier: transition from it rather than overwriting it.
   h=hands[('vera','r')][-1]
   if t>=9.1:
    wt=at([(9.1,0),(13.45,0),(14.4,1),(16.3,1),(17.1,1),(18.55,0),(D,0)],t)[0];h[1:]=[cam[0]-.028,cam[1]-.015,cam[2]-.009,wt]
  else:
   # The left wrist leaves the rail, and is held still against Denis' midriff.
   bx,by,ba=at(a['denis']['root'],t);drop=at(a['denis']['drop'],t)[0];yaw=radians(ba)
   xx=bx+.08*cos(yaw)+.22*sin(yaw);yy=by+.08*sin(yaw)-.22*cos(yaw)
   if t<=3.55:
    ik('denis','r',t,[x+.04,y-.317,1.057+z],at([(0,0),(1.7,.1),(2.3,1),(2.65,1),(3.55,.09)],t)[0])
   else:
    ik('denis','r',t,[xx,yy,1.10+drop],at([(3.55,.09),(4.35,.74),(5.1,1),(20.8,1),(21.5,.85),(D,0)],t)[0])
   ik('worker','r',t,[xx+.034,yy+.018,1.11+drop],at([(0,0),(8.35,0),(9.1,.42),(10.45,1),(11.3,1),(12.15,.28),(13.45,0),(D,0)],t)[0])
 p['relief_cloth_cuff']={'visible':[[0,0],[D,0]]};p['relief_sleeve_wrap']={'visible':[[0,0],[D,0]]}
 if r1:p['relief_cloth_cuff']={'worn':{'actor':'denis','bone':'lowerarm_r','offset':[0,.207,0],'rotation':[90,0,0]},'visible':[[0,0],[9.7,0],[9.72,1],[D,1]]}
 else:p['relief_sleeve_wrap']={'worn':{'actor':'vera','bone':'upperarm_l','offset':[0,.096,0],'rotation':[90,0,0]},'visible':[[0,0],[14.7,0],[14.75,1],[D,1]]}
 for n,vals in seq.items():p[n]=tr(*vals)
 for r in ('gleb','marina'):
  v=a[r];v['root']=v.pop('_incoming');v.pop('feet',None);bake(v,D);v['feet']={k:bounded_linear(z) for k,z in v['feet'].items()}
 for (r,side),vals in hands.items():
  hand(a[r],side,vals,[[q[0],.57*q[4]] for q in vals]);a[r]['hands'][side]['pad']='palm_locked'
 return a,p

def near_shoulder_clearance(t,x,y,lens):
 # Keep the R1 Denis camera in the outer aisle as Gleb bends across the rail.
 # A bounded dolly rather than an abrupt zoom: original target, pose and edit
 # remain fixed; slight focal compensation keeps the subject legible.
 def smooth(a,b):
  u=max(0,min(1,(t-a)/(b-a)))
  return u*u*(3-2*u)
 weight=smooth(6.1,7.45)*(1-smooth(8.25,9.05))
 if not weight:return x,y,lens
 return round(x-.55*weight,6),round(y+.15*weight,6),round(lens+3*weight,6)

def lens(a,p,r1,role,old):
 # Distinct coverage: Denis's near rail and receiver; Vera's far handle and the
 # personnel who physically carry its weight. Common last frame cuts on action.
 if r1:
  points=([[0,-1.73,4.66,.25],[2.1,-1.82,4.58,1.05],[2.65,-1.82,4.58,1.04],[4.35,-1.93,4.34,.99],[7.6,-1.96,3.93,.84],[10.45,-2.02,3.67,.75],[12.15,-1.66,3.89,1.25],[15.2,-1.45,5.01,1.05],[19.8,.20,5.05,.72]] if role=='denis' else [[0,-2.18,5.18,.92],[2.3,-1.82,5.199,1.05],[4.35,-1.9,4.23,1.34],[6.45,-2.34,4.60,1.05],[7.6,-2.33,5.217,1.06],[10.45,-2.03,3.77,.80],[13.45,-2.08,3.93,1.16],[16.3,-.17,5.42,1.06],[19.8,.33,5.42,1.07]])
 else:
  points=([[0,-1.73,4.66,.25],[2.65,-1.82,4.58,1.05],[5.1,-2.52,6.05,1.27],[6.45,-2.56,6.25,1.35],[8.35,-2.23,4.57,1.07],[10.45,-1.69,4.72,1.05],[13.45,1.03,5.68,1.18],[15.2,1.16,5.62,1.12],[18.55,1.01,5.68,.88]] if role=='denis' else [[0,-2.18,5.18,.92],[2.65,-1.82,5.20,1.06],[5.1,-2.69,6.26,1.36],[6.45,-2.69,6.27,1.34],[7.6,-2.69,6.27,1.34],[10.45,.76,5.94,1.21],[13.45,1.04,5.70,1.16],[14.4,1.14,5.645,1.19],[15.2,1.18,5.605,1.065],[17.1,1.01,5.69,.90],[19.8,.28,5.10,.77]])
 points.append([D,*old[-1][4:7]]);out=[]
 # Preserve the physical blocking at the edit, not a head-mounted lens stuck
 # in a bending performer's cheeks. Film each witness from their side of the
 # cart; keep the viewing cone in an actor-free aisle throughout the move.
 if r1 and role=='denis':
  eye=[(0,-.54,4.73,1.66),(2.65,-.61,4.70,1.65),(4.35,-.73,4.65,1.61),(5.1,-.95,4.69,1.59),(6.45,-1.45,4.83,1.71),(7.6,-2.36,4.85,1.82),(9.1,-2.76,4.26,1.34),(12.15,-2.72,4.18,1.33),(14.4,-2.64,3.54,1.44),(16.3,-1.71,2.95,1.59),(19.8,-1.18,3.14,1.64),(D,-1.53,3.12,1.56)]
 elif r1:
  eye=[(0,-.59,6.03,1.79),(4.35,-.34,6.11,1.81),(7.6,-.24,6.11,1.90),(12.15,.39,6.08,1.93),(16.3,1.14,6.08,1.90),(19.8,1.67,6.06,1.83),(D,1.31,6.10,1.90)]
 elif role=='denis':
  eye=[(0,-.86,3.12,1.69),(4.35,-.63,3.26,1.82),(7.6,-.63,3.48,1.86),(10.45,-.33,3.34,1.79),(13.45,.38,3.63,1.76),(17.1,1.23,3.91,1.78),(19.8,.31,3.71,1.76),(D,-1.40,3.18,1.64)]
 else:
  eye=[(0,-.40,5.11,1.77),(2.65,-.64,5.00,1.79),(5.1,-1.38,4.90,1.78),(7.6,-1.41,4.93,1.84),(10.45,-.29,4.93,1.82),(13.45,1.81,4.86,1.72),(16.3,1.93,4.83,1.65),(19.8,1.64,4.62,1.85),(D,1.40,4.29,1.82)]
 for t in T:
  u,v,z=at(points,t);x,y,h=at(eye,t);fov=at([(0,41),(2.65,38),(5.1,41),(9.1,38),(12.15,40),(17.1,38),(D,41)],t)[0]
  if r1 and role=='denis':x,y,fov=near_shoulder_clearance(t,x,y,fov)
  out.append([t,x,y,h,u,v,z,fov])
 return out
def make(root=ROOT):
 root=Path(root);gr={};old=load(root/'art/units/E06.json')['shots'];dr=V+'e06_handoff_rest.glb';detail().emit(root/dr)
 for r1 in (True,False):
  src=load(root/old['E06.S04.P05']['clip']);a,p=prepare(r1,src)
  for ix,role in enumerate(('denis','vera')):
   n=(1 if r1 else 3)+ix;g=deepcopy(old[f'E06.S04.P{5+ix:02}']);c=load(root/g['clip']);c.update(camera=lens(a,p,r1,role,c['camera']),actors=a,props=p);g['clip']=V+f'clips/e06_rest_p{n:02}.json';g['dressing']={'model':dr};g['cast'].append({'role':'worker','model':V+MODELS['worker']+'.glb'});write(root/g['clip'],c)
   gr[f'E06.S04.P{n:02}']=g
 merge(root,'E06',dict(schema=1,shots=gr),gr)
if __name__=='__main__':make()
