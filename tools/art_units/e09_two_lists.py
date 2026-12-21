"""E09.S03 ordinary ID; original machinery annex and two separately issued lists.
No imported image, portrait or recognizable substitute actor. Original voice/catalog untouched.
"""
from pathlib import Path
from math import sin,cos,pi,hypot,radians
from e02_street_reels import MODELS,rig,tr,write as dump,load
from e04_balance import bake
from e04_reels import at,window
from e09_print_set import ROOT,V,top,painted
from merge_unit import write as merge
from e09_separate_accounts import station,glassfile
D=50
SPLITS={'d':('01','05','09'),'v':('02','06','10')}
ROLES={'d':'denis','v':'vera'}
T=sorted({i/3 for i in range(151)}|{.3,1.05,4.90,7,9.24,10.6,14.2,17.90,18,18.60,20.45,25.9,29.3,31,34.8,37.9,38,41.5,47.7})
def fr(values):
 if isinstance(values,dict):return {k:fr(v) for k,v in values.items()}
 if isinstance(values,list) and values and isinstance(values[0],list):return [[0,*values[-1][1:]]]
 return values
def roundrows(rows):return [[round(x,6) for x in k] for k in rows]
def spin(x,y,yaw,dx,dy):
 q=radians(yaw);return (x+dx*cos(q)-dy*sin(q),y+dx*sin(q)+dy*cos(q))
def contacts(a,side,h,g):
 a.setdefault('hands',{})[side]=dict(space='world',pad='palm_locked',keys=roundrows(h),grip=g)
def at1(track,t):return at(track,t)[0]
def local(r,t,u,v,z):
 x,y,a=at(r['root'],t);px,py=spin(x,y,a,u,v);return [px,py,z]
def hardware(tag):
 m=station(tag)
 for n,h,r,k in [('linen','394b50',.92,0),('wet_zinc','52808c',.19,.32),('fogged','677d81',.43,.20),('silverlite','a3b4ba',.28,.39),('pencil','796659',.90,0),('damp_paper','a99c77',.78,0)]:m.mat(n,h,r,k)
 B=m.box;Q=m.quad;T=m.tube
 # Preserve the physical listening-room base, adding only Pavel's lower stool.
 n='p09_settle_stool';B(n,'oak',(3.83,-2.30,.397),(.351,.160,.048))
 for x in (3.68,3.98):
  for y in (-2.356,-2.245):T(n,'darkmetal',(x,y,.02),(x,y,.373),.024,14)
 T(n,'steel',(3.68,-2.30,.19),(3.98,-2.30,.19),.016,12)
 # Public folded leaves are blank sheets, not readable values from another post.
 for k,color in [('p09_witness_a','damp_paper'),('p09_witness_b','paper')]:
  B(k,'ink',(0,0,-.013),(.239,.171,.010));B(k,color,(0,0,0),(.228,.164,.010))
  for j in range(6):
   y=-.067+j*.025
   Q(k,'linen',(-.085,y,.0056),(.075,y-.001,.0056),(.075,y+.0005,.0056),(-.084,y+.002,.0056))
 # Two actual evidence objects exist in two differently ticketed assets.
 # No names, transcript, alternate outcomes, count of people or reverse-side content.
 if tag=='d':
  n='p09_inner_device';B(n,'rubber',(0,0,0),(.201,.145,.013));B(n,'window',(0,0,.009),(.185,.124,.006))
  painted(m,'inner_ack',[('ПРОВЕРЕНО',40),('отметка приёма',23)]);top(m,'p09_inner_ack','inner_ack',0,0,.0122,.176,.107)
  n='p09_inside_book';B(n,'linen',(0,0,-.015),(.236,.187,.014));B(n,'paper',(0,0,0),(.22,.174,.017))
  painted(m,'inside_book_face',[('РАБОЧИЙ ЛИСТ',38),('внутренняя площадка',22)]);top(m,n,'inside_book_face',0,0,.009,.219,.174)
 else:
  n='p09_outside_sheet';B(n,'ink',(0,0,-.010),(.246,.176,.014));B(n,'paper',(0,0,0),(.233,.161,.010))
  painted(m,'outside_sheet_face',[('ВТОРАЯ СТОПКА',37),('наружная площадка',22)]);top(m,n,'outside_sheet_face',0,0,.0055,.232,.157)
  # Two stacks on the same real M1 tabletop, not on a duplicated floor.
  n='p09_outside_stacks'
  for i in range(6):B(n,'paper',(4.37+(i%2)*.28,-.335,.950+i*.003),(.235,.160,.0036))
  # A separate wet surface. The original shared facade remains resident, but only
  # this exterior camera has the loose vinyl mark and visible changing waterline.
  n='p09_low_water';B(n,'wet_zinc',(4.68,-1.167,0),(1.90,.021,.120))
  n='p09_mark_wall';B(n,'silverlite',(4.49,-1.160,.927),(1.72,.025,.025))
  B(n,'porcelain',(4.20,-1.149,.965),(.033,.015,.461))
  for i in range(4):B(n,'ink',(4.24,-1.140,.822+.069*i),(.038,.013,.008))
  n='p09_loose_mark'
  T(n,'porcelain',(-.036,0,-.031),(-.018,0,.036),.0075,10);T(n,'porcelain',(-.018,0,.036),(.012,0,.036),.0075,10);T(n,'porcelain',(.012,0,.036),(.0095,0,-.030),.0075,10)
  # This static card represents sending time, not an animated likeness, dialogue, or quote.
  n='p09_timestamp_card';B(n,'linen',(0,0,-.015),(.33,.209,.013));B(n,'paper',(0,0,-.006),(.317,.197,.008))
  painted(m,'outside_static_time',[('СНИМОК',40),('время отправки',24)]);top(m,n,'outside_static_time',0,0,0,.316,.196)
 return m

DEFAULT={'denis':(-3.80,1.47,101),'vera':(4.84,1.52,-61),'older':(-3.04,2.53,3),'asya':(3.50,1.01,29),'adulta':(3.00,1.90,147),'adultb':(-3.74,2.41,86),'marina':(4.81,2.24,-82),'gleb':(5.36,2.24,-83)}
# New marks are civil waiting/recording positions, not routes to confront or intercept anyone.
DEST={
 'denis':[(3.6,-3.85,1.45,96),(7,-3.85,1.53,106),(12.3,-3.80,1.53,122),(16.3,-3.83,1.63,110),(21.2,-3.82,1.59,112),(26.2,-3.80,1.56,116),(32.4,-3.76,1.63,103),(37.9,-3.70,1.65,103),(41.5,-3.69,1.59,109),(47.7,-3.57,1.50,107),(D,-3.57,1.50,106)],
 'vera':[(3.6,4.88,1.54,-59),(7,4.79,1.60,-75),(12.3,4.64,1.59,-69),(16.3,4.60,1.65,-58),(21.2,4.61,1.53,-52),(26.2,4.55,1.42,-56),(32.4,4.71,1.36,-63),(37.9,4.71,1.27,-61),(41.5,4.69,1.28,-56),(47.7,4.65,1.30,-54),(D,4.64,1.31,-55)],
 'older':[(2.8,-3.08,2.53,4),(7,-3.02,2.51,7),(9.24,-3.01,2.50,3),(10.6,-3.01,2.50,1),(14.2,-3.01,2.50,2),(18.6,-3.01,2.50,-5),(24,-3.01,2.50,14),(31,-3.01,2.50,13),(37.9,-3.01,2.50,4),(41.5,-3.01,2.50,5),(D,-3.01,2.50,4)],
 'asya':[(3.75,3.54,.99,143),(7,3.65,1.00,155),(10.6,3.71,1.11,160),(14.2,3.73,1.14,146),(18.6,3.77,1.16,151),(23,3.89,1.08,170),(27.5,3.92,1.11,160),(31,3.89,1.12,166),(35.4,3.92,1.08,164),(38,3.75,1.14,165),(43.3,3.71,1.22,149),(47.7,3.68,1.31,134),(D,3.67,1.31,139)],
 'adulta':[(4,3.05,1.77,134),(9.24,3.20,1.74,153),(14.2,3.31,1.65,134),(19.2,3.38,1.59,138),(25.9,3.45,1.60,132),(31,3.45,1.58,137),(37.9,3.46,1.53,137),(42.5,3.42,1.53,112),(D,3.41,1.54,107)],
 'adultb':[(4,-3.74,2.42,101),(13.2,-3.71,2.38,94),(18.6,-3.72,2.38,87),(26.2,-3.70,2.32,88),(32.4,-3.68,2.30,103),(37.9,-3.67,2.25,92),(43.3,-3.70,2.22,99),(D,-3.72,2.21,97)],
 'marina':[(13.5,4.85,2.24,-86),(18.6,4.57,2.15,-93),(24.8,4.27,2.12,-106),(31,4.15,2.08,-115),(37.9,4.10,2.02,-105),(D,4.10,2.02,-102)],
 'gleb':[(12.6,5.30,2.24,-86),(18.6,5.16,2.28,-85),(24.8,4.95,2.32,-111),(31,4.83,2.28,-106),(37.9,4.85,2.25,-99),(D,4.85,2.25,-105)]}
# Track editorial staging in the same room as the M1 source, not a second printworks.
def tuned(role,x,y,yaw,t):
 if role=='denis':
  q=[[0,3.49,-3.01,69],[3.6,3.51,-3.05,87],[7,3.55,-3.01,104],[12.3,3.54,-2.99,104],[16.3,3.56,-3.00,108],[21.2,3.51,-3.06,102],[26.2,3.54,-2.99,105],[32.4,3.56,-2.98,105],[38,3.60,-3.01,100],[41.5,3.63,-3.01,101],[D,3.61,-2.98,105]]
  return at(q,t)
 if role=='vera':
  q=[[0,4.04,.22,-7],[3.6,4.08,.24,-11],[7,4.06,.23,-8],[12.3,4.09,.22,-9],[16.3,4.14,.42,-27],[21.2,4.21,.56,-33],[26.2,4.22,.44,-26],[32.4,4.13,.37,-14],[38,4.09,.29,-8],[41.5,4.13,.29,-8],[D,4.11,.36,-8]]
  return at(q,t)
 if role=='older':return (x+6.84,y-4.93,yaw)
 if role=='asya':
  q=[[0,3.75,1.08,43],[1.5,4.40,.30,12],[2.65,4.56,.20,-4],[3.4,4.66,.22,6],[4.3,4.78,.23,5],[5.16,4.80,.24,7],[7,4.32,.56,4],[10.6,4.08,.69,51],[14.2,4.05,.82,96],[21,4.11,.93,126],[25,4.06,.88,131],[30,4.02,.93,131],[38,4.011,.86,130],[D,4.03,.86,130]]
  return at(q,t)
 if role=='adulta':return (x+.12,y-.50,yaw)
 if role=='marina':return (x+.30,y-.70,yaw)
 if role=='gleb':return (x-.17,y-.52,yaw)
 return (x,y,yaw)
def lines(old):
 a={}
 roles={r:v for r,v in old.items() if r in MODELS}|{r:None for r in DEFAULT if r not in old}
 for i,(r,o) in enumerate(roles.items()):
  if o and (r not in DEST or r=='adultb'):a[r]=fr(o);continue
  start=o['root'][-1][1:] if o else tuned(r,*DEFAULT[r],0);keys=[(t,*tuned(r,x,y,yaw,t)) for t,x,y,yaw in DEST[r]]
  if r=='asya':keys=sorted({*keys,*[(t,*tuned(r,0,0,0,t)) for t in (1.5,2.65,3.4,4.3,5.16,7)]})
  shift=hypot(start[0]-keys[0][1],start[1]-keys[0][2]);lead=max(0,shift-1.6)*1.31
  motion=[[0,*start],[.30,*start],*[[min(49.90,q[0]+lead*(1-q[0]/D)),*q[1:]] for q in keys if q[0]<D],list(keys[-1])]
  n=o.get('neck',[[0,0,0,0]])[-1][1:] if o else [0,-5,0];sp=o.get('spine',[[0,0,0,0]])[-1][1:] if o else [0,0,0]
  aa=rig(motion,[[0,*n],[2.5+i%4*.22,7,8-i%8,1],[7.2+i%4*.19,12,-9+i%13,-1],[11.3+i%3*.28,4,-3+i%7,0],[17.9+.22*(i%3),2,8-(i%10),1],[20.7+.3*(i%4),6,-7+i%9,0],[24+i%3*.27,-1,8-i%12,0],[30.9,4,-7+i%11,-1],[38,16,5-i%8,1],[43,8,7-i%8,0],[D,3,0,0]],[[0,*sp],[3.3,4,0,0],[7,10,-3,1],[12.3,15,2,2],[18,5,0,0],[27,8,-2,1],[34.8,11,0,0],[43,6,1,1],[D,4,0,0]])
  if r in ('adulta','adultb','older'):aa['costume']='everyday'
  if r=='older':
   dz=o.get('drop',[[0,0]])[-1][1] if o else 0
   aa['drop']=[[0,dz],[6.3,dz],[7.5,-.102],[8.65,-.231],[9.24,-.337],[10.6,-.382],[14.2,-.380],[25,-.384],[41.5,-.385],[D,-.377]]
  elif r=='asya':
   aa['drop']=[[0,0],[1.5,-.05],[2.65,-.109],[3.5,-.103],[4.9,-.127],[6.3,-.033],[D,0]]
   aa['spine']=[[0,*sp],[1.5,8,2,1],[2.65,19,1,1],[3.5,18,0,0],[4.9,22,-1,1],[7,7,0,1],[14.2,5,0,0],[38,6,1,1],[D,3,0,0]]
  elif r=='vera':
   aa['drop']=[[0,o.get('drop',[[0,0]])[-1][1] if o else 0],[1.3,-.05],[D,-.05]]
  elif r=='adulta':
   aa['drop']=[[0,0],[3.6,-.075],[6.9,-.058],[11.3,-.068],[16.4,-.062],[27,-.054],[38,-.050],[D,-.051]]
  feet={k:tuple(v[-1][1:]) for k,v in (o or {}).get('feet',{}).items()};bake(aa,D,feet or None)
  a[r]=aa
 return a

def action(a,p,tag):
 for k in ('p09_headset','p09_plan','p09_rain','p09_ripple'):
  if k not in p:p[k]={'visible':[[0,0],[D,0]]}
 if tag=='d':
  dev=[];grp=[];bk=[];pal=[]
  for t in T:
   x,y,yaw=at(a['denis']['root'],t);z=at1([[0,1.10],[1.05,1.207],[4.9,1.19],[6.15,1.10],[15,1.03],[20,.966],[31,.955],[39.8,.963],[D,1.025]],t)
   l=at1([[0,.12],[6.5,.12],[14,-.095],[20,-.192],[37.9,-.185],[D,-.105]],t);xx,yy=spin(x,y,yaw,l,-.296);az=yaw-17;dev.append([t,xx,yy,z,-28,0,az]);gx,gy=spin(xx,yy,az,-.051,.024);grp.append([t,gx,gy,z-.014,1])
   b=at1([[0,0],[7.5,0],[9.24,1],[13.2,1],[14.2,.72],[18,.40],[23,.52],[29.3,1],[34.8,1],[38,.56],[41.5,1],[47.7,.39],[D,.33]],t);rx,ry,r=at(a['older']['root'],t);px,py=spin(rx,ry,r,-.044,-.338);h=.943+.121*b
   bk.append([t,px,py,h,-7+10*b,0,r]);qx,qy=spin(px,py,r,.069,.018);pal.append([t,qx,qy,h-.011,1])
  p['p09_inner_device']=tr(*roundrows(dev));p['p09_inner_ack']=tr(*roundrows(dev));p['p09_inner_ack']['visible']=[[0,0],[1.05,0],[1.20,1],[5,1],[5.25,0],[D,0]]
  p['p09_inside_book']=tr(*roundrows(bk))
  contacts(a['denis'],'r',grp,[[0,.44],[1.05,.51],[6.23,.43],[D,.40]])
  contacts(a['older'],'l',pal,[[0,.38],[7.5,.36],[9.24,.48],[31,.42],[D,.44]])
 else:
  mov=[];hnd=[];seq=[(0,4.32,-.235,.977),(1.05,4.32,-.235,.977),(2.6,4.32,-.235,1.027),(3.29,4.42,-.238,1.129),(4.20,4.55,-.24,1.096),(4.9,4.62,-.235,.980),(5.16,4.62,-.235,.977),(D,4.62,-.235,.977)]
  for t in T:
   x,y,z=at(seq,t);mov.append([t,x,y,z,-9*sin(pi*min(1,max(0,(t-1.05)/4.11))),0,-1])
   w=at1([(0,0),(1.4,0),(2.6,1),(4.90,1),(5.16,.94),(5.60,0),(D,0)],t);hnd.append([t,x+.058,y-.015,z-.007,w])
  p['p09_outside_sheet']=tr(*roundrows(mov));contacts(a['asya'],'r',hnd,[[0,.09],[2.6,.41],[4.9,.37],[5.6,.08],[D,.08]])
  p['p09_low_water']=tr((0,0,0,.800),(6.1,0,0,.906),(8.85,0,0,.944),(20,0,0,.958),(37.9,0,0,1.002),(47.7,0,0,1.040),(D,0,0,1.042))
  p['p09_loose_mark']=tr((0,4.22,-1.125,.963),(37.9,4.22,-1.125,.963),(40.1,4.22,-1.101,.961,8,2,0),(42.7,4.23,-1.085,.941,24,7,2),(45.47,4.24,-1.068,.906,47,-8,9),(47.7,4.29,-1.061,.873,66,-16,11),(D,4.29,-1.059,.867,68,-17,13))
  ct=[];rr=[]
  for t in T:
   z=at1([(0,.987),(39,.987),(41.5,1.18),(43.2,1.205),(46.5,1.205),(48.6,1.02),(D,.987)],t);xx,yy,az=at(a['vera']['root'],t);xx,yy=spin(xx,yy,az,-.05,-.36);ct.append([t,xx,yy,z,-18,0,az]);gx,gy=spin(xx,yy,az,.107,.041)
   rr.append([t,gx,gy,z-.010,at1([(0,0),(39,0),(41.5,1),(46.5,1),(49,0),(D,0)],t)])
  p['p09_timestamp_card']=tr(*roundrows(ct));p['p09_timestamp_card']['visible']=[[0,0],[39.35,0],[39.6,1],[48.6,1],[49.1,0],[D,0]];contacts(a['vera'],'r',rr,[[0,.09],[41.5,.5],[46.5,.48],[49,.05],[D,.05]])
 # The common sheets are neutral placeholders at both desks. A viewer cannot enumerate the other dressing to decode its list.
 if tag=='v':
  p['p09_witness_a']=tr((0,4.35,-.335,.966),(D,4.35,-.335,.966))
  p['p09_witness_b']=tr((0,4.65,-.335,.966),(D,4.65,-.335,.966))
 else:
  p['p09_witness_a']=tr((0,4.38,-3.51,.829),(D,4.38,-3.51,.829))
  p['p09_witness_b']=tr((0,4.68,-3.51,.829),(D,4.68,-3.51,.829))
 return p
def camera(a,p,tag,seed):
 role=ROLES[tag]
 f={'d':[(0,-3.04,2.44,1.45,29),(1.08,-3.58,1.64,1.12,31),(2.6,-3.59,1.62,1.14,31),(5.05,-3.62,1.65,1.14,30),(6.14,-3.04,2.49,1.42,26),(8.65,-3.04,2.49,1.19,29),(10.6,-3.02,2.47,1.28,30),(14.2,-2.85,2.30,1.10,29),(18,-3.54,2.31,1.31,26),(23.9,-3.01,2.48,1.24,29),(29.3,-3.00,2.40,1.14,31),(34.8,-3.00,2.47,1.23,31),(38,-3.00,2.48,1.25,30),(41.5,-3.05,2.24,1.11,31),(46.5,-3.0,2.48,1.25,28),(D,-3.01,2.49,1.25,28)],
    'v':[(0,3.72,.92,1.28,27),(2.6,3.76,.46,1.05,28),(4.90,4.05,.48,1.03,29),(6.45,4.20,.85,.98,28),(9.24,4.04,.98,1.02,28),(11.3,3.62,1.20,1.38,28),(15.1,3.72,1.16,1.29,29),(18.6,4.35,2.14,1.43,29),(22.5,4.24,2.08,1.43,29),(26.7,3.70,1.78,1.26,27),(31,3.97,.50,1.01,26),(36.2,3.63,1.12,1.35,28),(38,4.22,.81,.97,30),(41.0,4.24,.80,.951,29),(42.7,4.22,.77,.94,28),(46.1,4.20,.73,.93,28),(D,4.17,.82,1.00,28)]}[tag]
 times=sorted({i/2 for i in range(101)}|{q[0] for q in f}|{.8,41.5,43.2,45.2,46.6});rows=[]
 for t in times:
  x,y,_=at(a[role]['root'],t);tx,ty,tz,mm=at(f,t);z=1.55 if tag=='d' else 1.49
  if tag=='d':
   tx+=6.84;ty-=4.93
   if 6.7<=t<17.3 or 22.5<=t<=38.8 or t>=45.7:
    tx,ty,_=at(a['older']['root'],t);tz=1.203;mm=27
  else:
   if t<6.45:
    tx,ty,tz=at(p['p09_outside_sheet']['transform'],t)[:3];mm=24
   elif t<10.35 or 37.5<t<41.5 or t>47:
    tx=4.23;ty=-1.145;tz=.956;mm=27
   elif 10.35<=t<=17.90:
    tx,ty,_=at(a['asya']['root'],t);tz=1.40;mm=26
   elif 17.90<t<=26.1:
    tx,ty,_=at(a['marina']['root'],t);tz=1.34;mm=26
   else:
    tx,ty=4.65,-.27;tz=1.05
  if tag=='d' and 1.08<=t<=5.05:
   tx,ty,tz=at(p['p09_inner_device']['transform'],t)[:3];z=1.45
  if tag=='d' and 20.25<=t<=35.35:
   tx,ty,tz=at(p['p09_inside_book']['transform'],t)[:3];z=1.618;mm=27
  if tag=='v' and 41.5<=t<=46.1:
   tx,ty,tz=at(p['p09_timestamp_card']['transform'],t)[:3];z=1.53;mm=25
  r=max(.001,hypot(tx-x,ty-y));o=.29 if tag=='d' else .23;z+=.007*sin(t*1.52)
  comp=[x+o*(tx-x)/r,y+o*(ty-y)/r,z,tx,ty,tz,mm]
  if seed:
   w=at1([(0,0),(.6,.17),(2.6,.90),(3.6,1),(D,1)],t);comp=[i+(j-i)*w for i,j in zip(seed[-1][1:],comp)]
  rows.append([t,*comp])
 return roundrows(rows)

def make(root=ROOT,base=None,probe=False):
 root=Path(root);base=Path(base or root);cat=load(base/'art/units/E09.json')['shots'];inc={}
 for tag in 'dv':
  prev='E09.S02D.P'+('05' if tag=='d' else '06')
  source=cat.get(prev);incoming=load(base/source['clip']) if source else None
  if not probe and not incoming:raise ValueError('The real outgoing cut E09.S02D P05/P06 is required, not the preflight probe.')
  art=hardware(tag);dr=V+'e09_two_lists_'+tag+'.glb';art.emit(root/dr);glassfile(root/dr)
  a=lines(incoming['actors'] if incoming else {})
  p=fr(incoming['props']) if incoming else {}
  if tag=='v':p['print_source_mount']={'visible':[[0,1],[5,1],[5.3,0],[39.5,0],[40,1],[D,1]]}
  p=action(a,p,tag)
  if incoming:
   for actor in a:
    orig=incoming['actors'].get(actor)
    if not orig:continue
    for side, h0 in orig.get('hands',{}).items():
     h=a[actor].get('hands',{}).get(side);k=h0['keys'][-1][1:]
     if not h:
      if actor not in DEST or actor=='adultb':continue
      contacts(a[actor],side,[[0,*k],[.6,*k],[2.5,*k[:3],0],[D,*k[:3],0]],[[0,h0.get('grip',[[0,0]])[-1][1]],[2.5,.04],[D,.04]])
     else:
      for row in h['keys']:
       if row[0]>2.5:break
       f=at1([[0,0],[.45,0],[2.5,1],[D,1]],row[0]);row[1:]=[round(u+(v-u)*f,6) for u,v in zip(k,row[1:])]

  cam=camera(a,p,tag,incoming['camera'] if incoming else None)
  for n,b,e in zip(SPLITS[tag],(0,18,38),(18,38,50)):
   cp=V+'clips/ce09s03p'+n+'.json';dump(root/cp,dict(version=1,clock='shot',baked=True,duration=e-b,camera=window(cam,b,e),actors=window(a,b,e),props=window(p,b,e)))
   cast=[dict(role=r,model=V+MODELS[r]+'.glb',**({'when':{'eq':['state.asya','healthy']}} if r=='asya' else {'when':{'eq':['flag.crew17','ally']}} if r in ('marina','gleb') else {})) for r in a]
   inc['E09.S03.P'+n]=dict(set='print_canopy',setup='measured',model=(source or {}).get('model',V+'e09_printworks.glb'),dressing={'model':dr},cast=cast,clip=cp,**({'portraits':source['portraits']} if tag=='v' and source and source.get('portraits') else {}))
 merge(root,'E09',dict(schema=1,shots=inc),inc,replace=True)
if __name__=='__main__':
 import sys
 make(*sys.argv[1:])
