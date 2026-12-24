"""E03.S04 middle: two crews really carry two boards past each other; a wheel, box and receipt exchange hands. No new choices or timings."""
from e03_court_entry import WORLD
from e03_court_south_return import SOUTH
from pathlib import Path
from io import BytesIO
from PIL import Image,ImageDraw,ImageFont
from e03_branch_gate import geometry as gate
from e02_street_reels import ROOT,MODELS,rig,tr,hand,write
from e04_balance import bake
from e04_reels import at
from merge_unit import write as merge
V='assets/visual/'
def geo(side):
 m=gate('d'); names={'new_gate_wall','live_gate_hinge','open_green_gate','worn_ribbon','old_fitting_shadow'}
 for n in list(m.mesh):
  if n not in names:del m.mesh[n]
 for n,h in [('primer','708c81'),('clearwood','b19470'),('join','465452'),('rib','876b53'),('felt','4d6671'),('carton','a27d57'),('fold','796043'),('pencil','476055')]:m.mat(n,h,.80,0)
 for i,color in [('west_panel','primer'),('east_panel','felt')]:
  m.box(i,color,(0,0,.025),(1.17,.041,.59))
  for x in (-.48,0,.48):
   m.box(i,'clearwood',(x,.032,.02),(.040,.034,.56));
   for z in (-.18,.19):m.tube(i,'steel',(x,.049,z),(x,.052,z),.005,8)
  # Two stand-off handles on the back of each panel, with actual knuckle clearance.
  for grip in (-.49,.49):
   # Carriers have different elbow heights: each grasps its own portion of a full-length rail.
   x=-.53 if i=='west_panel' and grip<0 else grip
   for z in (-.20,.12):m.box(i,'join',(x,.103,z),(.028,.155,.029))
   m.tube(i,'rubber',(x,.171,-.20),(x,.171,.12),.020,16)
 for side0,yy in [(0,-.165),(1,.165)]:m.box('stage_cart','hub',(0,yy,.44),(.65,.023,.039))
 for xx in (-.27,.27):
  m.box('stage_cart','oak',(xx,0,.50),(.055,.38,.09));m.tube('stage_cart','hub',(xx,-.17,.255),(xx,-.17,.44),.018,10)
  m.tube('stage_cart','hub',(xx,.17,.255),(xx,.17,.44),.018,10)
 for n,xx in [('brake_wheel',-.27),('rear_wheel',.27)]:
  for yy in (-.178,.178):
   m.tube(n,'rubber',(0,yy-.013,0),(0,yy+.013,0),.245,32);m.tube(n,'steel',(0,yy-.016,0),(0,yy+.016,0),.197,28)
   m.tube(n,'hub',(0,yy-.020,0),(0,yy+.020,0),.042,12)
   for k in (-.12,.12):m.box(n,'hub',(k,yy-.017,0),(.022,.005,.14))
 n='return_box';m.box(n,'carton',(0,0,0),(.39,.28,.238));m.box(n,'fold',(0,0,.121),(.006,.278,.003));m.box(n,'tape',(0,.016,.124),(.088,.286,.002));m.box(n,'paper',(.099,-.142,.022),(.096,.002,.058));
 for j in range(6):m.box(n,'fold',(.063+.012*j,-.144,.020),(.004 if j%2 else .007,.002,.038))
 for xx in [-.48,.48]:m.box('panel_rest','clearwood',(xx,0,.35),(.08,.14,.70));m.box('panel_rest','rubber',(xx,0,.017),(.24,.34,.034));m.box('panel_rest','felt',(xx,0,.71),(.13,.16,.02))
 m.box('signed_receipt','paper',(0,0,0),(.14,.003,.094));m.box('signed_receipt','green',(-.045,-.002,.021),(.023,.002,.011));
 for j,len0 in enumerate((.066,.093,.052)):m.box('signed_receipt','graphite',(.007,-.002,.013-.014*j),(len0,.002,.0017))
 if side=='d':
  n='marina_log';m.box(n,'green',(0,.003,0),(.205,.015,.151));m.box(n,'paper',(0,-.009,0),(.196,.007,.143));im=Image.new('RGB',(800,530),(223,217,192));d=ImageDraw.Draw(im);font=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',s);d.text((36,35),'ПРОВЕРКА ГРАМОТ',font=font(46),fill=(43,64,55));d.text((38,169),'Кто заметил:',font=font(39),fill=(59,67,61));d.line((36,325,759,325),fill=(100,106,94),width=3);d.line((36,405,759,405),fill=(100,106,94),width=3);b=BytesIO();im.save(b,'JPEG',quality=84);m.maps['actual_mark_sheet']=('image/jpeg',b.getvalue());m.mat('notepaper','ffffff',.9,0,'actual_mark_sheet');m.quad(n,'notepaper',(-.094,-.013,-.064),(.094,-.013,-.064),(.094,-.013,.064),(-.094,-.013,.064),[(0,1),(1,1),(1,0),(0,0)])
  m.tube('marina_pen','pencil',(0,0,0),(.044,0,.088),.0035,9);m.tube('marina_ink','graphite',(0,0,0),(.024,0,.008),.0014,7)
 return m

def moving(side):
 # A and B have independent ground corridors, a common gate in the background, and a real trestle.
 ax=[(0,-4.56),(1.8,-4.16),(3.8,-3.37),(5.5,-2.61),(6.9,-2.17),(7.7,-2.13),(20,-2.13)];bx=[(0,.40),(2.2,-.18),(4.5,-1.18),(6.3,-1.95),(9,-3.17),(12,-4.40),(15,-5.45),(17.2,-5.91),(20,-6.05)]
 times=sorted({j/5 for j in range(101)}|{5.5,6.9,7.7,8.35,8.9,9.3,9.6,10.15,10.8,11.45,12.2,15.55,16.2,17.1,17.65,18,19.5});roots={r:[] for r in ('adulta','gleb','adultb','anton','marina','nina','denis','vera')};props={n:[] for n in ('west_panel','east_panel','return_box','signed_receipt','marina_log','marina_pen','marina_ink')};hs={}
 def add(r,s,t,xyz,v=1):hs.setdefault((r,s),[]).append([t,*xyz,v])
 G=[(0,-5.10,1.22),(6.9,-2.71,1.22),(7.7,-2.67,1.22),(8.35,-2.64,1.19),(9.3,-2.61,.97),(10.8,-2.59,.92),(12.2,-2.62,.92),(15.55,-2.90,.69),(17.65,-3.42,.45),(20,-3.61,.38)]
 D=[(0,.52,1.02,145),(2,.27,.87,134),(5,-.35,.69,113),(9,-.85,.30,106),(11,-1.16,.19,97),(14,-1.48,.13,86),(16.2,-1.79,-.025,103),(18,-1.80,-.08,101),(20,-1.98,-.46,146)];N=[(0,-1.90,2.25,145),(3,-1.83,1.77,125),(5.3,-1.51,1.60,112),(7.4,-1.13,1.44,124),(9.5,-1.07,1.03,163),(11,-1.10,.74,169),(12.7,-1.44,.55,219),(14,-2.03,.55,166),(16.2,-2.09,.24,175),(18,-2.13,.14,146),(20,-2.33,.16,115)];VV=[(0,-1.56,2.09,143),(3,-1.17,1.15,163),(5,-.87,.67,147),(8,-.98,.12,170),(12,-1.00,-.58,130),(15,-1.69,-.90,100),(17.65,-2.16,-1.08,111),(20,-2.66,-1.29,127)];M=[(0,-3.08,.04,-51),(5.5,-3.08,.04,-52),(8.9,-3.08,.04,-55),(10.8,-2.99,.062,-58),(13,-2.89,.058,-81),(16.2,-2.88,.059,-74),(20,-2.86,.059,-82)]
 for t in times:
  x=at(ax,t)[0];y=.97;z=at([(0,.99),(3.7,1.03),(6.9,1.02),(7.35,.994),(7.7,.972),(8.35,.990),(20,.990)],t)[0];x2=at(bx,t)[0];y2=-.38;z2=at([(0,1.07),(3.3,1.11),(6.8,1.06),(10.6,1.10),(15.5,1.07),(20,1.05)],t)[0];props['west_panel'].append([t,x,y,z]);props['east_panel'].append([t,x2,y2,z2]);gg=at(G,t);gm=(x-.54,1.22) if t<7.7 else gg;carry_weight=at([(0,1),(8.35,1),(9.60,0),(20,0)],t)[0];leave_left=at([(0,0),(7.7,0),(8.4,.22),(8.9,.44),(11.4,.39),(13.2,.37),(15.55,0),(20,0)],t)[0];roots['gleb'].append([t,gm[0]-leave_left,gm[1]+.17*carry_weight,at([(0,75),(7.7,75),(9.6,150),(12.2,157),(20,-117)],t)[0]]);roots['adulta'].append([t,x+.56+at([(0,0),(7.7,0),(8.9,.22),(9.5,.34),(11.3,.42),(20,.42)],t)[0],y+.21+.17*carry_weight,88]);roots['adultb'].append([t,x2+.53,y2+.43,-83]);roots['anton'].append([t,x2-.56,y2+.43,-84]);
  for r,track in [('denis',D),('vera',VV),('nina',N),('marina',M)]:roots[r].append([t,*at(track,t)])
  add('adulta','r',t,[x+.49,y+.148,z-.20],at([(0,1),(8.35,1),(9.3,0),(20,0)],t)[0]);add('gleb','l',t,[x-.49,y+.148,z-.20],at([(0,1),(8.35,1),(9.3,0),(20,0)],t)[0]);add('anton','l',t,[x2-.49,y2+.148,z2-.20]);add('adultb','r',t,[x2+.49,y2+.148,z2-.20]);
  # The box is supported by cart first; Marina releases its wheel BEFORE Gleb lifts it.
  v=at([(0,-2.81,.50,.664),(9.60,-2.81,.50,.664),(10.15,-2.80,.53,.689),(10.8,-2.73,.63,.903),(12.2,-2.69,.67,1.005)],min(t,12.2));v=[gg[0]-.07,gg[1]-.25,1.005] if t>12.2 else v;props['return_box'].append([t,*v]);add('gleb','r',t,[v[0]+.183,v[1]+.045,v[2]-.083],at([(0,0),(8.35,0),(9.3,.50),(9.6,1),(20,1)],t)[0]);
  ml=at(M,t);log=[ml[0]+.143,ml[1]-.197,at([(0,.78),(8.35,.78),(10.8,.92),(12.2,1.10),(20,1.10)],t)[0]];props['marina_log'].append([t,*log]);progress=max(0,min(1,(t-12.65)/1.20));px=log[0]-.044+.024*progress;py=log[1]-.015;pz=log[2]-.018+.008*progress;props['marina_ink'].append([t,log[0]-.044,log[1]-.015,log[2]-.018,0,0,0,max(.005,progress)]);props['marina_pen'].append([t,px,py,pz]);
  if t<=8.9:pal=[-3.08,.301,.474]
  elif t<12.2:pal=at([(8.9,-3.08,.301,.474),(10.15,-3.01,.18,.59),(11,-2.89,-.04,.81),(12.2,px+.025,py,pz+.051)],t)
  else:pal=[px+.025,py,pz+.051]
  add('marina','r',t,pal,1);add('marina','l',t,[log[0]-.092,log[1]+.009,log[2]-.046],1)
  nx,ny,_=at(N,t);dx,dy,_=at(D,t);f=at([(0,0),(15.55,0),(16.2,.36),(17.10,.72),(17.65,1),(20,1)],t)[0];p=[(nx+.12)*(1-f)+(dx-.16)*f,(ny-.19)*(1-f)+(dy+.12)*f,at([(0,1.01),(15.55,1.01),(16.2,1.10),(17.10,1.17),(17.65,1.13),(18,1.08),(20,1.02)],t)[0]];props['signed_receipt'].append([t,*p]);add('nina','r',t,[p[0]-.065,p[1]+.005,p[2]-.014],at([(0,1),(17.1,1),(17.65,0),(20,0)],t)[0]);add('denis','l',t,[p[0]+.065,p[1]+.007,p[2]-.014],at([(0,0),(15.55,0),(16.2,.22),(17.10,1),(20,1)],t)[0]);
 a={r:rig(track,[(0,4,(i%3-1)*9,0),(3.4,11,-5+i,1),(6.2,9,13-i,0),(8.4,19,-7+i,-1),(10.2,19,4-i,0),(12.3,16,-14+i,-1),(14.6,10,6-i,0),(17.2,17,-6+i,1),(20,6,9-i,0)]) for i,(r,track) in enumerate(roots.items())};a['marina']['drop']=[[0,-.46],[8.9,-.46],[10.15,-.31],[11.3,-.08],[12.2,0],[20,0]];a['gleb']['drop']=[[0,0],[8.35,0],[9.6,-.21],[10.8,-.11],[12.2,0],[20,0]]
 for (r,s),k in hs.items():hand(a[r],s,k,[[q[0],.64*q[4]] for q in k]);
 for v in a.values():bake(v,20)
 p={n:tr(*v) for n,v in props.items() if not n.startswith('marina_') or side=='d'}
 if side=='d':p['marina_ink']={'transform':props['marina_ink'],'visible':[[0,0],[12.649,0],[12.65,1],[20,1]]}
 for n,xyz in {'court_bundle':(-2.16,1.41,.57),'court_deck':(-3.15,2.77,.061),'court_register':(-1.04,1.72,.51,-86),'open_green_gate':(-2.59,2.65,.018,0,0,-58),'worn_ribbon':(-2.12,1.89,1.60,5,0,2),'stage_cart':(-2.81,.50,0),'brake_wheel':(-3.08,.50,.245),'rear_wheel':(-2.54,.50,.245),'panel_rest':(-2.13,.97,0)}.items():p[n]=tr((0,*xyz),(20,*xyz))
 return a,p

def vera_handoff_camera(old):
 # Follow the carton on the outside of its carrier, then follow the handover.
 # The earlier panel crossing and both players' item/actor histories stay intact.
 key=[
  [11.80,-2.36,1.08,1.90,-2.70,.69,1.10,37],
  [12.42,-2.13,.37,2.14,-2.78,.65,1.18,33],
  [12.95,-2.13,-.30,1.99,-2.79,.60,1.24,32],
  [13.35,-2.30,-.65,1.79,-2.82,.59,1.24,32],
  [14.08,-2.30,-.68,1.79,-2.85,.56,1.25,32],
  [14.95,-2.30,-.66,1.77,-2.91,.51,1.25,32],
  [15.55,-2.30,-.65,1.75,-2.78,.45,1.22,32],
  [16.2,-2.36,-.77,1.85,-2.38,.26,1.24,34],
  [17.12,-2.64,-.83,1.90,-2.03,.095,1.25,34],
  [17.65,-3.02,-.76,1.99,-2.04,.10,1.25,34],
  [18.02,-3.65,-.42,2.08,-2.28,.17,1.31,33],
  [18.40,-3.93,.35,1.94,-2.49,.12,1.30,35],
 ]
 return [k for k in old if k[0]<=11.3]+key+[[18.75,*at(old,18.75)],old[-1]]

def create(root=ROOT):
 root=Path(root);gr={};cams={'d':[[0,-.73,-2.37,1.57,-1.87,.63,1.09,40],[4.4,-1.00,-2.04,1.50,-1.75,.65,1.05,40],[7.8,-1.91,-1.41,1.44,-2.80,.39,.90,39],[10.8,-2.11,-.94,1.39,-2.81,.01,.95,43],[12.3,-2.50,-.74,1.23,-2.74,-.12,1.075,43],[14.5,-2.52,-.72,1.24,-2.74,-.12,1.073,44],[16,-2.78,-.91,1.40,-1.99,.10,1.13,38],[17.75,-2.88,-1.05,1.37,-1.97,.05,1.10,40],[20,-3.12,-1.48,1.48,-2.19,-.49,1.18,39]],'v':[[0,-4.51,2.16,1.56,-3.38,.67,1.07,42],[3.3,-3.84,2.14,1.53,-3.18,.77,1.07,42],[6.0,-3.34,2.08,1.49,-2.64,.86,1.01,40],[8.3,-3.36,1.93,1.41,-2.70,.96,.96,40],[9.8,-3.36,1.56,1.34,-2.70,.60,.83,41],[11.3,-3.32,1.56,1.42,-2.72,.64,.98,41],[13.2,-3.38,1.47,1.47,-2.79,.61,1.14,40],[16,-3.82,1.41,1.48,-3.10,.40,1.22,38],[20,-3.74,.90,1.55,-2.70,-.31,1.27,40]]}
 # Keep both carrying crews readable during the crossing, then ease into the original inserts.
 for seat,depth,up in [('d',-1.10,.38),('v',0,.30)]:
  for k in cams[seat]:
   weight=at([(0,.5),(3,1),(6.5,1),(9,.35),(9.8,0),(20,0)],k[0])[0] if seat=='d' else at([(0,0),(3.3,0),(6,1),(8.3,1),(9.8,0),(11.3,0),(13.2,0),(20,0)],k[0])[0]
   k[2]+=depth*weight;k[3]+=up*weight;k[6]+=.14*weight;k[7]+=5*weight
   if seat=='v':
    lift=at([(0,0),(7.5,0),(9.8,1),(11.3,1),(13.2,0),(20,0)],k[0])[0]
    k[1]+=.83*lift;k[2]-=.15*lift;k[3]+=.27*lift+.65*weight
 cams['v']=vera_handoff_camera(cams['v'])
 for s,n in [('d',5),('v',6)]:
  a,p=moving(s);dress=V+f'e03_crews_{s}.glb';clip=V+f'clips/ce03s04p0{n}.json';geo(s).emit(root/dress);write(root/clip,dict(version=1,clock='shot',baked=True,duration=20,camera=cams[s],actors=a,props=p));gr[f'E03.S04.P0{n}']=dict(set='courtyard',setup='measured',model=SOUTH if n==6 else WORLD,dressing={'model':dress},cast=[dict(role=r,model=V+MODELS[r]+'.glb') for r in a],clip=clip)
 merge(root,'E03',dict(schema=1,shots=gr),gr,replace=True)
if __name__=='__main__':create()
