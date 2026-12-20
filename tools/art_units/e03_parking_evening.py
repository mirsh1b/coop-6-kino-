"""14s two-role parking-yard scene, independently directed for both existing
outcomes. New physical contacts are in scene time 19.200 and 22.400s."""
from pathlib import Path
from math import sin,cos,pi
from e03_court_model import Model,ROOT
from e03_parking_opening import X,Y,V
from e02_street_reels import tr,rows,rig,hand,MODELS,write
from e04_balance import bake
from e04_reels import at
from merge_unit import write as merge
def make_layer(seat,together):
 w=Model()
 for k,h,rough,metal in [('paper','e6dcbf',.94,0),('edge','f2eddb',.86,0),('tea','714423',.22,.05),('band','4b7069',.85,0),('ink','797063',.9,0),('case','526361',.6,.35),('black','232b28',.85,0),('lit','d8bf80',.31,.1),('wood','ad926e',.86,0),('metal','697873',.48,.5),('blanket','747b67',.95,0),('binding','b5ae88',.94,0),('bag','53594c',.97,0)]:w.mat(k,h,rough,metal)
 if together:
  for k in ('left','right'):
   n='park_cup_'+k;N=30
   def p(r,z,i):return r*cos(2*pi*i/N),r*sin(2*pi*i/N),z
   for i in range(N):
    for a,b,lo,hi,mat in [(.031,.035,0,.043,'paper'),(.035,.036,.043,.053,'band'),(.036,.042,.053,.105,'paper'),(.042,.044,.105,.109,'edge'),(.044,.040,.109,.111,'edge'),(.040,.038,.111,.094,'paper')]:
     w.quad(n,mat,p(a,lo,i),p(a,lo,i+1),p(b,hi,i+1),p(b,hi,i))
   w.mesh[n]['tea'].face([p(.038,.094,i) for i in range(N)])
   w.mesh[n]['paper'].face([p(.031,0,i) for i in range(N-1,-1,-1)])
 else:
  n='parking_seat';w.box(n,'wood',(0,0,.46),(1.24,.39,.066))
  for x in (-.48,.48):
   for y in (-.125,.125):w.tube(n,'metal',(x,y,.018),(x,y,.442),.024)
  # Double-weave folds have real relief and retain a narrow selvedge on both sides.
  n='lost_blanket'
  for i in range(24):
   for j in range(15):
    def p(i,j):return (i-12)*.024,(j-7.5)*.021,.025+.016*sin(i*.88+j*.10)+.012*cos(i*.39-j*.52)
    w.quad(n,'binding' if j in (0,1,13,14) else 'blanket',p(i,j),p(i+1,j),p(i+1,j+1),p(i,j+1))
  n='car_lamp_check';w.box(n,'case',(0,0,0),(.127,.055,.04));w.box(n,'lit',(0,-.029,.001),(.114,.004,.029))
 if seat=='d':
  n='parking_terminal';w.box(n,'case',(0,0,.73),(.088,.09,1.45));w.box(n,'case',(0,0,1.50),(.35,.15,.25));w.box(n,'black',(0,-.079,1.50),(.278,.009,.175))
  n='terminal_illuminated';w.box(n,'lit',(0,-.086,1.51),(.218,.006,.009));w.box(n,'lit',(-.014,-.086,1.48),(.188,.006,.007))
  n='private_inspection_tag';w.box(n,'paper',(0,0,0),(.097,.006,.06));w.tube(n,'ink',(-.03,-.004,0),(-.012,-.004,-.011),.0025,6);w.tube(n,'ink',(-.012,-.004,-.011),(.018,-.004,.016),.0025,6)
 else:
  n='evening_bag';w.box(n,'bag',(0,0,.15),(.28,.155,.29));w.box(n,'black',(0,0,.301),(.245,.119,.012));w.tube(n,'binding',(-.115,.063,.20),(-.08,.12,.32),.012);w.tube(n,'binding',(-.08,.12,.32),(.11,.073,.22),.012)
  n='evening_book';w.box(n,'wood',(0,0,0),(.18,.022,.23));w.box(n,'paper',(0,-.004,0),(.174,.022,.220))
 return w
def pose(track,neck=None):
 a=rig(track,neck or [(0,2,1,0),(4,-4,-9,0),(8,7,9,0),(14,0,1,0)],[(0,1,0,0),(3.1,4,0,0),(6,2,3,0),(9,2,1,0),(14,0,0,0)])
 return a
def stage(seat,bond):
 a={};p={}
 if bond:
  for role,s in [('denis',-1),('vera',1)]:
   t0=4.2 if s<0 else 7.4;x=X+s*1.03;y=Y+.15*s
   a[role]=pose([(0,x+s*.16,y+.14,86*s),(1.35,x+s*.11,y+.08,82*s),(t0-.7,x,y,83*s),(t0+.56,x,y,83*s),(t0+2.7,x+s*.08,y+.085,88*s),(14,x+s*.11,y+.14,76*s)])
   xx=-3.60 if s<0 else -2.80;yy=-1.60 if s<0 else -1.76
   # Contact surfaces come from downward triangle intersections on the native roof.
   zz=1.516343 if s<0 else 1.50404
   cup=rows((0,x-s*.18,y-.18,1.035),(t0-2.65,x-s*.19,y-.20,1.096),(t0-1.10,xx+s*.18,yy,1.575),(t0-.31,xx+s*.027,yy+.005,zz+.036),(t0,xx,yy,zz),(14,xx,yy,zz))
   n='park_cup_'+('left' if s<0 else 'right');p[n]=tr(*cup)
   side='r' if s<0 else 'l';a0=[(0,1),(t0,1),(t0+.24,.94),(t0+1.06,0),(14,0)]
   ts=sorted({r[0] for r in cup+a0}|{t0+.6})
   hand(a[role],side,[[t,at(cup,t)[0]+s*(.050 if t<=t0+.24 else .07),at(cup,t)[1]-.016,at(cup,t)[2]+.057,at(a0,t)[0]] for t in ts],[[0,.61],[t0,.64],[t0+.13,.53],[t0+.52,.16],[14,.13]])
 else:
  x,y=X-1.70,Y+.40; a['denis']=pose([(0,X-1.09,Y-.14,-82),(1.4,X-1.36,Y+.03,-92),(3.3,x,y-.35,160),(5.4,x,y-.34,173),(7,x,y-.35,168),(10,x+.03,y-.47,123),(14,x+.32,y-.71,92)],[(0,0,-13,0),(2.8,12,8,2),(4.5,26,4,0),(6,17,0,1),(8.2,3,-4,0),(14,2,-9,0)])
  a['denis']['spine']=[[0,1,0,0],[3.1,12,-2,0],[4.4,28,2,0],[6.1,23,1,0],[8.1,3,0,0],[14,2,0,0]]
  p['parking_seat']=tr((0,x,y+.10,0),(14,x,y+.10,0));bl=rows((0,x,y+.06,.50),(4.38,x,y+.06,.50),(5.24,x+.02,y+.035,.54),(7.16,x+.03,y-.12,.90),(9,x+.02,y-.235,.94),(12,x+.16,y-.45,.90),(14,x+.48,y-.72,.926))
  p['lost_blanket']=tr(*bl);hand(a['denis'],'r',[[t,xx+.088,yy-.082,zz+.01,at([(0,0),(3,.13),(4.38,1),(14,1)],t)[0]] for t,xx,yy,zz in bl],[[0,.1],[4.38,.67],[14,.65]])
  x,y=X+.68,Y-1.60
  a['vera']=pose([(0,X+.99,Y-.52,126),(2.5,X+1.02,Y-1.18,135),(4.1,x+.32,y-.50,-146),(7.6,x+.22,y-.52,-153),(10.2,x+.23,y-.50,-148),(14,x+.51,y-.34,-124)],[(0,2,-11,0),(3.5,12,4,0),(5,23,0,0),(8,18,-6,0),(11,3,12,0),(14,0,7,0)])
  p['car_lamp_check']={**tr((0,x,y-.321,.603),(14,x,y-.321,.603)),'visible':[[0,0],[4.28,0],[4.30,1],[9.36,1],[9.38,0],[14,0]]}
 if seat=='d':
  x,y=X-1.59,Y+.67;p['parking_terminal']=tr((0,x,y,0),(14,x,y,0));p['terminal_illuminated']={**tr((0,x,y,0),(14,x,y,0)),'visible':[[0,1],[11.3,1],[11.38,0],[14,0]]}
  p['private_inspection_tag']=tr((0,x-.063,y-.095,1.43),(14,x-.063,y-.095,1.43))
 else:
  x,y=X+1.72,Y+1.18;a['nina']=pose([(0,x,y,162),(5.3,x,y,166),(8,x-.02,y+.10,123),(10.4,x+.02,y+.22,83),(14,x+.29,y+.56,47)])
  book=rows((0,x+.11,y-.20,1.20),(5.4,x+.10,y-.19,1.20),(7.9,x+.06,y-.05,1.26),(9.5,x-.10,y-.01,1.13),(10.2,x-.14,y+.002,.99),(14,x+.18,y+.46,.985));p['evening_book']={**tr(*book),'visible':[[0,1],[10.45,1],[10.46,0],[14,0]]}
  p['evening_bag']=tr((0,x-.16,y-.045,.80),(5.3,x-.16,y-.045,.80),(9.6,x-.14,y+.05,.81),(10.5,x-.12,y+.08,.83),(14,x+.17,y+.51,.83))
  hand(a['nina'],'r',[[t,xx+.040,yy-.011,zz+.018,at([(0,1),(10.2,1),(10.5,.20),(14,0)],t)[0]] for t,xx,yy,zz in book],[[0,.48],[10.2,.51],[10.7,.10],[14,.08]])
 for obj in a.values():bake(obj,14)
 return a,p
def camera(s,bond):
 if bond:
  # Elevated three-quarter lenses see over the nearer parked door and keep the
  # hand descending onto the roof in frame from the independent working side.
  if s=='d':return [[0,-6.12,-4.18,2.14,-3.69,-1.65,1.30,38],[2,-5.66,-3.58,2.00,-3.67,-1.61,1.38,40],[4.2,-4.97,-3.06,2.15,-3.57,-1.60,1.49,49],[6.10,-4.98,-3.05,2.17,-3.47,-1.59,1.50,48],[9.1,-5.04,-3.40,2.18,-3.28,-1.60,1.49,43],[11.3,-5.66,-3.12,2.06,-4.20,-1.35,1.41,40],[14,-5.89,-3.17,2.02,-4.40,-1.25,1.43,41]]
  return [[0,-.55,-4.25,2.04,-2.61,-1.65,1.34,39],[3.1,-.77,-3.82,2.13,-2.87,-1.68,1.40,40],[5.3,-1.30,-3.21,2.18,-2.80,-1.74,1.47,44],[7.4,-1.42,-3.08,2.18,-2.80,-1.76,1.49,50],[8.6,-1.39,-3.11,2.17,-2.81,-1.72,1.49,49],[11,-.76,-3.20,2.03,-1.32,-.61,1.20,40],[14,-.46,-2.95,1.96,-1.23,-.52,1.23,39]]
 if s=='d':
  return [[0,-6.48,-4.45,1.97,-4.28,-1.68,1.20,40],[2.5,-6.12,-3.51,1.62,-4.76,-1.57,.82,40],[4.9,-6.04,-2.61,1.74,-4.85,-1.37,.60,46],[7.4,-6.13,-2.85,1.64,-4.83,-1.51,.94,43],[10.5,-6.17,-3.45,1.86,-4.80,-1.45,1.29,40],[14,-5.98,-3.26,1.97,-4.76,-1.13,1.45,45]]
 return [[0,-.64,-5.15,1.62,-2.38,-2.55,1.20,41],[3,-.93,-5.16,1.23,-2.29,-3.43,.88,40],[5.9,-1.27,-4.93,1.09,-2.46,-3.64,.65,45],[8.1,-1.15,-4.87,1.13,-2.46,-3.59,.66,44],[10.0,-.73,-3.9,1.76,-1.54,-1.41,1.09,39],[12,-.36,-2.98,1.84,-1.30,-.45,1.22,40],[14,-.18,-2.60,1.82,-1.23,-.40,1.24,39]]
def create(root=ROOT,which='all'):
 root=Path(root);gr={}
 for i,(bond,s) in enumerate([(True,'d'),(True,'v'),(False,'d'),(False,'v')],3):
  key='r1' if bond else 'r2'
  if which not in ('all',key):continue
  a,p=stage(s,bond);d=V+f'e03_evening_{key}_{s}.glb';make_layer(s,bond).emit(root/d);fp=V+f'clips/ce03s05p{i:02}.json'
  cam=camera(s,bond)
  if bond and s=='d':
   for q in cam:q[3]+=.5
  if not bond and s=='d':
   for q in cam:q[1]-=.55;q[2]+=1
  if not bond and s=='v':
   for q in cam:
    if q[0]<=8.1:q[1]-=.9;q[2]-=.7
  write(root/fp,dict(version=1,clock='shot',baked=True,duration=14,camera=cam,actors=a,props=p));gr[f'E03.S05.P{i:02}']=dict(set='courtyard',setup='measured',model=V+'e03_park_car.glb',dressing=dict(model=d),cast=[dict(role=r,model=V+MODELS[r]+'.glb') for r in a],clip=fp)
 merge(root,'E03',dict(schema=1,shots=gr),gr,replace=True)
if __name__=='__main__':
 import sys
 create(which=sys.argv[1] if len(sys.argv)>1 else 'all')
