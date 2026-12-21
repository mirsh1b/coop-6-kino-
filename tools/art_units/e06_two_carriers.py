"""E06.S04 R3, civilian transfer (0–23 s). One physical load between two viewpoints.
The stop signal, body tracks and contact geometry share a single metre/second clock.
No branch changes, unrelated route shots, external meshes or private documents.
"""
from pathlib import Path
from math import sin, cos, pi, radians, degrees, hypot
import random
from e03_court_model import Model
from e06_relief_square import ROOT, V, palettes, drizzle
from e02_street_reels import MODELS, tr, rig, hand, write
from e04_balance import bake
from e04_reels import at
from e06_relief_walk import bounded_linear
from merge_unit import write as merge

DURATION=23
TRAVEL=[(0,-2.10,4.90),(5.5,-2.10,4.90),(7.7,-1.96,4.96),(10,-1.47,5.08),(13,-.65,5.14),(16,.14,5.14),(18,.51,5.11),(19.8,.61,5.09),(23,.61,5.09)]
WHEELS={'nw':(-.37,.24),'ne':(.37,.24),'sw':(-.37,-.24),'se':(.37,-.24)}
def equipment():
 m=palettes(Model());n='handoff_dolly'
 for k,col,rough,metal in [('canvas','4c665c',.97,0),('webbing','776e59',.99,0),('rag','ab9e81',.95,0),('underpaint','a99870',.58,.22),('rim','82938d',.52,.46),('asphalt','454d4e',.86,0),('gravel','778080',.85,0),('standing_water','586d70',.16,.35),('mat_edge','464842',.87,0)]:
  m.mat(k,col,rough,metal)
 m.box(n,'rim',(0,0,.237),(1.04,.595,.046))
 for k in range(10):m.box(n,'oak',((k-4.5)*.099,0,.27),(.097,.559,.034))
 for j in [-1,1]:
  y=j*.298
  for x in [-.48,.48]:
   m.tube(n,'rail',(x,y,.265),(x,y,1.042),.017,12)
   for z in [.315,.921]:m.tube(n,'underpaint',(x,y,z),(x,y,z+.016),.021,12)
  m.tube(n,'steel',(-.48,y,1.040),(.48,y,1.040),.017,16)
  for mid in [-.235,.285]:
   m.tube(n,'rubber',(mid-.125,y,1.040),(mid+.125,y,1.040),.028,20)
   for i in range(-4,5):m.tube(n,'black',(mid+i*.024,y,1.040),(mid+i*.024+.0024,y,1.040),.0288,14)
  m.box(n,'enamel',(0,y,.307),(1.045,.027,.063))
 for side,(x,y) in WHEELS.items():
  for off in (-.033,.033):m.box(n,'steel',(x,y+off,.141),(.061,.012,.139))
  m.box(n,'rail',(x,y,.208),(.12,.098,.021))
  w='handoff_wheel_'+side
  for mat,off,r in [('rubber',.030,.085),('rim',.032,.053),('steel',.034,.022)]:
   m.tube(w,mat,(0,-off,0),(0,off,0),r,24)
  for j in [-1,1]:m.box(w,'underpaint',(.030,j*.033,.011),(.017,.002,.006))
 # Three packed canvas bundles: seam relief, sag between straps, handles, and stitched hems.
 for k,(cx,cy,cz,wid,deep,high,phase) in enumerate([(-.235,.0,.304,.44,.49,.25,0),(.235,.012,.304,.44,.46,.244,1.3),(-.012,-.015,.559,.44,.31,.162,.75)]):
  X,Y=wid*.5,deep*.5
  def top(x,y):return cz+high-.041*((x/X)**4+(y/Y)**4)+.007*cos(19*x+phase)*cos(16*y)-.022*sum(max(0,1-abs(x-q)/.029) for q in (-.106,.108))
  def pt(x,y):return cx+x,cy+y,top(x,y)
  for i in range(16):
   x0=-X+wid*i/16;x1=x0+wid/16;strap=abs((x0+x1)/2-.108)<.020 or abs((x0+x1)/2+.106)<.020
   ma='webbing' if strap else ('canvas' if k!=1 else 'rag')
   for j in range(9):
    y0=-Y+deep*j/9;y1=y0+deep/9
    m.quad(n,ma,pt(x0,y0),pt(x1,y0),pt(x1,y1),pt(x0,y1))
   for j in (-1,1):
    y=j*Y;m.quad(n,ma,(cx+x0,cy+y,cz),(cx+x1,cy+y,cz),pt(x1,y),pt(x0,y))
  for j in (-1,1):
   x=j*X;m.quad(n,'canvas',pt(x,-Y),pt(x,Y),(cx+x,cy+Y,cz),(cx+x,cy-Y,cz));m.tube(n,'seams',(cx+x,cy-Y,cz+.019),(cx+x,cy+Y,cz+.019),.003,7)
  for j in [-1,1]:
   y=cy+j*.11;prev=None
   for i in range(10):
    xx=-.064+i*.128/9;zz=top(xx,j*.11)+.039*sin(pi*i/9)
    point=(cx+xx,y,zz)
    if prev:m.tube(n,'webbing',prev,point,.005,7)
    prev=point
 # Crumbled edges stand above a shallow rain-filled depression. Baked civic pavement is the bottom, not a transparent hole.
 rnd=random.Random(63154);s='handoff_surface';cx,cy=-1.73,4.66
 angles=[2*pi*i/31 for i in range(31)];radii=[rnd.uniform(.90,1.10) for _ in angles]
 def ring(i,r,z):a=angles[i];return cx+.157*r*radii[i]*cos(a),cy+.121*r*radii[i]*sin(a),z
 for i in range(31):
  j=(i+1)%31
  m.quad(s,'asphalt',ring(i,1.34,.0055),ring(j,1.34,.0055),ring(j,1,.030),ring(i,1,.030))
  m.quad(s,'gravel',ring(i,1,.030),ring(j,1,.030),ring(j,.73,.011),ring(i,.73,.011))
  m.mesh[s]['standing_water'].face([(cx,cy,.010),ring(i,.735,.010),ring(j,.735,.010)])
 for i in range(28):
  a=rnd.uniform(0,2*pi);r=rnd.uniform(1.1,1.75);xx=cx+.157*r*cos(a);yy=cy+.121*r*sin(a)
  m.box(s,'gravel',(xx,yy,.010),(rnd.uniform(.005,.02),rnd.uniform(.006,.014),.012))
 # A recessed ribbed mat gives the threshold an actual textured relief in the foreground.
 n='handoff_threshold';m.box(n,'mat_edge',(-3.53,6.12,.014),(1.33,.58,.020))
 for i in range(28):m.box(n,'rubber',(-4.158+i*.0465,6.12,.026),(.017,.52,.008))
 return m

def movements():
 paths={
 'denis':[(0,-1.79,4.24,169),(2.6,-1.80,4.23,177),(5.4,-1.79,4.23,172),(7.5,-1.60,4.15,146),(9.7,-1.17,3.76,98),(12.3,-1.18,3.85,-105),(15.2,-1.70,4.38,-114),(18,-2.02,4.49,-124),(20.5,-2.06,4.37,-110),(23,-2.06,4.14,-81)],
 'vera':[(0,-1.80,5.57,-9),(2.6,-1.80,5.55,-4),(5.4,-1.81,5.54,-8),(7.7,-1.62,6.03,-56),(10,-1.73,6.25,-123),(12,-2.24,6.10,-106),(15,-2.53,5.94,-81),(18,-2.40,5.77,-75),(20.8,-2.28,5.57,-82),(23,-2.18,5.30,-82)],
 'older':[(0,-3.64,6.88,2),(7,-3.64,6.88,2),(10,-3.61,6.55,9),(13,-3.50,6.08,20),(16,-3.42,5.74,11),(18.7,-3.04,5.20,44),(21,-2.70,4.71,13),(23,-2.63,4.37,12)],
 'archivist':[(0,-3.48,7.34,-5),(8,-3.48,7.34,-5),(11,-3.49,7.21,6),(15.2,-3.68,6.62,-14),(18,-3.76,6.17,4),(20.4,-3.83,5.70,13),(23,-3.89,5.25,10)],
 }
 ts=sorted({i*.25 for i in range(93)}|{q[0] for q in TRAVEL}|{2.6,3.8,4.6,5.4,6.5,7.5,19.5,20.9,22.2})
 props={'handoff_dolly':[]};actors={};targets={};ks=[]
 for i,s in enumerate(('gleb','marina')):
  j=-1 if not i else 1;coming=.85 if i else .67;track=[]
  for t in ts:
   x,y=at(TRAVEL,t);dist=at([(0,coming),(1.6,.41),(3.8,0),(23,0)],t)[0]
   track.append([t,x-.22-.69*dist,y+j*(.665+.32*dist),153 if j<0 else 31])
  paths[s]=track
 roll=0;last=None
 for t in ts:
  x,y=at(TRAVEL,t);roll+=hypot(x-last[0],y-last[1]) if last else 0;last=(x,y);props['handoff_dolly'].append((t,x,y,0))
  for n,(dx,dy) in WHEELS.items():props.setdefault('handoff_wheel_'+n,[]).append((t,x+dx,y+dy,.085,0,degrees(roll/.085),0))
  for r,j,pad,side in [('gleb',-1,-.235,'r'),('marina',1,-.235,'l'),('denis',-1,.285,'l'),('vera',1,.285,'r')]:
   # The two original hands stay engaged until well AFTER both replacements hold the rail.
   w=at([(0,0),(1.6,0),(3.8,1),(23,1)],t)[0] if r in ('gleb','marina') else at([(0,1),(5.4,1),(6.5,.4),(7.5,0),(23,0)],t)[0]
   targets.setdefault((r,side),[]).append([t,x+pad,y+j*.317,1.056,w])
 for i,(r,track) in enumerate(paths.items()):
  neck=[(0,9,(-1)**i*5,0),(2.5,16,6-i*2,0),(4.5,19,(-1)**i*7,1),(7,8,2+i,0),(9.3,1,7-i*2,0),(13,6,12-i,1),(15.6,0,9-i*2,0),(19,4,7-i*2,0),(23,6,-5+i,-1)]
  a=actors[r]=rig(track,neck)
  if r in ('gleb','marina'):a['drop']=[[0,0],[1.6,0],[3.75,-.089],[7,-.097],[16,-.079],[20,-.075],[23,-.074]];a['spine']=[[0,1,0,0],[2.5,4,0,0],[3.8,9,0,0],[6.5,12,0,0],[13,7,0,0],[19.8,4,0,0],[23,4,0,0]]
  if r in ('denis','vera'):
   # Lead with an open palm beside a moving person, not a clipping contact against their body.
   q='r' if r=='denis' else 'l';sign=1 if r=='denis' else -1;tags=[]
   for t in ts:
    px,py,yaw=at(track,t);a0=radians(yaw);fw=(sin(a0),-cos(a0));rt=(cos(a0),sin(a0));w=at([(0,0),(10,0),(12.5,.80),(16,.94),(19,.68),(21,0),(23,0)],t)[0];tags.append([t,px+.39*fw[0]+sign*.24*rt[0],py+.39*fw[1]+sign*.24*rt[1],1.066+.023*sin(t*.94),w])
   hand(a,q,tags,[[0,.03],[23,.03]])
  for (who,h),tags in targets.items():
   if who==r:
    hand(a,h,tags,[[q[0],q[4]*.65] for q in tags]);a['hands'][h]['pad']='palm_locked'
  bake(a,23)
  for side,v in a['feet'].items():a['feet'][side]=bounded_linear(v)
 props={name:tr(*v) for name,v in props.items()};props.update(drizzle(133,23))
 for i in range(3):
  props[f'shelter_canopy_{i+1}']={'morph':{'spread':[[0,1],[23,1]]}}
  props[f'shelter_runner_{i+1}']=tr((0,1.24+.9*i,1.43+.2*i,1.65),(23,1.24+.9*i,1.43+.2*i,1.65))
 return actors,props

def cameras(r,actors,props):
 s=-1 if r=='denis' else 1
 direction=[(0,-1.74,4.66,.25),(1.5,-2.16,4.66,.73),(3.8,-2.33,4.60,1.05),(5.2,-2.32,4.60,1.05),(7,-1.95,4.90,1.02),(9.5,-1.14,5.14,1.10),(12,-3.57,6.22,1.38),(15.8,-3.42,5.72,1.31),(18.7,-3.04,5.20,1.32),(21,-2.76,4.71,1.32),(23,-2.64,4.33,1.29)] if s<0 else [(0,-2.19,5.17,.92),(1.5,-2.45,5.27,1.06),(3.8,-2.33,5.20,1.05),(5.2,-2.33,5.20,1.05),(7,-2.09,5.24,.99),(9.5,-1.47,5.10,1.02),(12,-3.57,6.46,1.35),(15.2,-3.65,6.65,1.39),(18,-3.75,6.19,1.40),(20.4,-3.85,5.70,1.39),(23,-3.90,5.25,1.36)]
 tt=sorted({t*.25 for t in range(93)}|{q[0] for q in direction});lines=[]
 for t in tt:
  tx,ty,tz=at(direction,t);px,py,_=at(actors[r]['root'],t);dx=tx-px;dy=ty-py;d=max(hypot(dx,dy),.001)
  # Optical centre is just ahead of the chest/helmet, not a floating crane.
  x=px+.245*dx/d;y=py+.245*dy/d;z=(1.552 if s<0 else 1.515)+.009*sin(t*2.35)
  lines.append([t,x,y,z,tx,ty,tz,at([(0,21.5),(3.8,25),(6.5,24),(10,20),(15.5,22),(23,21)],t)[0]])
 return lines

def create(root=ROOT):
 root=Path(root);attrs={};actors,p=movements();mod=V+'e06_handoff_dolly.glb';equipment().emit(root/mod)
 for n,r in [(5,'denis'),(6,'vera')]:
  key='E06.S04.P%02d'%n;clip=V+f'clips/ce06s04p{n:02}.json'
  write(root/clip,dict(version=1,clock='shot',baked=True,duration=DURATION,camera=cameras(r,actors,p),actors=actors,props=p));attrs[key]=dict(set='courtyard',setup='measured',model=V+'e06_shelter.glb',dressing={'model':mod},cast=[dict(role=q,model=V+MODELS[q]+'.glb') for q in actors],clip=clip)
 merge(root,'E06',dict(schema=1,shots=attrs),attrs)
if __name__=='__main__':create()
