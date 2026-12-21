"""Existing E05.S05 R2/R3 authored views. Film time, story and licensed voices are untouched.
Metres, Blender Z-up. Reuse the published terminal pose; every elected medium is physical,
role-scoped and generated in its own GLB. No substitute document, private audio or ink layer.
"""
from pathlib import Path
from math import hypot,sin,cos,pi,radians
import json,struct
from e02_street_reels import load,write,tr
from e04_reels import at
from e03_court_model import ROOT,Model,game,align,js
from e05_review_case import review_case_model,HINGE
from merge_unit import write as merge
V='assets/visual/'
D=22.
BODY=(4.32,.605,1.071)
RID={
 'r2':('03','04'), 'r3':('07','08')
}
T=sorted({i/6 for i in range(133)}|{.3,1.4,2.1,2.6,3.3,3.95,4.6,5.25,6.1,6.7,7.2,7.8,8.073,8.8,9.3,9.8,10.05,10.6,11.3,12.4,13.3,14.2,15.2,15.8,16.3,17.1,18.3,19.5,20.7,21.6,22})
def f(keys,t):return at(keys,t)[0]
def rr(rows):return [[round(q,6) for q in x] for x in rows]
def zrot(x,y,a):
 a=radians(a);return x*cos(a)-y*sin(a),x*sin(a)+y*cos(a)
def vis(on,begin=0,end=D):return [[0,0],[max(0,begin-.005),0],[begin,int(on)],[end,int(on)]]
def pkeys(table,*angles):return tr(*[r+list(angles) for r in table])
def reseal(path):
 d=path.read_bytes();n=struct.unpack_from('<I',d,12)[0];g=json.loads(d[20:20+n]);b=d[20+n:]
 for m in g['materials']:
  if m['name']=='trayglass':m.update(alphaMode='BLEND',doubleSided=True);m['pbrMetallicRoughness']['baseColorFactor'][3]=.27
 raw=align(js(g),b' ');path.write_bytes(struct.pack('<III',0x46546c67,2,20+len(raw)+len(b))+struct.pack('<II',len(raw),0x4e4f534a)+raw+b)

def shell(branch,side):
 m=Model()
 for n,h,r,k in [('trayglass','9faea3',.28,.17),('rim','b4b8ac',.42,.51),('brass','998362',.49,.62),('reel','6d6856',.72,.04),('ring','c9b994',.45,.31),('kraft','b49b6d',.87,0),('kraftedge','8a7651',.90,0),('paper','d7c8a4',.90,0),('leather','6f5c46',.76,0),('ox','576b68',.77,0),('bone','c7bea5',.82,0),('felt','5a6757',.96,0),('wood','876043',.74,0),('mark','c7b997',.89,0)]:m.mat(n,h,r,k)
 B=m.box;Q=m.quad;T=m.tube
 # A true hollow carrier and actual lid hinge, never a streamed recording or text.
 review_case_model(m)
 def tray(n):
  B(n,'trayglass',(0,0,.005),(.260,.172,.010))
  for x in (-.131,.131):
   B(n,'rim',(x,0,.014),(.006,.176,.019))
   T(n,'rim',(x,-.090,.023),(x,.090,.023),.003,10)
  for y in (-.089,.089):
   B(n,'rim',(0,y,.014),(.259,.005,.018));T(n,'brass',(-.086,y,.026),(.086,y,.026),.0035,10)
  for x in (-.094,.094):
   for y in (-.065,.065):B(n,'felt',(x,y,.001),(.012,.012,.002))
 def reel(n,r):
  for j in range(38):
   a=2*pi*j/38;b=2*pi*(j+1)/38
   def p(a,r,h):return r*cos(a),r*sin(a),h
   for z in (.004,.016):
    Q(n,'ring',p(a,r*.79,z),p(a,r,z),p(b,r,z),p(b,r*.79,z))
   Q(n,'reel',p(a,r*.80,.004),p(b,r*.80,.004),p(b,r*.80,.016),p(a,r*.80,.016))
  for j in range(7):
   a=2*pi*j/7
   T(n,'bone',(.013*cos(a),.013*sin(a),.017),(r*.89*cos(a),r*.89*sin(a),.017),.0025,8)
  T(n,'brass',(0,0,.009),(0,0,.018),.012,18)
  T(n,'leather',(r*.70,0,.017),(r*.76,.018,.018),.007,8)
 # Tea/cork and actual tab stay where the original reader would find them.
 B('s05_alt_stub','paper',(.57,.356,.804),(.088,.058,.004))
 B('s05_alt_coaster','kraft',(.35,.395,.802),(.143,.128,.004))
 if branch=='r2':
  tray('s05_short_tray');reel('s05_short_excerpt',.044)
  # Original wrapped return contains no accessible spool surface, and second shelf remains empty.
  n='s05_return_wallet';B(n,'kraft',(0,0,.027),(.192,.171,.052));B(n,'kraftedge',(0,0,.058),(.180,.153,.008))
  for x in (-.087,.087):
   T(n,'paper',(x,-.078,.061),(x,.079,.061),.002,9)
   B(n,'felt',(x,0,.018),(.015,.146,.015))
  for x in (-.067,.067):
   Q(n,'paper',(x-.016,.077,.061),(x+.013,.077,.061),(x+.014,.049,.063),(x-.016,.042,.063))
  n='s05_empty_rail'
  for x in [-.151,.151]:B(n,'wood',(x,0,.011),(.021,.270,.022));B(n,'rim',(x-.005,0,.024),(.005,.251,.005))
  for y in [-.135,.135]:B(n,'felt',(0,y,.002),(.278,.012,.004))
 else:
  tray('s05_common_original_tray');tray('s05_common_copy_tray')
  reel('s05_common_original',.071);reel('s05_common_copy',.050)
  # One shared dry-stamp has no ink, initials, digits or personal contents.
  n='s05_dry_stamp';B(n,'leather',(0,0,.009),(.066,.043,.017));B(n,'brass',(0,0,.018),(.065,.041,.004))
  T(n,'wood',(0,0,.022),(0,0,.083),.011,18);T(n,'wood',(0,0,.080),(0,0,.107),.024,22,r2=.017)
  for x in (-.012,.011):B(n,'bone',(x,0,.001),(.008,.024,.002))
  for c in ('a','b'):
   # Both blank slips carry the same embossed index pattern AFTER the actual press.
   n='s05_dry_register_'+c
   B(n,'paper',(0,0,0),(.090,.056,.003))
   n='s05_dry_index_'+c
   for x in (-.012,.011):
    Q(n,'mark',(x-.004,-.012,.0021),(x+.004,-.012,.0021),(x+.002,.011,.0022),(x-.002,.011,.0022))
    T(n,'bone',(x,-.011,.0021),(x,.010,.0022),.0014,7)
  if side=='d':
   n='s05_empty_promise';B(n,'kraft',(0,0,-.004),(.246,.161,.008))
   B(n,'paper',(0,0,.001),(.231,.147,.002))
   for x in (-.116,.116):T(n,'kraftedge',(x,-.072,.002),(x,.071,.002),.002,9)
   # Rim, entirely empty centre, no marker written or revealed to the other seat.
   for i in range(8):
    x=-.095+i*.027;Q(n,'paper',(x,-.068,.002),(x+.027,-.068,.002),(x+.021,-.088,.009+sin(pi*(i+1)/9)*.020),(x-.003,-.088,.009+sin(pi*i/9)*.020))
 return m

def prop_path(rows,yaw=None):
 out=[]
 for t in T:
  x,y,z=at(rows,t);a=f(yaw,t) if yaw else 0;out.append((t,x,y,z,0,0,a))
 return tr(*rr(out))
def note(actor,s,entries):
 actor.setdefault('hands',{})[s]=dict(space='world',pad='palm_locked',keys=rr([r[:5] for r in entries]),grip=rr([[q[0],q[5]] for q in entries]))
def with_grip(actor,s,object_path,offset,weight,grip,base):
 h=[]
 for t in T:
  x,y,z,rx,ry,az,_=at(object_path['transform'],t);dx,dy=zrot(offset[0],offset[1],az);w=f(weight,t);g=f(grip,t)
  h.append([t,x+dx,y+dy,z+offset[2],w,g])
 # Preserve both sampled terminal and initial values, including the consent-safe common exit.
 old=base.get('hands',{}).get(s)
 if old:
  h[0]=[0,*old['keys'][0][1:],old['grip'][0][1]]
  h[-1]=[D,*old['keys'][-1][1:],old['grip'][-1][1]]
 note(actor,s,h)
def fixed(x,y,z):
 return tr((0,x,y,z),(D,x,y,z))
def case(p):
 p['review_blue_case']=fixed(*BODY)
 p['review_blue_lid']=tr((0,*[a+b for a,b in zip(BODY,HINGE)],-84,0,0),(D,*[a+b for a,b in zip(BODY,HINGE)],-84,0,0))

BORROW=[(0,4.285,-.45,1.068),(3.3,4.285,-.45,1.068),(3.95,4.256,-.428,1.125),(4.6,4.180,-.395,1.190),(5.25,4.119,-.311,1.209),(6.1,4.10,-.213,1.185),(6.7,4.08,-.104,1.157),(7.2,4.05,-.050,1.120),(7.8,4.07,-.04,1.093),(8.8,4.11,.005,1.110),(10.05,4.17,.064,1.179),(11.3,4.17,.130,1.170),(12.4,4.17,.223,1.150),(13.3,4.17,.309,1.156),(14.2,4.17,.372,1.166),(15.2,4.15,.437,1.141),(16.3,4.05,.433,1.102),(17.1,3.98,.431,1.084),(18.3,3.97,.466,1.078),(20.7,3.92,.560,1.066),(D,3.92,.560,1.066)]
SHORT=[(0,4.285,.035,1.064),(9.56,4.285,.035,1.064),(10.05,4.262,.048,1.115),(10.8,4.192,.121,1.225),(11.68,4.156,.264,1.245),(12.55,4.187,.407,1.241),(13.25,4.223,.540,1.242),(14.06,4.275,.605,1.226),(14.68,4.30,.607,1.141),(15.22,4.303,.606,1.087),(D,4.303,.606,1.087)]
STAMP=[(0,4.18,-.680,1.065),(3.3,4.18,-.680,1.065),(3.95,4.159,-.640,1.135),(4.6,4.17,-.540,1.162),(5.25,4.20,-.471,1.099),(5.7,4.23,-.450,1.068),(6.10,4.23,-.450,1.068),(6.7,4.193,-.415,1.117),(7.8,4.200,-.291,1.114),(9.8,4.208,-.139,1.112),(10.45,4.212,-.116,1.068),(10.80,4.212,-.116,1.068),(11.3,4.19,-.145,1.144),(11.8,4.15,-.246,1.128),(12.4,4.134,-.293,1.066),(D,4.134,-.293,1.066)]
R2_BORROW=[(0,0),(3.3,.99),(3.95,1),(7.2,1),(10.05,1),(14.2,1),(16.3,1),(18.3,1),(19.5,1),(20.7,.98),(21.6,0),(D,0)]
R3_STAMP=[(0,0),(3.3,.99),(3.95,1),(5.7,1),(9.8,1),(12.4,1),(13.3,.45),(14.2,0),(D,0)]
R2_EX=[(0,0),(8.3,.4),(9.56,1),(15.22,1),(15.8,.66),(17.1,0),(D,0)]
OPEN_SECOND=[(0,4.282,-.045,1.065),(8.8,4.282,-.045,1.065),(9.3,4.27,-.044,1.085),(9.8,4.254,-.034,1.076),(10.05,4.253,-.033,1.067),(D,4.253,-.033,1.067)]
PROMISE=[(0,3.97,-.955,1.108),(12.4,3.97,-.955,1.108),(14.2,3.94,-.989,1.164),(15.2,3.90,-.972,1.239),(16.3,3.88,-1.025,1.258),(17.1,3.88,-1.015,1.221),(18.3,3.89,-.966,1.148),(19.5,3.91,-.879,1.089),(D,3.91,-.879,1.089)]

def enact(source,branch,side):
 a=source['actors'];p={};case(p)
 if branch=='r2':
  carrier=[]
  for t in T:
   x,y,yaw=at(a['archivist']['root'],t);dx,dy=zrot(-.009,-.319,yaw);ax,ay=x+dx,y+dy
   bz=f([(0,1.069),(6.1,1.142),(8.8,1.160),(14.2,1.151),(18.3,1.142),(20.7,1.083),(D,1.075)],t)
   w=f([(0,0),(6.1,0),(8.8,1),(20.7,1),(D,1)],t);px,py,pz=at(BORROW,t)
   carrier.append([t,px+(ax-px)*w,py+(ay-py)*w,pz+(bz-pz)*w,0,0,yaw-90])
  p['s05_return_wallet']=tr(*rr(carrier))
  p['s05_short_tray']=prop_path(SHORT)
  p['s05_short_excerpt']=prop_path([(t,x,y,z+.012) for t,x,y,z in SHORT])
  p['s05_empty_rail']=fixed(4.29,-.45,1.066)
  for h,of in [('r',(-.064,-.070,.038)),('l',(-.060,.073,.040))]:
   base=json.loads(json.dumps(a['archivist']));with_grip(a['archivist'],h,p['s05_return_wallet'],of,R2_BORROW,[(0,.06),(3.95,.49),(17.1,.48),(20.7,.06),(D,.06)],base)
  for h,of in [('r',(-.057,-.085,.026)),('l',(-.057,.085,.026))]:
   base=json.loads(json.dumps(a['vera']));with_grip(a['vera'],h,p['s05_short_tray'],of,R2_EX,[(0,.06),(9.56,.55),(15.22,.55),(17.1,.06),(D,.06)],base)
 else:
  do=[(0,4.285,-.45,1.064),(D,4.285,-.45,1.064)]
  p['s05_common_original_tray']=prop_path(do);p['s05_common_original']=prop_path([(t,x,y,z+.014) for t,x,y,z in do])
  p['s05_common_copy_tray']=prop_path(OPEN_SECOND);p['s05_common_copy']=prop_path([(t,x,y,z+.014) for t,x,y,z in OPEN_SECOND])
  p['s05_dry_stamp']=prop_path(STAMP)
  for n,x,y,t in [('a',4.23,-.450,5.70),('b',4.212,-.116,10.45)]:
   p['s05_dry_register_'+n]=fixed(x,y,1.066);p['s05_dry_index_'+n]=fixed(x,y,1.067)
   p['s05_dry_index_'+n]['visible']=[[0,0],[t-.005,0],[t,1],[D,1]]
  base=json.loads(json.dumps(a['archivist']));with_grip(a['archivist'],'r',p['s05_dry_stamp'],(-.012,-.005,.074),R3_STAMP,[(0,.06),(3.95,.57),(12.40,.53),(14.2,.06),(D,.06)],base)
  for h,of in [('r',(-.079,-.079,.024)),('l',(-.069,.082,.026))]:
   base=json.loads(json.dumps(a['vera']));with_grip(a['vera'],h,p['s05_common_copy_tray'],of,[(0,0),(8.3,0),(8.8,.96),(9.3,1),(10.05,1),(10.25,.66),(10.4,0),(D,0)],[(0,.03),(9.3,.55),(10.05,.44),(10.4,.06),(D,.06)],base)
  if side=='d':
   p['s05_empty_promise']=prop_path(PROMISE,[(0,-19),(14.2,-19),(15.2,-13),(16.3,-17),(18.3,-29),(D,-29)])
   base=json.loads(json.dumps(a['denis']));with_grip(a['denis'],'r',p['s05_empty_promise'],(.053,-.022,.013),[(0,0),(13.3,0),(14.2,.52),(15.2,1),(17.1,1),(18.3,.80),(19.5,0),(D,0)],[(0,.03),(15.2,.52),(17.1,.48),(19.5,.07),(D,.06)],base)
 return a,p

FOCUS={
 ('r2','d'):[(0,3.85,-.37,1.41,38),(2.6,4.25,-.438,1.14,43),(3.95,4.255,-.428,1.145,42),(5.25,4.116,-.310,1.197,43),(7.2,4.053,-.038,1.120,42),(8.8,4.29,-.453,1.081,46),(11.3,4.29,-.453,1.084,43),(14.2,4.18,.370,1.155,39),(17.1,3.98,.431,1.080,38),(19.5,3.813,.20,1.435,37),(D,3.63,.18,1.44,37)],
 ('r2','v'):[(0,3.81,.20,1.38,36),(2.6,4.27,-.326,1.14,37),(5.25,4.113,-.303,1.205,39),(7.8,4.20,.02,1.1,42),(9.3,4.245,.04,1.10,43),(10.6,4.20,.10,1.182,43),(12.4,4.18,.376,1.235,44),(15.2,4.30,.60,1.114,46),(17.1,3.98,.432,1.081,39),(19.5,3.82,.42,1.43,37),(D,3.75,.65,1.45,35)],
 ('r3','d'):[(0,3.85,-.37,1.41,38),(2.6,4.18,-.63,1.12,43),(4.60,4.200,-.534,1.162,42),(5.7,4.229,-.449,1.088,45),(8.8,4.203,-.134,1.098,42),(10.6,4.198,-.121,1.076,41),(13.3,4.19,-.287,1.087,39),(14.2,3.94,-.989,1.181,41),(15.2,3.90,-.972,1.245,42),(16.3,3.88,-1.025,1.266,44),(17.1,3.88,-1.015,1.228,43),(19.5,3.91,-.879,1.097,41),(D,3.63,.18,1.44,37)],
 ('r3','v'):[(0,3.81,.20,1.38,36),(2.6,4.29,-.27,1.08,38),(5.25,4.229,-.471,1.098,41),(6.7,4.28,-.045,1.087,43),(8.8,4.253,-.034,1.082,41),(9.3,4.262,-.040,1.092,43),(10.6,4.212,-.116,1.089,43),(13.3,4.255,-.450,1.105,37),(15.2,4.25,-.238,1.09,38),(17.1,4.18,-.120,1.10,37),(19.5,3.82,.42,1.43,37),(D,3.75,.65,1.45,35)]}
def optics(base,branch,side):
 rows=FOCUS[branch,side];orig=base['camera']
 out=[]
 for t in sorted({i/3 for i in range(67)}|{q[0] for q in rows}):
  p0=at(orig,t)
  if t==0 or t==D:out.append([t,*p0]);continue
  x,y,z,u,v,w,l=p0;uu,vv,ww,ll=at(rows,t)
  if branch=='r2' and side=='d':
   # Slight outward orbit keeps the witness's hands and then the untouched rail readable.
   dx=f([(0,0),(2.6,.02),(5.25,.04),(7.8,.03),(11.3,-.08),(14.2,-.18),(18.3,0),(D,0)],t)
   y+=f([(0,0),(2.6,.02),(4.6,.03),(7.8,.06),(11.3,.21),(16.3,.11),(D,0)],t);x+=dx
  if branch=='r3' and side=='d':
   # The empty personal promise is viewed over this seat's left side only.
   x+=f([(0,0),(12.4,0),(14.2,-.44),(16.3,-.62),(17.1,-.60),(19.5,-.31),(D,0)],t)
   y+=f([(0,0),(12.4,0),(14.2,-.40),(16.3,-.77),(17.1,-.71),(19.5,-.31),(D,0)],t)
  if branch=='r3' and side=='v':
   w=f([(0,0),(5.6,0),(7.8,1),(15.5,1),(19.9,0),(D,0)],t)
   bias=f([(0,0),(8.2,0),(9.3,.14),(10.45,.24),(11.3,.22),(11.8,.12),(12.4,0),(D,0)],t)
   cx,cy=4.08+bias,.44;x+=(cx-x)*w;y+=(cy-y)*w;z+=(1.92+bias*.25-z)*w
  out.append([t,x,y,z,uu,vv,ww,ll])
 return rr(out)
def build(root=ROOT,base=None):
 root=Path(root);base=Path(base or root);cat=load(base/'art/units/E05.json')['shots'];inc={}
 for branch in RID:
  for i,side in enumerate('dv'):
   orig=cat['E05.S05.P0'+str(i+1)];source=load(base/orig['clip']);dr=V+'e05_outro_'+('loan' if branch=='r2' else 'counter_'+side)+'.glb'
   if not (branch=='r2' and side=='v'):
    shell(branch,side).emit(root/dr);reseal(root/dr)
   copy=json.loads(json.dumps(source));a,p=enact(copy,branch,side);cam=optics(source,branch,side)
   n=RID[branch][i];cp=V+'clips/e05_r2_outro_p'+n+'.json';write(root/cp,dict(version=1,clock='shot',baked=True,duration=D,camera=cam,actors=a,props=p))
   inc['E05.S05.P'+n]={**orig,'dressing':{'model':dr},'clip':cp}
 merge(root,'E05',dict(schema=1,shots=inc),inc,replace=True)
if __name__=='__main__':
 import sys
 build(*sys.argv[1:])
