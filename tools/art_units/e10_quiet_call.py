"""E10.S03 ordinary ceremony W to quiet telephone. Scene before the consent.
Never place digits, recipient names, a call recording or a choice on a shared asset.
"""
from pathlib import Path
from math import hypot,sin,cos,pi,radians
import json,struct
from e10_cap_side import reblock as reblock_cap
from e02_street_reels import MODELS,rig,tr,write as dump,load
from e04_balance import bake
from e04_reels import at,window
from e03_court_model import ROOT,Model,game,align,js
from e09_print_set import painted,top,face
from merge_unit import write as merge
D=27
V='assets/visual/'
TABLE=(4.86,5.47,.868)
ROLE={'d':'denis','v':'vera'}
T=sorted({i/4 for i in range(109)}|{.3,1.4,2.4,3.8,4.2,5.7,6.50,7.63,9.3,10.5,12.4,13,13.3,14.2,14.9,15.2,16.3,17.1,18.9,19.65,20.6,21.5,22.3,23.1,24.3,25.4,26.6})
def rnd(rows):return [[round(x,6) for x in q] for q in rows]
def weight(points,t):return at(points,t)[0]
def spin(x,y,yaw,dx,dy):
 a=radians(yaw);return x+dx*cos(a)-dy*sin(a),y+dx*sin(a)+dy*cos(a)
def hold(m,s,track,grip):
 m.setdefault('hands',{})[s]=dict(space='world',pad='palm_locked',keys=rnd(track),grip=grip)
def freeze(obj):
 if isinstance(obj,dict):return {k:freeze(v) for k,v in obj.items()}
 if isinstance(obj,list) and obj and isinstance(obj[0],list):return [[0,*obj[-1][1:]]]
 return obj

def recess():
 w=Model()
 for n,h,r,k in [('velvet','566358',.93,0),('neutral','8c8d78',.77,0),('frame','555a4f',.37,.47),('metal','898b79',.39,.54),('oak','856d53',.76,0),('aged','62523e',.80,0),('blank','b6b493',.85,0),('paper','bcb694',.83,0),('ribbon','686a57',.92,0),('black','3b4642',.66,.08),('glass','83969b',.26,.15),('milky','bbbc9d',.56,0),('amber','9d764d',.57,.14),('greenfelt','4f5c50',.87,0)]:w.mat(n,h,r,k)
 B=w.box;Q=w.quad;T=w.tube
 # A semi-private working nook in the larger competition hall, not a second version of it.
 n='call_partition'
 for x in (3.53,4.37,5.21,6.02):
  B(n,'oak',(x,5.997,1.24),(.078,.110,2.48))
 for z in (.055,.879,2.45):
  B(n,'oak',(4.775,5.993,z),(2.55,.105,.083))
 for x in (3.95,4.79,5.62):
  B(n,'velvet',(x,6.003,.436),(.77,.081,.778));B(n,'glass',(x,6.007,1.71),(.77,.012,1.46))
  for j in range(4):B(n,'neutral',(x,5.969,.175+j*.148),(.721,.008,.002))
 for (x,y) in [(3.53,6.0),(6.02,6.0)]:B(n,'metal',(x,y,.089),(.088,.13,.177))
 n='call_workbench';x,y,z=TABLE
 B(n,'oak',(x,y,z-.045),(1.54,.75,.084));B(n,'aged',(x,y,z-.117),(1.48,.67,.092))
 B(n,'greenfelt',(x,y,z+.004),(1.36,.63,.009))
 for xx in (x-.655,x+.655):
  for yy in (y-.289,y+.289):B(n,'oak',(xx,yy,.386),(.070,.073,.773))
  T(n,'aged',(xx,y-.27,.213),(xx,y+.28,.213),.026,13)
 # A public blank form and a clip, and a completely opaque sleeve for any actual photograph.
 n='call_ledger';B(n,'black',(0,0,-.013),(.277,.211,.013));B(n,'paper',(0,0,0),(.256,.19,.012))
 for i in range(5):B(n,'ribbon',(0,-.072+.035*i,.0063),(.206,.0014,.001))
 n='call_clip';T(n,'metal',(-.009,-.018,.001),(-.009,.014,.002),.0025,9)
 T(n,'metal',(-.009,.014,.002),(.009,.014,.002),.0027,9);T(n,'metal',(.009,.014,.002),(.009,-.016,.002),.0028,9)
 T(n,'metal',(.009,-.016,.002),(-.005,-.016,.0015),.0025,9)
 n='call_archive_folder';B(n,'aged',(0,0,-.012),(.240,.184,.014));B(n,'velvet',(0,0,0),(.235,.180,.006));B(n,'paper',(0,0,.005),(.202,.149,.005))
 painted(w,'call_archive_still_safe',[('АРХИВ',37),('отметка проверена',23)]);top(w,n,'call_archive_still_safe',0,0,.008,.198,.145)
 n='call_display_frame';B(n,'metal',(5.44,5.744,1.086),(.46,.13,.312));B(n,'black',(5.44,5.665,1.103),(.386,.012,.239));B(n,'black',(5.44,5.722,.919),(.27,.190,.032))
 # The light does not depict a real official / identifiable public figure.
 n='call_display_glow';B(n,'milky',(5.44,5.655,1.104),(.368,.008,.220))
 n='call_visitor_device';B(n,'black',(0,0,0),(.072,.148,.014));B(n,'metal',(0,0,.008),(.064,.132,.007))
 painted(w,'call_verified_marker',[('ВРЕМЯ ЗВОНКА',31),('подтверждено',24)]);top(w,n,'call_verified_marker',0,0,.0122,.064,.111)
 n='call_phone_base'
 B(n,'black',(0,0,.024),(.252,.182,.047));B(n,'black',(0,.048,.067),(.244,.081,.067))
 # Blank keys intentionally have no digit/number legend. The hand shields the panel from the camera too.
 B(n,'metal',(0,-.029,.052),(.118,.079,.011))
 for iy in range(3):
  for ix in range(3):B(n,'greenfelt',(-.037+ix*.036,-.052+iy*.026,.062),(.027,.019,.012))
 for xx in (-.093,.093):B(n,'black',(xx,.048,.102),(.041,.045,.017))
 n='call_phone_receiver'
 T(n,'black',(-.093,.016,.018),(.093,.016,.018),.019,16)
 for xx in (-.104,.104):
  T(n,'black',(xx,.013,-.012),(xx,.015,.022),.032,22);T(n,'metal',(xx,.014,-.014),(xx,.014,-.009),.021,19)
 # Recessed phone cord slack during S03. Later handset use gets its own articulated cable.
 n='call_phone_coil'
 for i in range(91):
  u=i/90
  def P(v):return (.12+.15*v,.048+.11*v-.136*sin(pi*v)+.010*cos(v*48*pi),.013+.011*sin(v*48*pi))
  T(n,'black',P(u),P(u+.0109),.003,7)
 # Chair is moved only by its real back rail; configured relative to floor.
 n='call_wait_chair';B(n,'oak',(0,0,.445),(.438,.415,.052));B(n,'oak',(0,.181,.752),(.424,.048,.260))
 for xx in (-.178,.178):
  for yy in (-.162,.166):T(n,'metal',(xx,yy,0),(xx,yy,.419 if yy<0 else .865),.017,13)
 T(n,'aged',(-.197,.185,.883),(.193,.185,.883),.021,18)
 # Officer's cap with cloth crown, real brim fold and stitching. Unbranded.
 n='call_officer_cap'
 for (za,zb,ra,rb,col) in [(0,.037,.119,.125,'black'),(.037,.072,.125,.129,'velvet'),(.072,.079,.129,.105,'velvet')]:
  for j in range(40):
   a=2*pi*j/40;b=2*pi*(j+1)/40
   def p(x,r,z):return r*cos(x),r*.88*sin(x),z+.009*sin(x*2)
   Q(n,col,p(a,ra,za),p(b,ra,za),p(b,rb,zb),p(a,rb,zb))
 T(n,'velvet',(0,0,.077),(0,0,.082),.107,40)
 for i in range(18):
  a=-2.56+i*.097;b=a+.097
  def pt(v,r,z):return r*cos(v),r*sin(v),z-.019*cos(v+.2)
  Q(n,'black',pt(a,.103,.015),pt(b,.103,.015),pt(b,.174,-.005),pt(a,.174,-.005))
 # Two separate muted mic bodies. No prefilled answer, switch or family assignment.
 for s,x0 in [('d',4.38),('v',5.31)]:
  n='call_mic_'+s;T(n,'metal',(x0,5.40,.875),(x0,5.40,.895),.044,18);T(n,'black',(x0,5.40,.895),(x0,5.355,1.089),.008,10)
  T(n,'black',(x0,5.367,1.089),(x0,5.312,1.084),.017,15)
 return w
def inject(path):
 raw=path.read_bytes();n=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+n]);b=raw[20+n:]
 lights=[]
 for m in g['materials']:
  if m['name']=='milky':m['emissiveFactor']=[.19,.175,.094]
  if m['name']=='glass':m.update(alphaMode='BLEND',doubleSided=True);m['pbrMetallicRoughness']['baseColorFactor'][3]=.17
 for name,loc,active,color,power,radius in [('call_task_lamp',(4.76,5.71,2.02),None,[1,.87,.67],7.5,3.4),('call_frame_emitter',(5.44,5.58,1.23),'call_display_glow',[.78,.83,.66],.82,.9)]:
  idx=len(g['nodes']);g['nodes'].append(dict(name=name,translation=game(loc),extensions={'KHR_lights_punctual':{'light':len(lights)}}));lights.append(dict(type='point',color=color,intensity=power,range=radius))
  if active:next(n for n in g['nodes'] if n['name']==active).setdefault('children',[]).append(idx)
  else:g['scenes'][0]['nodes'].append(idx)
 g['extensionsUsed']=['KHR_lights_punctual'];g['extensions']={'KHR_lights_punctual':{'lights':lights}}
 z=align(js(g),b' ');path.write_bytes(struct.pack('<III',0x46546c67,2,20+len(z)+len(b))+struct.pack('<II',len(z),0x4e4f534a)+z+b)

# Actor blocking is tweaked to the true terminal S02 next. The chair/receiver are
# on different planes. No player dials or picks up the phone until the next scene.
DEFAULT={'denis':(3.90,4.36,131),'vera':(5.41,4.55,-160),'major':(4.65,5.93,2),'archivist':(5.72,5.57,-80),'lida':(3.10,5.61,64),'asya':(3.91,4.65,89),'marina':(5.49,6.57,-107),'gleb':(4.23,6.66,-104)}
SCORE={
 'denis':[(6.3,3.87,4.46,136),(10.5,3.96,4.72,144),(13,4.16,4.72,122),(14.2,4.25,4.91,102),(16.3,4.29,5.08,97),(17.10,4.31,5.14,102),(18.9,4.19,4.92,131),(20.6,4.28,4.66,139),(25,4.41,4.69,145),(D,4.42,4.72,148)],
 'vera':[(6.3,5.51,4.57,-141),(10.5,5.56,4.64,-145),(13,5.53,4.78,-121),(16.3,5.58,4.87,-112),(20.6,5.50,4.83,-112),(22.3,5.38,4.91,-116),(24.3,5.25,4.98,-114),(25.4,5.22,5.00,-106),(D,5.22,5.00,-104)],
 'major':[(6.3,4.64,5.93,5),(10.5,4.68,5.96,3),(13,4.64,5.94,1),(16.3,4.68,5.94,4),(20.6,4.66,5.94,15),(25,4.60,5.92,19),(D,4.58,5.91,21)],
 'archivist':[(6.3,5.64,5.57,-54),(10.5,5.75,5.56,-91),(13,5.73,5.44,-91),(16.3,5.82,5.56,-139),(20.6,5.94,6.26,-172),(25,5.96,6.29,-132),(D,5.96,6.29,-131)],
 'asya':[(6.3,3.89,4.57,89),(10.5,3.91,4.57,86),(13,3.85,4.78,94),(16.3,3.92,4.98,119),(20.6,3.81,5.29,81),(25,3.74,5.47,87),(D,3.76,5.47,85)],
 'lida':[(6.3,3.20,5.75,66),(10.5,3.37,5.71,61),(13,3.33,5.69,56),(16.3,3.25,5.67,48),(20.6,3.20,5.59,39),(25,3.18,5.57,45),(D,3.17,5.57,49)],
 'marina':[(6.3,5.61,6.53,-107),(10.5,5.51,6.58,-113),(13,5.43,6.56,-107),(16.3,5.34,6.48,-88),(20.6,5.24,6.53,-106),(25,5.10,6.53,-102),(D,5.08,6.52,-100)],
 'gleb':[(6.3,4.22,6.55,-97),(10.5,4.36,6.53,-108),(13,4.35,6.50,-111),(16.3,4.31,6.49,-109),(20.6,4.22,6.51,-100),(25,4.10,6.46,-105),(D,4.07,6.45,-105)]}
def enact(prior=None):
 old=(prior or {}).get('actors',{});actors={}
 for i,(r,arr) in enumerate(SCORE.items()):
  orig=old.get(r,{});xyz=orig.get('root',[[0,*DEFAULT[r]]])[-1][1:];sp=orig.get('spine',[[0,0,0,0]])[-1][1:];nk=orig.get('neck',[[0,0,0,0]])[-1][1:];first=arr[0]
  seed=min(3.8,max(.65,hypot(xyz[0]-first[1],xyz[1]-first[2])*.63))
  if r in ('major','archivist'):
   # Two intentional movement pauses before the first physically touched item.
   path=[[0,*xyz],[.21,*xyz],[seed,*[.40*a+.60*b for a,b in zip(xyz,first[1:])]],*arr]
  else:path=[[0,*xyz],[.35,*xyz],[seed,*[.45*a+.55*b for a,b in zip(xyz,first[1:])]],*arr]
  actor=rig(path,[[0,*nk],[2.5+.14*(i%4),9,7-i%12,1],[6.5+i%4*.19,12,-9+i%13,-1],[9.3+i%3*.28,4,-3+i%7,0],[12.4+.22*(i%3),2,8-(i%10),1],[16.3+.3*(i%4),6,-7+i%9,0],[19.65+i%3*.27,-1,8-i%12,0],[D,3,0,0]],[[0,*sp],[3.3,4,-2,1],[6.5,8,2,0],[10.5,12,1,-1],[13,6,0,0],[17.1,8,1,1],[20.6,5,0,1],[24.3,6,0,0],[D,3,0,0]])
  actor['drop']=[[0,orig.get('drop',[[0,0]])[-1][1]],[3.7,-.02],[D,-.026]]
  if r=='denis':
   actor['drop']=[[0,orig.get('drop',[[0,0]])[-1][1]],[3.7,-.02],[13,-.02],[14.2,-.134],[16.3,-.127],[17.1,-.12],[19.65,-.04],[D,-.026]]
   actor['spine']=[[0,*sp],[5.7,7,-2,1],[13,7,0,1],[14.2,19,3,1],[16.3,22,6,1],[17.1,18,3,1],[19.65,7,0,1],[D,3,0,0]]
  if r=='vera':
   actor['drop']=[[0,orig.get('drop',[[0,0]])[-1][1]],[3.7,-.02],[20.6,-.02],[22.3,-.05],[24.3,-.115],[D,-.112]]
   actor['spine']=[[0,*sp],[5.7,6,-1,1],[18.9,4,0,1],[22.3,9,3,1],[24.3,16,2,1],[D,17,0,0]]
  if r=='archivist':actor['costume']='everyday';actor['drop']=[[0,orig.get('drop',[[0,0]])[-1][1]],[3.7,-.08],[7.63,-.12],[13,-.04],[D,-.02]]
  ff={k:tuple(v[-1][1:]) for k,v in orig.get('feet',{}).items()};bake(actor,D,ff or None);actors[r]=actor
 return actors
def score(a,prior=None):
 p={}
 p['call_ledger']=tr((0,4.78,5.55,.888),(D,4.78,5.55,.888));p['call_display_glow']={'visible':[[0,1],[4.20,1],[4.25,0],[D,0]]}
 p['call_phone_base']=tr((0,4.86,5.36,.886),(D,4.86,5.36,.886));p['call_phone_receiver']=tr((0,4.86,5.392,.993),(D,4.86,5.392,.993));p['call_phone_coil']=tr((0,4.86,5.36,.884),(D,4.86,5.36,.884))
 doc=[(0,4.77,5.57,.891),(5.5,4.77,5.57,.891),(6.85,4.79,5.57,1.004),(7.63,4.88,5.53,1.123),(9.3,4.96,5.47,1.087),(10.5,4.91,5.49,.966),(11.3,4.89,5.51,.902),(D,4.89,5.51,.902)]
 p['call_archive_folder']=tr(*doc)
 clip=[(0,4.69,5.59,.898),(3.8,4.69,5.59,.898),(4.5,4.67,5.59,.943),(5.7,4.65,5.59,1.025),(6.5,4.60,5.61,.987),(7.63,4.53,5.60,.886),(D,4.53,5.60,.886)]
 p['call_clip']=tr(*clip)
 ch=[(0,4.78,4.66,0),(13,4.78,4.66,0),(14.2,4.79,4.65,0),(15.2,4.81,4.80,0),(16.3,4.82,4.93,0),(17.1,4.82,5.01,0),(D,4.82,5.01,0)]
 p['call_wait_chair']=tr(*[[t,x,y,z] for t,x,y,z in ch])
 cc=[];ar=[];bk=[];wait=[];cover=[];cap=[];cr=[]
 for t in T:
  x,y,z=at(clip,t);cc.append([t,x+.007,y-.005,z+.011,weight([(0,0),(3.8,0),(4.4,1),(6.5,1),(7.63,.40),(8.2,0),(D,0)],t)])
  arc=weight([(0,0),(6.50,0),(6.85,.89),(7.63,1),(10.5,1),(11.3,.81),(12.4,0),(D,0)],t);x,y,z=at(doc,t);ar.append([t,x+.088,y+.053,z+.014,arc])
  # Empty chair slides gently from the front while always resting on the ground.
  x,y,z=at(ch,t);bk.append([t,x-.178,y+.185,z+.898,weight([(0,0),(13,0),(14.2,1),(16.3,1),(17.1,.94),(18,0),(D,0)],t)])
  x,y,yaw=at(a['major']['root'],t);cx,cy=spin(x,y,yaw,.027,-.091);h=1.707
  f=weight([(0,0),(18.9,0),(19.65,.17),(20.6,.59),(21.5,.87),(22.3,1),(D,1)],t);cx+=(4.57-cx)*f;cy+=(5.65-cy)*f;h=1.707+sin(pi*f)*.11-(1.707-.902)*f
  cap.append([t,cx,cy,h,9*f,0,yaw]);qx,qy=spin(cx,cy,yaw,.092,.008);cr.append([t,qx,qy,h+.028,weight([(0,0),(17.1,0),(18.9,.94),(19.65,1),(21.5,1),(22.3,1),(23.1,.35),(24.3,0),(D,0)],t)])
  # No number is written into the asset; this palm still shields the controls.
  cover.append([t,4.87,5.309,.962,weight([(0,0),(22.4,0),(23.1,.38),(24.3,1),(D,1)],t)])
 p['call_officer_cap']=tr(*rnd(cap))
 hold(a['major'],'r',[[t,*(cc[i][1:4] if t<15 else cr[i][1:4]),cc[i][4] if t<15 else cr[i][4]] for i,t in enumerate(T)],[[0,.03],[4.4,.51],[6.5,.48],[8.2,.03],[17.1,.03],[19.65,.58],[22.3,.53],[23.1,.08],[D,.03]])
 hold(a['major'],'l',ar,[[0,.03],[7.63,.42],[11.3,.25],[12.4,.06],[D,.06]])
 hold(a['denis'],'r',bk,[[0,.04],[14.2,.52],[16.3,.60],[17.1,.55],[18,.05],[D,.04]])
 hold(a['vera'],'r',cover,[[0,.04],[22.4,.03],[24.3,.05],[D,.05]])
 dev=[];hr=[]
 for t in T:
  x,y,yaw=at(a['archivist']['root'],t);xx,yy=spin(x,y,yaw,.189,-.276);z=weight([(0,1.052),(6.50,1.052),(9.3,1.185),(10.5,1.132),(12.4,1.053),(D,1.05)],t)
  dev.append([t,xx,yy,z,-13,0,yaw]);hr.append([t,xx+.02,yy-.013,z-.008,1])
 p['call_visitor_device']=tr(*rnd(dev));hold(a['archivist'],'l',hr,[[0,.43],[8.8,.51],[12.4,.47],[D,.43]])
 if prior:
  for actor in a:
   orig=prior['actors'].get(actor)
   if not orig:continue
   for side,h0 in orig.get('hands',{}).items():
    cur=a[actor].get('hands',{}).get(side);q=h0['keys'][-1][1:]
    if not cur:
     hold(a[actor],side,[[0,*q],[.45,*q],[1.45,*q[:3],0],[D,*q[:3],0]],[[0,h0.get('grip',[[0,0]])[-1][1]],[1.45,.039],[D,.039]])
    else:
     for k in cur['keys']:
      if k[0]>1.45:break
      f=weight([[0,0],[.45,0],[1.45,1],[D,1]],k[0]);k[1:]=[round(u+(v-u)*f,6) for u,v in zip(q,k[1:])]
 return p
def clear_chair_turn(comp,t):
 # The old near-eye origin crossed Denis's own brow while he straightened.
 # Track the practical from his right side; do not move the subject, axis of
 # attention, shot boundary or the following cap/telephone hand animation.
 if 13.25<t<21.5:
  f=weight([(13.25,0),(15.1,1),(18.9,1),(21.5,0)],t)
  for i,d in enumerate((.39,.10,.10)):comp[i]+=d*f
 return comp

def clear_desk_lean(comp,t):
 # As Vera leans over the desk, follow in front of her right temple rather
 # than leaving the lens inside her face. The subject/phone/guest keep their
 # authored marks and the smooth rise starts only after the cap is lifted.
 f=weight([(18.0,0),(21.2,1),(D,1)],t)
 for i,d in enumerate((.17,.29,.12)):comp[i]+=d*f
 return comp

def lens(a,p,s,prior):
 c=(prior or {}).get('camera')
 targets={
 'd':[(0,4.65,5.55,1.17,29),(2.4,4.73,5.54,1.03,29),(3.8,4.70,5.59,.92,32),(5.7,4.64,5.6,.94,31),(6.5,4.72,5.60,1.10,28),(7.63,4.88,5.56,1.12,31),(9.3,4.96,5.45,1.11,28),(10.9,4.87,5.49,.96,27),(13,4.77,4.68,.67,26),(14.9,4.78,4.79,.65,26),(16.3,4.81,4.94,.76,26),(18.9,4.66,5.86,1.52,27),(20.6,4.67,5.77,1.55,29),(22.3,4.68,5.66,1.18,27),(25.4,4.86,5.35,1.00,29),(D,4.86,5.36,1.03,28)],
 'v':[(0,4.76,5.50,1.15,27),(2.4,5.45,5.73,1.15,27),(4.2,5.44,5.68,1.12,29),(5.7,5.41,5.59,1.15,25),(6.50,5.55,5.53,1.15,27),(7.63,5.58,5.57,1.18,26),(9.3,5.55,5.59,1.16,30),(10.5,4.94,5.50,1.06,29),(13,5.13,5.28,1.10,27),(14.9,4.86,4.78,.77,27),(17.1,4.87,5.17,1.02,26),(18.9,4.65,5.89,1.51,26),(20.6,4.61,5.84,1.52,27),(22.3,4.57,5.65,.97,26),(24.3,4.83,5.35,1.03,26),(D,4.85,5.36,1.04,26)]}[s]
 role=ROLE[s];out=[]
 for t in sorted({i/2 for i in range(55)}|{q[0] for q in targets}|{4.25,7.63,14.2,17.1,19.65,22.3}):
  x,y,yaw=at(a[role]['root'],t);xx,yy,zz,mm=at(targets,t)
  if s=='v' and 7.08<=t<=9.55:xx,yy,zz=at(p['call_visitor_device']['transform'],t)[:3]
  dz=1.556 if s=='d' else 1.494;dz+=.006*sin(t*1.73);dd=max(.001,hypot(xx-x,yy-y));dist=.24 if s=='d' else .226
  comp=[x+dist*(xx-x)/dd,y+dist*(yy-y)/dd,dz,xx,yy,zz,mm]
  if s=='d' and t<4.2:
   # Keep the optical centre outside the nearby witness at the joined draw.
   lateral=weight([(0,1),(2.2,1),(4.2,0)],t)
   comp[0]+=.32*lateral;comp[1]+=.22*lateral;comp[2]+=.08*lateral
  if s=='d':clear_chair_turn(comp,t)
  if s=='v':clear_desk_lean(comp,t)
  if c:
   f=weight([(0,0),(.25,0),(1.75,.65),(3.6,1),(D,1)],t);comp=[u+(v-u)*f for u,v in zip(c[-1][1:],comp)]
  out.append([t,*comp])
 return rnd(out)

def make(root=ROOT,base=None,use_outgoing=False):
 # Approved contract: S02 final cut ends on these canonical S03 first states.
 # The optional override is only an authoring tool for a separate joined rehearsal.
 root=Path(root);base=Path(base or root);index=base/'art/units/E10.json';old=load(index)['shots'] if index.exists() else {}
 grants={};detail=V+'e10_quiet_call.glb';recess().emit(root/detail);inject(root/detail)
 for tag in 'dv':
  ref=old.get('E10.S02.P'+('13' if tag=='d' else '14'));prior=load(base/ref['clip']) if use_outgoing and ref else None
  if use_outgoing and not prior:raise ValueError('missing final S02 linked cut')
  a=enact(prior);p=score(a,prior);c=lens(a,p,tag,prior)
  for no,b,e in [('01',0,13),('05',13,27)] if tag=='d' else [('02',0,13),('06',13,27)]:
   clip=V+'clips/ce10s03p'+no+'.json'
   dump(root/clip,reblock_cap(dict(version=1,clock='shot',baked=True,duration=e-b,camera=window(c,b,e),actors=window(a,b,e),props=window(p,b,e)),b))
   cast=[dict(role=r,model=V+MODELS[r]+'.glb',**({'when':{'eq':['state.'+r,'healthy']}} if r in ('denis','vera','asya','lida','marina','gleb') else {})) for r in a]
   grants['E10.S03.P'+no]=dict(set=(ref or {}).get('set','contest_hall'),setup='measured',model=(ref or {}).get('model',V+'e10_competition_hall.glb'),dressing={'model':detail},cast=cast,clip=clip)
 merge(root,'E10',dict(schema=1,shots=grants),grants,replace=True)
if __name__=='__main__':
 import sys
 make(*sys.argv[1:])
