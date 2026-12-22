"""A 34s continuous second unit for E03.S03 (21–39s, 39–55s).
Private written material is physically absent in the other grant. The public
cart, volunteer, sun-bleached old fixing, real green hinge, and ribbon share one clock.
"""
from e03_court_entry import WORLD
from pathlib import Path
from math import sin,cos,pi,hypot,radians,degrees
from io import BytesIO
from PIL import Image,ImageDraw,ImageFont
from e03_court_model import Model
from e02_street_reels import ROOT,MODELS,rig,rows,tr,hand,write
from e04_balance import bake
from e04_reels import at,window
from merge_unit import write as merge
V='assets/visual/'

def geometry(side):
 m=Model()
 for n,h,r,k in [('stucco','c9b99c',.94,0),('edge','968d79',.88,0),('green','3c7465',.53,.39),('green_edge','799f85',.47,.40),('steel','99a5a1',.44,.68),('hub','505e5c',.50,.42),('rubber','3f4140',.92,0),('oak','b09370',.84,0),('redpaint','a55444',.65,0),('dry','bd8b6a',.91,0),('paper','d4c6a9',.91,0),('graphite','535d57',.8,.12),('tape','e0b56d',.87,0),('seal','90836b',.84,0)]:m.mat(n,h,r,k)
 n='new_gate_wall'
 # Rebuilt masonry is shorter than its predecessor, with a working open gap.
 for xa,xb in [(-4.52,-2.62),(-1.28,-.48)]:
  m.box(n,'stucco',((xa+xb)/2,2.77,.91),(xb-xa,.23,1.82));m.box(n,'edge',((xa+xb)/2,2.77,1.85),(xb-xa+.04,.29,.075))
  for i in range(5):
   z=.15+.32*i;m.box(n,'edge',((xa+xb)/2,2.65,z),(xb-xa-.03,.01,.004))
 for x in (-2.60,-1.30):m.box(n,'green',(x,2.66,.91),(.080,.105,1.82));m.box(n,'green_edge',(x,2.66,1.84),(.096,.12,.038))
 # A recessed, pale rectangular imprint under the old mounting. It has no hinge pin.
 m.box('old_fitting_shadow','dry',(-1.05,2.646,.97),(.154,.010,.292));
 for dx in (-.049,.048):
  for dz in (-.099,.095):m.tube('old_fitting_shadow','hub',(-1.05+dx,2.637,.97+dz),(-1.05+dx,2.632,.97+dz),.006,9)
 for h in (.56,1.22):
  o='live_gate_hinge';m.box(o,'green_edge',(-2.575,2.596,h),(.166,.029,.088));m.tube(o,'steel',(-2.53,2.564,h-.065),(-2.53,2.564,h+.065),.016,12)
  for x in (-2.620,-2.58):m.tube(o,'steel',(x,2.575,h),(x,2.571,h),.006,9)
 # Gate stands open: it has its own frame, mesh bars, latch and a small sun-worn ribbon.
 n='open_green_gate'
 for x in (.035,1.15):m.box(n,'green',(x,0,.81),(.047,.06,1.62))
 for z in (.055,.82,1.59):m.box(n,'green_edge',(.59,0,z),(1.15,.049,.043))
 for i in range(9):m.tube(n,'green',(.105+i*.121,0,.06),(.105+i*.121,0,1.57),.009,8)
 m.box(n,'steel',(1.13,-.049,.91),(.098,.047,.044));m.box('worn_ribbon','tape',(0,0,-.077),(.035,.006,.155));m.box('worn_ribbon','dry',(0,.0034,-.127),(.026,.002,.023))
 # Solid-frame cart and rotate-able independent wheels: this is a civic utility dolly.
 n='supply_cart';m.box(n,'oak',(0,0,.24),(.48,.62,.050));
 for x in (-.21,.21):m.tube(n,'hub',(x,-.27,.24),(x,-.40,.89),.016,10);m.box(n,'green',(x,0,.28),(.030,.55,.043))
 m.tube(n,'rubber',(-.22,-.40,.89),(.22,-.40,.89),.022,12)
 m.box(n,'paper',(0,.067,.40),(.35,.34,.25));m.box(n,'tape',(0,.067,.53),(.049,.34,.008))
 for ax in ('front','rear'):
  n='cart_axle_'+ax;m.tube(n,'steel',(-.25,0,0),(.25,0,0),.012,10)
  for x in (-.24,.24):
   m.tube(n,'rubber',(x-.026,0,0),(x+.026,0,0),.083,20);m.tube(n,'green_edge',(x-.029,0,0),(x+.029,0,0),.044,15);m.box(n,'tape',(x+.031,.021,.027),(.003,.018,.008))
 # Red paint spills are thin irregular polygons fixed to the floor, no injury implied.
 for n,px,py,rx,ry in [('paint_drop',-3.57,.79,.291,.143),('paint_drip',-3.29,.89,.032,.018),('paint_spot',-3.72,.60,.041,.016)]:
  for i in range(19):
   a,b=i*2*pi/19,(i+1)*2*pi/19;f=lambda t:1+.16*sin(3*t)+.06*cos(5*t);m.mesh[n]['redpaint'].face([(px,py,.008),(px+rx*cos(a)*f(a),py+ry*sin(a)*f(a),.008),(px+rx*cos(b)*f(b),py+ry*sin(b)*f(b),.008)])
 # A neutral bulletin board creates a believable private standing position for the officer.
 o='office_screen';m.box(o,'edge',(.84,.80,1.20),(.85,.055,1.22));m.box(o,'stucco',(.84,.761,1.20),(.786,.016,1.147));
 for x in (.49,1.19):m.box(o,'hub',(x,.80,.62),(.042,.05,1.24));m.box(o,'rubber',(x,.80,.015),(.105,.31,.03))
 def document(who):
  im=Image.new('RGB',(800,600),(223,217,193));d=ImageDraw.Draw(im);f='/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf';font=lambda s:ImageFont.truetype(f,s)
  if who=='d':
   d.rectangle((29,28,769,568),outline=(93,99,81),width=4);d.text((400,110),'СЛУЖЕБНАЯ СВЕРКА',font=font(51),fill=(59,67,61),anchor='mm');d.text((400,230),'ЧЬИ СЛОВА',font=font(65),fill=(53,67,67),anchor='mm');d.text((400,330),'В КАРТОЧКЕ?',font=font(65),fill=(53,67,67),anchor='mm');d.line((100,450,700,450),fill=(124,128,112),width=3)
  else:
   for xx in range(30,790,38):d.line((xx,25,xx,575),fill=(201,199,177),width=1)
   for yy in range(35,580,38):d.line((25,yy,775,yy),fill=(201,199,177),width=1)
   for rect in [(75,165,221,320),(270,205,396,406),(481,143,663,309)]:d.rectangle(rect,fill=(178,177,157),outline=(108,117,105),width=4)
   d.text((63,50),'СХЕМА ДВОРА',font=font(48),fill=(60,78,67));d.line((105,470,280,470,435,340,435,169),fill=(71,113,88),width=8);d.line((423,181,435,164,447,181),fill=(71,113,88),width=8)
  b=BytesIO();im.save(b,'JPEG',quality=90);m.maps['own_document']=('image/jpeg',b.getvalue());m.mat('print','ffffff',.87,0,'own_document')
 if side=='d':
  n='duty_folder';m.box(n,'graphite',(0,0,0),(.239,.033,.302));m.box(n,'paper',(0,-.021,.067),(.182,.011,.141));m.box(n,'edge',(0,-.030,-.050),(.237,.012,.178));document('d')
  m.quad(n,'print',(-.085,-.028,.00),(.085,-.028,.00),(.085,-.028,.133),(-.085,-.028,.133),[(0,1),(1,1),(1,0),(0,0)])
  n='sealed_envelope';m.box(n,'paper',(0,0,0),(.166,.007,.084));m.tube(n,'seal',(-.080,-.005,.037),(0,-.005,-.014),.0014,6);m.tube(n,'seal',(0,-.005,-.014),(.079,-.005,.037),.0014,6)
 else:
  n='nina_map';m.box(n,'edge',(0,0,0),(.272,.034,.209));document('v');m.quad(n,'print',(-.130,-.02,-.096),(.130,-.02,-.096),(.130,-.02,.096),(-.130,-.02,.096),[(0,1),(1,1),(1,0),(0,0)])
  m.tube('nina_pencil','oak',(0,0,-.082),(0,0,.065),.004,8);m.tube('nina_pencil','graphite',(0,0,-.091),(0,0,-.082),.0008,6,.004)
 return m

def moving():
 route=rows((0,-3.84,-.51,0),(2,-3.84,-.28,7),(4.1,-3.95,.11,22),(6.3,-4.14,.55,13),(8.2,-4.16,.93,-7),(10.7,-4.04,1.34,-15),(12.2,-3.99,1.49,-15),(13.1,-3.99,1.49,-15),(14.6,-4.05,1.48,57),(16.1,-4.26,1.38,118),(17.6,-4.55,1.23,134),(19.6,-4.94,.97,127),(22,-5.27,.69,126),(24,-5.49,.50,126),(34,-5.49,.50,126))
 ts=sorted({i/4 for i in range(137)}|{p[0] for p in route}|{18});cart=[];wheel={k:[] for k in ('front','rear')};driver=[];hands={'l':[],'r':[]};total=0;last=None
 for t in ts:
  x,y,yaw=at(route,t);ang=radians(yaw);C=cos(ang);S=sin(ang);to=lambda xx,yy:(x+xx*C-yy*S,y+xx*S+yy*C)
  if last:total+=hypot(x-last[0],y-last[1]);last=(x,y)
  else:last=(x,y)
  cart.append([t,x,y,0,0,0,yaw]);xx,yy=to(0,-.72);driver.append([t,xx,yy,yaw]);
  for k,o in [('front',.205),('rear',-.205)]:xx,yy=to(0,o);wheel[k].append([t,xx,yy,.084,-degrees(total/.083),0,yaw]);
  for k,off in [('l',.159),('r',-.159)]:xx,yy=to(off,-.40);hands[k].append([t,xx,yy,.89,1]);
 # Distant hard cover/people never move out of the court after a seek: every dynamic prop gets a full transform.
 props={'court_bundle':tr((0,-2.16,1.41,.57),(34,-2.16,1.41,.57)),'court_deck':tr((0,-3.15,2.77,.061),(34,-3.15,2.77,.061)),'court_register':tr((0,-1.04,1.72,.51,-86),(34,-1.04,1.72,.51,-86)),'open_green_gate':tr((0,-2.59,2.65,.018,0,0,-58),(34,-2.59,2.65,.018,0,0,-58)), 'worn_ribbon':tr((0,-2.12,1.89,1.60,6,0,-13),(4,-2.12,1.89,1.60,-3,3,7),(7,-2.12,1.89,1.60,5,-4,-9),(13,-2.12,1.89,1.60,1,3,2),(18,-2.12,1.89,1.60,-4,2,6),(21,-2.12,1.89,1.60,9,-3,-9),(24,-2.12,1.89,1.60,-7,4,12),(27,-2.12,1.89,1.60,4,1,-7),(31,-2.12,1.89,1.60,-8,2,8),(34,-2.12,1.89,1.60,4,0,-3)),'supply_cart':tr(*cart),'cart_axle_front':tr(*wheel['front']),'cart_axle_rear':tr(*wheel['rear'])}
 acts={'worker':rig(driver,[(0,6,-3,0),(4,9,7,0),(7,13,-8,1),(10.8,16,10,0),(13,2,-16,1),(16,7,14,0),(20,9,6,0),(24,6,0,0),(34,6,1,0)]),'denis':rig([(0,.71,1.99,163),(2.8,.75,1.91,157),(5.4,.74,1.69,162),(8,.68,1.45,179),(11,.60,1.24,176),(13.5,.57,1.13,171),(17,.56,1.12,158),(18,.56,1.12,158),(21,.56,1.12,164),(24.5,.55,1.11,169),(30,.55,1.11,165),(34,.55,1.11,166)],[(0,2,5,0),(5,9,-8,0),(10.7,21,-4,0),(15,15,12,0),(18,20,-7,0),(23,5,-13,0),(27,20,7,0),(34,7,2,0)]),'nina':rig([(0,-.48,1.15,-100),(3.1,-.77,1.20,-89),(5.5,-1.11,1.27,-76),(8.4,-1.54,1.40,-76),(11.3,-1.89,1.52,-63),(14,-2.08,1.64,-44),(16.8,-2.15,1.78,-32),(18,-2.15,1.78,-32),(22,-2.16,1.80,-35),(25,-2.16,1.80,-26),(29,-2.16,1.81,-29),(34,-2.16,1.81,-31)],[(0,17,-4,0),(3.5,26,8,1),(8,5,-13,0),(11,19,5,0),(14,7,-18,0),(18,4,9,0),(23,23,-4,0),(27,10,14,1),(31,20,0,0),(34,8,-9,0)]),'vera':rig([(0,.09,1.01,-88),(3.5,-.17,1.01,-83),(7.7,-.81,1.12,-80),(11.4,-1.31,1.20,-73),(15.5,-1.78,1.28,-63),(18,-1.83,1.33,-53),(25,-1.84,1.33,-46),(34,-1.84,1.33,-53)],[(0,7,3,0),(4,7,-12,1),(8,20,6,0),(13,4,11,-1),(18,6,-8,0),(23,2,12,0),(28,10,-10,0),(34,2,9,0)])}
 for side,key in [('l','l'),('r','r')]:hand(acts['worker'],side,hands[key],[[0,.70],[34,.70]])
 for a in acts.values():bake(a,34)
 return acts,props

def private(side,acts,props):
 # Rig-specific pocket and map pivots are in camera-facing world coordinates.
 times=sorted({i/5 for i in range(171)}|{18,3.8,13.4,16.3,25.9,27.1,29.3});h1=[];h2=[];a=[];b=[]
 for t in times:
  if side=='d':
   x,y,_=at(acts['denis']['root'],t);px,py=x-.215,y-.19;z=at([(0,.97),(7,.99),(10.4,1.13),(14,1.15),(18,1.11),(22,1.07),(26,1.11),(30,1.09),(34,1.08)],t)[0]
   a.append([t,px,py,z]);ext=at([(0,0),(12,0),(15,.028),(18,.038),(23,.065),(26,.065),(30,.045),(34,.039)],t)[0];b.append([t,px+.016,py-.031,z-.055+ext,14*ext/.065,0,0]);h1.append([t,px-.102,py+.001,z-.058,1]);h2.append([t,px+.073,py-.040,z+.025+ext,at([(0,0),(7,0),(10,.62),(15,.84),(18,.28),(22,1),(26,1),(30,.48),(34,.12)],t)[0]])
  else:
   x,y,_=at(acts['nina']['root'],t);px,py=x-.132,y-.262;z=at([(0,1.07),(5,1.08),(11,1.15),(15,1.08),(18,1.10),(22,1.13),(26,1.15),(30,1.08),(34,1.07)],t)[0]
   a.append([t,px,py,z]);ox,oz=at([(0,.063,.029),(4,.025,.019),(8.2,.015,.006),(12,-.008,.012),(16,.018,.010),(18,.029,.008),(23,.012,-.008),(26,.046,.026),(30,.079,.031),(34,.036,.012)],t);b.append([t,px+ox,py-.039,z+oz+.091]);h1.append([t,px-.115,py+.001,z-.059,1]);h2.append([t,px+ox+.014,py-.041,z+oz+.114,1])
 if side=='d':
  props['duty_folder']=tr(*a);props['sealed_envelope']=tr(*b);props['sealed_envelope']['visible']=[[0,0],[13.398,0],[13.4,1],[34,1]]
  hand(acts['denis'],'l',h1,[[0,.64],[18,.7],[34,.65]]);hand(acts['denis'],'r',h2,[[0,.09],[11,.53],[15,.7],[18,.28],[23,.65],[30,.32],[34,.10]])
 else:
  props['nina_map']=tr(*a);props['nina_pencil']=tr(*b);hand(acts['nina'],'l',h1,[[0,.65],[18,.64],[34,.67]]);hand(acts['nina'],'r',h2,[[0,.50],[17,.65],[28,.54],[34,.51]])

def create(root=ROOT,section='both'):
 root=Path(root);gr={};part={'mid':[0],'end':[1],'both':[0,1]}[section]
 cameras={('d',0):[[0,-.82,-.79,1.61,.14,1.71,1.18,38],[3.6,-.65,-.45,1.58,.24,1.55,1.15,38],[6.7,-.53,.03,1.52,.40,1.45,1.13,38],[9.1,-.38,.34,1.44,.43,1.10,1.12,40],[12,-.23,.58,1.37,.37,.99,1.18,44],[14.5,-.17,.54,1.34,.34,.92,1.16,46],[18,-.34,.42,1.42,.39,.99,1.21,40]],
 ('d',1):[[0,-.45,.48,1.46,.43,1.03,1.22,40],[3.2,-.33,.53,1.39,.38,.95,1.19,42],[6.1,-.20,.57,1.31,.33,.92,1.12,46],[8.6,-.15,.58,1.31,.34,.92,1.11,47],[10.5,-.19,.55,1.34,.37,.96,1.19,43],[13,-.31,.44,1.43,.44,1.03,1.25,40],[16,-.49,.33,1.47,.45,1.03,1.24,39]],
 ('v',0):[[0,-2.14,-1.03,1.52,-.65,1.30,1.15,38],[2.6,-2.61,-.94,1.53,-2.59,.66,1.03,37],[5.3,-2.76,-.88,1.50,-3.56,.74,.85,37],[8.0,-2.67,-.56,1.48,-2.81,1.10,.99,40],[10.4,-2.52,-.16,1.47,-1.93,1.35,1.16,39],[13.3,-2.85,.54,1.41,-2.24,1.35,1.14,41],[15.4,-2.79,1.02,1.41,-2.46,2.52,1.22,40],[18,-2.86,1.25,1.40,-2.56,2.56,1.22,44]],
 ('v',1):[[0,-2.91,1.23,1.37,-2.52,2.53,1.16,43],[3.2,-2.74,1.05,1.39,-2.38,1.57,1.16,40],[5.2,-2.75,.95,1.33,-2.28,1.53,1.14,43],[7.8,-2.75,.92,1.37,-2.28,1.53,1.15,44],[10.6,-2.77,.86,1.42,-2.18,1.61,1.23,39],[13.2,-2.54,.65,1.48,-1.60,2.52,1.06,36],[16,-2.41,.63,1.48,-1.32,2.61,1.00,39]]}
 for side in 'dv':
  acts,props=moving();private(side,acts,props);dress=V+f'e03_s03_gate_{side}.glb';geometry(side).emit(root/dress)
  for i0 in part:
   start,end=((0,18),(18,34))[i0];num=(3 if side=='d' else 4)+i0*2;key=f'E03.S03.P{num:02}';clip=V+f'clips/ce03s03p{num:02}.json'
   write(root/clip,dict(version=1,clock='shot',baked=True,duration=end-start,camera=cameras[side,i0],actors=window(acts,start,end),props=window(props,start,end)))
   gr[key]=dict(set='courtyard',setup='measured',model=WORLD,dressing={'model':dress},cast=[dict(role=r,model=V+MODELS[r]+'.glb') for r in acts],clip=clip)
 merge(root,'E03',dict(schema=1,shots=gr),gr,replace=True)
if __name__=='__main__':
 import argparse
 q=argparse.ArgumentParser();q.add_argument('--section',choices=['mid','end','both'],default='both');args=q.parse_args();create(section=args.section)
