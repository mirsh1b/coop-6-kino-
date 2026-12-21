"""Existing E07.S05 H1/H2 only: ward follow-up, real case carry and branch-specific
clothing. No new beats, sounds, role/world transitions, or change to H3/airliner."""
from pathlib import Path
from math import sin,cos,pi,radians
from copy import deepcopy
from e07_open_corridor import annex
from e02_street_reels import load,write,tr,rig,hand,MODELS
from e04_balance import bake
from e04_reels import at
from e06_relief_walk import bounded_linear
from merge_unit import write as merge
ROOT=Path(__file__).resolve().parents[2];V='assets/visual/';D=14
WARD='ward_followup_table';BOX='ward_camera_case'
def model(branch):
 m=annex()
 # H3's hand-off does not take place in either follow-up. Don't load those
 # objects at origin or duplicate the original trolley, camera and case.
 for name in list(m.mesh):
  if name.startswith('ward_wheel_') or name in ('freed_ward_camera','ward_cart'):del m.mesh[name]
 mats=[('linen','71857a',.91,.02),('vinyl','4c5755',.66,.08),('ribs','777963',.71,.12),('thread','a99a85',.91,0),('stitch','d2c2a8',.94,0),('web','4c5653',.96,0),('press','999f91',.94,0),('clasp','aaa591',.41,.63),('seal','b8955b',.67,.04)]
 for n,c,r,k in mats:m.mat(n,c,r,k)
 # A mobile laminate bench with returned camera case: feet clear the wheels.
 m.box(WARD,'steel',(.18,-7.12,.876),(.93,.615,.058));m.box(WARD,'linen',(.18,-7.12,.908),(.94,.62,.010))
 for x in (-.20,.56):
  for y in (-7.36,-6.88):
   m.tube(WARD,'rail',(x,y,.11),(x,y,.856),.018,14)
   m.tube(WARD,'rubber',(x-.028,y,.066),(x+.028,y,.066),.064,18)
 # Case origin on underside, no baked fake hands. Stitched raised side loops
 # leave finger clearance between shell and webbing.
 n=BOX;m.box(n,'vinyl',(0,0,.098),(.308,.211,.192));m.box(n,'web',(0,0,.189),(.313,.218,.019))
 for sy in (-1,1):
  yy=sy*.109
  for x in (-.14,0,.14):m.box(n,'ribs',(x,yy,.092),(.012,.009,.151))
  for x in (-.099,.098):m.box(n,'clasp',(x,yy,.157),(.025,.007,.034))
 for sx in (-1,1):
  for y in [-.050,.050]:m.tube(n,'web',(sx*.148,y,.105),(sx*.195,y,.128),.009,10)
  m.tube(n,'web',(sx*.195,-.051,.128),(sx*.195,.051,.128),.012,16)
  for y in (-.040,-.017,.006,.029):m.tube(n,'thread',(sx*.195,y,.128),(sx*.195,y+.003,.128),.0125,12)
 m.box(n,'ribs',(.027,.012,.203),(.112,.063,.010));m.box(n,'seal',(.027,.012,.210),(.086,.042,.006))
 # Each case contains only the branch's worn geometry. Cross-route marks
 # cannot be requested even by inspecting the applicable dressing file.
 n='ward_repaired_cuff' if branch=='H1' else 'ward_released_webbing'
 def ring(radius,yy,th):return (radius[0]*cos(th),-radius[1]*sin(th),yy+.0007*cos(2*th))
 # local Y of the joint = glTF Y = authored Blender Z. Flared cloth ring,
 # open ends with actual garment layers, both edges follow the joint frame.
 widths=(.054,.046) if branch=='H1' else (.086,.079)
 zhalf=.022 if branch=='H1' else .031
 for j in range(52):
  a=j*2*pi/52;b=(j+1)*2*pi/52
  a0=ring(widths,-zhalf,a);b0=ring(widths,-zhalf,b)
  a1=ring(widths,zhalf,a);b1=ring(widths,zhalf,b)
  m.quad(n,'press' if branch=='H1' else 'web',a0,a1,b1,b0)
  rr=tuple(z+.0008 for z in widths)
  if j%2==0:
   for z in (-zhalf*.70,zhalf*.70):m.tube(n,'stitch',ring(rr,z,a),ring(rr,z,b),.0008,6)
 if branch=='H1':
  for j in range(7):
   z=-.019+j*.006;m.tube(n,'thread',(widths[0]+.001,-.012,z),(widths[0]+.001,.005,z+.0015),.0014,7)
 else:
  # Used buckle three millimetres off the fabric with an empty earlier hole.
  x=widths[0]+.002
  for z in (-.018,.017):m.tube(n,'clasp',(x,-.018,z),(x,.023,z),.003,10)
  for y in (-.018,.023):m.tube(n,'clasp',(x,y,-.018),(x,y,.017),.003,10)
  m.box(n,'ribs',(x+.003,.003,0),(.004,.033,.008))
 return m

# Patient and courier shoot in the same physically established corridor.
def build(branch,last):
 h1=branch=='H1';pat='denis' if h1 else 'vera';cour='vera' if h1 else 'denis';hside='r' if h1 else 'l'
 # Courier faces forward over a case while walking across the near side,
 # then either lowers it onto or lifts it off the laminate.
 bench=(.18,-7.055,.914);carry=(.18,-7.055,1.116)
 cr=( [(0,2.50,-6.70,0),(1.22,2.34,-6.70,0),(3.8,1.23,-6.70,0),(5.16,.19,-6.70,0),(6.9,.18,-6.68,0),(8.2,.25,-6.61,0),(10,.62,-6.42,161),(11.3,.74,-5.75,171),(14,1.08,-4.76,171)] if h1 else
 [(0,.18,-6.66,0),(2,.18,-6.66,0),(3.5,.18,-6.68,0),(5.15,.18,-6.70,0),(6.75,.45,-6.70,0),(8.9,1.30,-6.68,0),(10.05,1.72,-6.66,0),(11.45,2.13,-6.57,0),(12.47,2.48,-6.31,0),(14,2.82,-5.80,0)] )
 pr=[(0,-.96,-7.39,98),(2.2,-.92,-7.37,101),(4.1,-.91,-7.37,97),(6.7,-.90,-7.37,100),(9.3,-.88,-7.37,97),(10.4,-.92,-7.22,151),(11.6,-1.06,-6.43,175),(12.7,-1.12,-5.80,174),(14,-1.12,-4.96,175)]
 ap=[(0,-.68,-8.22,177),(2.4,-.61,-8.18,169),(4.7,-.60,-8.17,160),(6.8,-.64,-8.17,159),(9.3,-.61,-8.15,152),(11.3,-.96,-7.94,-112),(14,-2.16,-7.85,-91)]
 times=sorted({i/8 for i in range(113)}|{q[0] for q in cr+pr+ap}|{1.6,2.7,3.8,4.6,5.25,5.8,6.1,6.9,7.3,8.35,9.3,10.4,11.3,12.7})
 neck=lambda v:[[0,9,3*v,0],[1.6,12,8*v,0],[3.8,15,-9*v,1],[5.8,11,-4*v,0],[7.3,13,7*v,-1],[9.3,4,9*v,0],[11.3,1,-7*v,0],[14,2,0,0]]
 def body(route,sign,drop):
  a=rig(route,neck(sign),[[0,2,0,0],[3,4,2*sign,0],[6.1,8,2*sign,0],[8.35,3,sign,0],[10.4,1,-sign,0],[14,2,0,0]],drop)
  bake(a,14)
  for s,rows in a['feet'].items():a['feet'][s]=bounded_linear(rows)
  return a
 carrier=body(cr,-1,[[0,-.064],[2,-.068],[3.8,-.095 if not h1 else -.063],[5.25,-.107],[6.9,-.122 if h1 else -.061],[8.35,-.061],[10.4,-.045],[14,-.045]])
 patient=body(pr,1,[[0,-.018],[2.7,-.035],[6.1,-.029],[8.35,-.025],[11.3,-.02],[14,-.018]])
 a={pat:patient,cour:carrier,'asya':body(ap,1,[[0,0],[4,-.022],[8.35,-.014],[14,0]]),'adulta':deepcopy(last['actors']['adulta'])}
 def retained(obj):
  if isinstance(obj,dict):return {k:retained(v) for k,v in obj.items()}
  if isinstance(obj,list) and obj and isinstance(obj[0],list):return [[0,*obj[0][1:]],[14,*obj[0][1:]]]
  return obj
 a['adulta']=retained(a['adulta'])
 box=[];hs={'r':[],'l':[]};patkeys=[];patangle=[];qview=[]
 # Courier grips both recessed side loops, not the lid or the shell.
 phase= ([(0,1),(5.25,1),(6.9,0),(14,0)] if h1 else [(0,0),(3.8,0),(5.25,1),(14,1)])
 force= ([(0,1),(6.9,1),(7.3,.94),(8.35,0),(14,0)] if h1 else [(0,0),(1.6,0),(2.7,.45),(3.8,1),(14,1)])
 for t in times:
  px,py,angle=at(pr,t);cx,cy,_=at(cr,t);up=at(phase,t)[0];g=at(force,t)[0]
  bx=cx if (h1 and t<5.25) or (not h1 and t>=5.25) else bench[0]
  by=cy-.355 if (h1 and t<5.25) or (not h1 and t>=5.25) else bench[1]
  bob=.008*sin(t*4.4)*up if (h1 and t<5.25) or (not h1 and t>5.25) else 0
  bz=bench[2]+(carry[2]-bench[2])*up+bob;box.append([t,bx,by,bz])
  for side,sgn in [('l',1),('r',-1)]:hs[side].append([t,bx+sgn*.195,by,bz+.133,g])
  # Range-of-motion beat, without medical/treatment directions. Patient's
  # right isolated wrist/front cuff or left upper arm follows the real posed rig.
  phase2=[(0,.29,-.19,1.00),(1.6,.33,-.18,1.09),(3.8,.31,-.23,1.19),(5.25,.25,-.22,1.28),(6.9,.32,-.17,1.165),(8.35,.27,-.23,1.20),(9.3,.28,-.20,1.10),(10.4,.22,-.16,1.00),(14,.22,-.16,1.00)] if h1 else [(0,.21,.18,1.0),(1.6,.29,.26,1.07),(3.8,.24,.41,1.25),(5.25,.10,.46,1.40),(6.9,.11,.44,1.52),(8.35,.18,.39,1.42),(9.3,.23,.27,1.22),(10.4,.18,.17,1.04),(14,.18,.17,1.0)]
  u,v,z=at(phase2,t);f=at([(0,.89),(1.6,1),(9.3,1),(10.4,.43),(11.3,0),(14,0)],t)[0]
  xx=px+u*sin(radians(angle))+v*cos(radians(angle));yy=py-u*cos(radians(angle))+v*sin(radians(angle));patkeys.append([t,xx,yy,z,f])
  qview.append([t,xx,yy,z])
 for s,rows in hs.items():
  hand(carrier,s,rows,[[r[0],r[4]*.60] for r in rows]);carrier['hands'][s]['pad']='palm_locked'
 hand(patient,hside,patkeys,[[0,.20],[1.6,.25],[4.6,.48],[6.9,.14],[9.3,.38],[11.3,.05],[14,.05]]);patient['hands'][hside]['pad']='palm_locked'
 p=retained(last['props']);p[BOX]=tr(*box)
 if h1:p['ward_repaired_cuff']={'worn':{'actor':pat,'bone':'lowerarm_r','offset':[0,.18,0]}}
 else:p['ward_released_webbing']={'worn':{'actor':pat,'bone':'upperarm_l','offset':[0,.10,0]}}
 return a,p,qview

def lens(seat,branch,a,p,qview,exit):
 # Authored optical positions are inside the ward, in front of the wearer,
 # not attached to the patient or dragging through their arm.
 h1=branch=='H1';patient='denis' if h1 else 'vera';own=seat==patient
 eye1=(
 [(0,-.80,-6.53,1.53),(2.3,-.72,-6.48,1.50),(4.58,-.61,-6.48,1.50),(6.9,-.57,-6.50,1.49),(8.35,-.59,-6.50,1.52),(10,-.65,-6.34,1.54),(11.45,-.86,-6.12,1.54),(12.7,-1.02,-5.10,1.49)] if own else
 [(0,1.52,-6.60,1.58),(2.3,1.42,-6.49,1.57),(4.58,1.08,-6.44,1.56),(6.9,.80,-6.45,1.54),(8.35,.84,-6.44,1.56),(10,.95,-6.37,1.56),(11.45,.94,-5.84,1.52),(12.7,.92,-5.10,1.46)])
 eye=eye1+[(14,*exit[1:4])]
 endaim=[(10.4,-.74,-7.12,1.40),(11.45,-.62,-6.82,1.38),(12.15,-.52,-1.55,1.54),(13.1,-.16,2.42,1.76),(14,*exit[4:7])]
 phase=[(0,.10 if own else 1),(2.3,.10 if own else .80),(3.8,0 if own else 1),(5.15,.88 if own else 1),(6.1,1),(6.9,.90 if own else .92),(8.35,.04 if own else .05),(9.3,.06 if own else .10),(10.4,.10)]
 L=[(0,30 if own else 28),(2.3,32),(4.6,37 if own else 31),(6.9,36 if own else 32),(8.35,32),(10.4,29),(11.45,24),(12.7,26),(14,exit[7])]
 out=[]
 for t in sorted({i/8 for i in range(113)}|{q[0] for q in eye+phase+endaim+L}):
  if t==14:out.append([t,*exit[1:]]);continue
  if t<10.4:
   bx,by,bz=at(p[BOX]['transform'],t)[:3];card=[bx,by,bz+.14];x,y,z=at(qview,t);px,py,_=at(a[patient]['root'],t)
   if not h1:x,y,z=(.38*x+.62*(px+.04),.38*y+.62*(py+.19),1.37+.24*(z-1.10))
   q=at(phase,t)[0];look=[v+(g-v)*q for v,g in zip((x,y,z),card)]
  else:look=at(endaim,t)
  out.append([round(v,5) for v in [t,*at(eye,t),*look,at(L,t)[0]]])
 return out
def create(root=ROOT):
 root=Path(root);gr={};old=load(root/'art/units/E07.json')['shots'];key=lambda n:f'E07.S05.P{n:02}'
 for branch,start in [('H1',3),('H2',5)]:
  mod=V+'e07_followup_'+branch.lower()+'.glb';model(branch).emit(root/mod)
  for i,seat in enumerate(('denis','vera')):
   n=start+i;last=load(root/old[key(9+i)]['clip']);a,p,qt=build(branch,last);clip=V+f'clips/e07_followup_p{n:02}.json'
   write(root/clip,dict(version=1,clock='shot',baked=True,duration=D,camera=lens(seat,branch,a,p,qt,last['camera'][0]),actors=a,props=p));gr[key(n)]={**old[key(7+i)],'clip':clip,'dressing':{'model':mod},'cast':[{'role':q,'model':V+MODELS[q]+'.glb'} for q in a]}
 merge(root,'E07',{'schema':1,'shots':gr},gr)
if __name__=='__main__':create()
