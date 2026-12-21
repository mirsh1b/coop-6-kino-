"""Existing E07.S02 R2: a second civil inspection lane. Gleb keeps the lid closed.
The cabin's rain-shutter grip, sliding wing and outside vent share one travel curve.
The following common lane exit is reached on its pre-existing car and feet marks.
"""
from pathlib import Path
from math import hypot,degrees,radians,cos,sin
from copy import deepcopy
from e02_street_reels import load,write,tr
from e07_civic_auto import detail,finish,WHEELS,MIRROR
from e07_civic_take import way,rn,att
from merge_unit import write as merge
ROOT=Path(__file__).resolve().parents[2];V='assets/visual/'
def make_dressing(dst):
 m=detail()
 # Original civil vehicle and closed trunk unchanged. The secondary protective
 # flap and small inspection controls belong solely to this already authored route.
 m.mat('painted_lip','758682',.69,.2);m.mat('pressed_edge','acb7ac',.54,.41)
 n='civic_rain_lip'
 m.box(n,'painted_lip',(0,0,-.055),(.009,.247,.111));m.box(n,'pressed_edge',(.011,0,-.103),(.019,.253,.010))
 for sg in (-1,1):
  m.tube(n,'chrome',(0,sg*.111,-.002),(0,sg*.131,-.002),.008,10)
  m.box(n,'rubber',(.003,sg*.112,-.058),(.009,.008,.075))
 n='civic_rain_ctrl'
 m.box(n,'interior',(0,0,0),(.096,.040,.027))
 for i in range(-4,5):m.box(n,'rubber',(i*.009,-.017,.014),(.002,.021,.005))
 n='civic_rain_guides'
 for x in (-.039,.039):
  m.tube(n,'chrome',(x,-.085,-.021),(x,.085,-.021),.003,10)
 m.box(n,'interior',(0,0,-.031),(.105,.18,.018))
 m.emit(dst);finish(dst)
CAR=[(0,.63,-1.47,0),(.8,.68,-1.38,0),(2.65,.88,-.80,0),(4.33,.99,-.22,0),(6,.99,-.13,0),(8.2,.99,-.13,0),(9.74,.94,-.02,0),(11.3,.77,.32,0),(13.75,.48,.76,0),(15.2,.42,.84,0),(17,.42,.84,0)]
ANGLE=[(0,-6),(4.23,-6),(5.15,-7),(6.1,-34),(6.68,-62),(10.4,-62),(11.88,-37),(13.4,-5),(17,-5)]
DEF=[(0,0),(4.45,0),(5.15,.10),(6.1,.60),(6.68,1),(10.4,1),(11.88,.56),(13.4,0),(17,0)]
CONTACT=[(0,0),(3.8,0),(4.95,1),(13.45,1),(14.6,0),(17,0)]
def shift(track,old,new,ids=(1,2)):
 out=[]
 for row in track:
  r=list(row);t=r[0];o=way(old,t);n=way(new,t)
  for ax,j in enumerate(ids):r[j]=round(r[j]+n[ax]-o[ax],5)
  out.append(r)
 return out
def safe_cast(row):
 for a in row['cast']:
  if a['role'] in ('denis','vera'):
   condition={'not':{'eq':['state.'+a['role'],'wounded']}}
   assert a.get('when',condition)==condition;a['when']=condition
 return row
def r2(src):
 old=src['props']['civic_wagon']['transform'];a=deepcopy(src['actors']);p=deepcopy(src['props'])
 times=sorted({i/8 for i in range(137)}|{q[0] for q in CAR+ANGLE+DEF+CONTACT})
 # Each actor is where their visibly exposed hand and steering feet are located.
 for n in ('root','feet','hands'):
  if n=='root':a['gleb'][n]=shift(a['gleb'][n],old,CAR)
  elif n=='feet':a['gleb'][n]={s:shift(rows,old,CAR) for s,rows in a['gleb'][n].items()}
  else:
   for item in a['gleb'][n].values():item['keys']=shift(item['keys'],old,CAR)
 for k in ('civic_bench_photo','civic_card','civic_card_note','civic_wet_seal'):
  v=p[k]['transform'][-1][1:];p[k]['transform']=[[0,*v],[17,*v]]
 # R2 performs only an exterior assessment, so no R1 inspection or paperwork
 # gesture occurs on either protagonist or the attendant.
 a['denis'].pop('hands',None);a['lida'].pop('hands',None)
 # Keep the woman and the passerby outside the shifted vehicle sweep, preserving
 # each outgoing ground mark; no disconnected torso/foot animation.
 from e04_balance import bake
 delta=[(0,.18),(3.7,.26),(7.7,.28),(11.7,.14),(15.7,0),(17,0)]
 for name in ('vera','timur'):
  for row in a[name]['root']:row[1]=round(row[1]+way(delta,row[0])[0]*(1 if name=='vera' else .6),5)
  for rows in a[name]['feet'].values():
   for row in rows:row[1]=round(row[1]+way(delta,row[0])[0]*(1 if name=='vera' else .6),5)
 wheelroll=0;last=way(CAR,0);hand=[];extra={};cart={}
 for t in times:
  x,y,_=way(CAR,t);ox,oy=way(old,t)[:2];wheelroll+=hypot(x-last[0],y-last[1]);last=(x,y)
  for name in ('civic_wagon','civic_mirror','civic_windows','civic_clock','civic_dash_reflect','civic_crate_a','civic_crate_b'):
   src=way(p[name]['transform'],t);cart.setdefault(name,[]).append([t,x+src[0]-ox,y+src[1]-oy,*src[2:6]])
  for name,(dx,dy,z) in WHEELS.items():cart.setdefault('civic_wheel_'+name,[]).append([t,x+dx,y+dy,z,-degrees(wheelroll/.307),0,0])
  q=way(DEF,t)[0];force=way(CONTACT,t)[0]
  ctrl=[x-.164,y+.596+.104*q,.97];aim=[ctrl[0],ctrl[1]-.014,ctrl[2]+.018]
  whe=way(a['gleb']['hands']['r']['keys'],t)[:3]
  hand.append(rn([t,*[aa+(bb-aa)*force for aa,bb in zip(whe,aim)],1]))
  for name,position in [('civic_rain_ctrl',ctrl),('civic_rain_guides',[x-.164,y+.648,.966]),('civic_rain_lip',[x+.945,y-1.621,.955,0,way(ANGLE,t)[0],0])]:extra.setdefault(name,[]).append([t,*position])
 for k,rows in {**cart,**extra}.items():p[k]=tr(*[rn(v) for v in rows])
 att(a['gleb'],'r',hand,[[0,.54],[4.95,.49],[6.68,.64],[10.4,.62],[13.45,.49],[14.6,.54],[17,.54]])
 a['gleb']['neck']=[[0,4,1,0],[2.65,7,5,-1],[4.6,10,6,0],[6.68,12,9,0],[8.2,3,-12,1],[10.4,5,-6,0],[12.25,8,7,-1],[14.6,3,-13,0],[17,2,-4,0]]
 return a,p
def primary_lens(seat,p,old):
 # Distinct primary views: working mirror and closed outer hood vs the side
 # vent itself and the second marking. No dashboard X-ray or superimposed HUD.
 d=seat=='denis';prev=old['camera'];times=sorted({i/8 for i in range(137)}|{5.,6.1,7.3,9.74,11.3,13.4,14.7,16.3,17.})
 eye=( [(0,-2.36,-1.15,1.598),(2.65,-2.09,-.58,1.56),(4.8,-1.48,-.03,1.52),(7.3,-1.44,.09,1.50),(10.4,-1.42,.09,1.51),(13.4,-1.51,.18,1.54),(17,*prev[-1][1:4])] if d else
 [(0,2.52,-2.37,1.59),(2.65,2.49,-1.72,1.55),(4.8,2.43,-1.08,1.50),(7.3,2.33,-.91,1.43),(10.4,2.34,-.53,1.49),(13.4,2.42,.62,1.56),(17,*prev[-1][1:4])] )
 out=[]
 for t in times:
  car=way(CAR,t)
  if d:aim=[car[0]+MIRROR[0],car[1]+MIRROR[1],MIRROR[2]];target=[car[0]-.35,car[1]+.64,1.22]
  else:aim=[car[0]+.952,car[1]-1.621,.927];target=[car[0]+.63,car[1]-.62,1.09]
  blend=way([(0,.64),(3.3,0),(7.3,.04),(9.74,.10),(11.3,.88),(14.7,1),(17,1)],t)[0]
  look=[x+(y-x)*blend for x,y in zip(aim,target)];q=way([(0,0),(14.7,0),(17,1)],t)[0];look=[x+(y-x)*q for x,y in zip(look,prev[-1][4:7])]
  lens=way([(0,27),(3.3,36),(5.2,41 if d else 43),(8.2,43 if d else 48),(11.3,32),(14,30),(17,prev[-1][7])],t)[0]
  out.append(rn([t,*way(eye,t),*look,lens]))
 out[-1]=prev[-1];return out
def create(root=ROOT):
 root=Path(root);reg=root/'art/units/E07.json';doc=load(reg);shots=doc['shots'];key=lambda n:f'E07.S02.P{n:02}'
 mod=V+'e07_civic_auto_r2.glb';make_dressing(root/mod)
 origin=load(root/shots[key(1)]['clip']);a,p=r2(origin)
 for wh in WHEELS:
  rows=p['civic_wheel_'+wh]['transform'];prev=origin['props']['civic_wheel_'+wh]['transform'][-1][4];dx=prev-rows[-1][4]
  for row in rows:row[4]=round(row[4]+dx,5)
 for j,s in enumerate(('denis','vera')):
  src=shots[key(j+1)];source=load(root/src['clip']);n=j+3;clip=V+f'clips/e07_reinspect_p{n:02}.json'
  write(root/clip,dict(version=1,baked=True,clock='shot',duration=17,camera=primary_lens(s,p,source),actors=a,props=p));shots[key(n)]={**deepcopy(src),'dressing':{'model':mod},'clip':clip}
 for n in range(1,9):safe_cast(shots[key(n)])
 write(reg,doc)
if __name__=='__main__':create()
