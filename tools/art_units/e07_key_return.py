"""E07.S05 0–16s. Original flat civic service tokens: two separate handoffs
using the same physical items, no usable real key profiles. Continues actual
E07.S04 body, feet, camera and the previous desk; no private record copied."""
from pathlib import Path
from math import sin,cos,pi,hypot,radians,degrees
import json,struct
from e03_court_model import Model,align,js
from e06_relief_square import ROOT,V,palettes,printed
from e02_street_reels import MODELS,rig,hand,tr,write
from e04_balance import bake
from e04_reels import at
from e06_relief_walk import bounded_linear
from merge_unit import write as merge

D=16;ts=sorted({i/8 for i in range(129)}|{7.2,8.15,9.3,10.15,10.7,11.3,12.05,13.2,14.4,15.2})
def combine_static(p,base):
 # A previous M3 dressing is shared furniture in the opening. Combine static
 # primitives in a single dressing slot, preserving mesh names/UVs exactly.
 def unpack(b):
  n=struct.unpack_from('<I',b,12)[0];return json.loads(b[20:20+n]),b[28+n:]
 g,b=unpack(base.read_bytes());j,d=unpack(p.read_bytes());assert not(g.get('skins') or j.get('skins') or j.get('animations'));bb=bytearray(b);off=len(bb);bb.extend(d)
 for a in j['bufferViews']:a['byteOffset']=a.get('byteOffset',0)+off
 for a in j['accessors']:a['bufferView']+=len(g['bufferViews'])
 for im in j.get('images',[]):im['bufferView']+=len(g['bufferViews'])
 for tx in j.get('textures',[]):tx['source']+=len(g.get('images',[]))
 for m in j['materials']:
  tx=m.get('pbrMetallicRoughness',{}).get('baseColorTexture');
  if tx:tx['index']+=len(g.get('textures',[]))
 for mesh in j['meshes']:
  for prim in mesh['primitives']:
   prim['attributes']={k:v+len(g['accessors']) for k,v in prim['attributes'].items()};prim['indices']+=len(g['accessors']);prim['material']+=len(g['materials'])
 for n in j['nodes']:n['mesh']+=len(g['meshes']);assert not n.get('children')
 g['scenes'][0]['nodes'].extend(i+len(g['nodes']) for i in j['scenes'][0]['nodes'])
 for k in ('nodes','meshes','materials','accessors','bufferViews','images','textures'):
  if j.get(k):g.setdefault(k,[]).extend(j[k])
 g['buffers'][0]['byteLength']=len(bb);raw=align(js(g),b' ');p.write_bytes(struct.pack('<III',0x46546c67,2,28+len(raw)+len(bb))+struct.pack('<II',len(raw),0x4e4f534a)+raw+struct.pack('<II',len(bb),0x004e4942)+bb)

def kit(s):
 m=palettes(Model());m.mat('brushed','9eab9e',.43,.57);m.mat('ochre','a29369',.65,.18);m.mat('ink','45534e',.94,0);m.mat('wax','938872',.79,.03)
 for i,c in enumerate(['d','v']):
  n='owner_key_'+c
  # The head is a thin lozenge around a hollow ring, plus a short featureless stem; visually distinct from the unit belt marker.
  for k in range(20):
   a=2*pi*k/20;b=2*pi*(k+1)/20;m.tube(n,'steel',(-.045+.023*cos(a),.018*sin(a),.003),(-.045+.023*cos(b),.018*sin(b),.003),.0038,8)
  m.box(n,'brushed',(0,0,.002),(.077,.021,.007));m.box(n,'ochre' if i==0 else 'enamel',(.041,0,.003),(.057,.041,.013))
  for j in range(1+i):m.box(n,'paper',(.035+j*.011,0,.011),(.005,.022,.0014))
  u='civic_fob_'+c;m.box(u,'leatherette' if 'leatherette' in m.mats else 'cloth',(0,0,0),(.066,.022,.098));m.box(u,'sill',(0,-.013,.018),(.041,.003,.026));m.tube(u,'rail',(0,0,.046),(0,0,.079),.006,9)
 # A-braced drying stand: perforated hooks carry the sign until the carrier actually lifts it off.
 n='return_stand'
 for x in [.75,1.31]:
  m.tube(n,'steel',(x,3.98,.02),(x,4.19,1.49),.021);m.tube(n,'steel',(x,4.45,.02),(x,4.18,1.47),.019);m.box(n,'rubber',(x,3.98,.029),(.084,.083,.045));m.box(n,'rubber',(x,4.45,.029),(.084,.083,.045))
 m.tube(n,'rail',(.70,4.18,1.38),(1.36,4.18,1.38),.020)
 n='wet_service_sign';m.box(n,'enamel',(0,0,0),(.545,.027,.384));m.box(n,'paper',(0,-.015,0),(.514,.005,.348));m.box(n,'oak',(0,.030,.169),(.51,.029,.035));m.box(n,'ink',(0,-.019,.031),(.270,.002,.013))
 for x in [-.233,.233]:
  m.tube(n,'steel',(x,.014,.132),(x,.044,.214),.008,10);m.box(n,'sill',(x,-.021,.151),(.015,.003,.015))
 for j in range(7):m.tube(n,'puddle',(-.195+j*.058,-.019,-.05+.012*(j%3)),(-.191+j*.058,-.020,-.112-.008*(j%2)),.002,6)
 # Only the issuing role's desk slip is legible; the west and east counters have different marks.
 n='desk_mark';cx=-2.72 if s=='d' else -.16;cy=5.34;z=.913
 m.box(n,'woodgrain' if 'woodgrain' in m.mats else 'oak',(cx,cy,z-.038),(.39,.267,.065))
 for j in [-1,1]:
  for k in [-1,1]:m.tube(n,'rail',(cx+.16*j,cy+.10*k,.03),(cx+.16*j,cy+.10*k,z-.047),.012,8)
 tit='Возврат: Д. Климов' if s=='d' else 'Возврат: В. Зорина';printed(m,'return_slip',[('МЕТКА  I' if s=='d' else 'МЕТКА  II',58,102),(tit,40,197)],(54,69,60),(218,212,190));m.quad(n,'return_slip',(cx-.136,cy-.092,z),(cx+.136,cy-.092,z),(cx+.136,cy+.092,z),(cx-.136,cy+.092,z),[(0,1),(1,1),(1,0),(0,0)])
 return m

def movements(old):
 routes={
 'denis':[(0,*old['actors']['denis']['root'][-1][1:]),(.6,-3.11,12.16,131),(1.3,-3.15,12.01,33),(2.3,-3.19,11.38,-8),(3,-3.49,10.91,-8),(4,-3.49,9.99,2),(5.4,-3.13,8.52,10),(7,-2.61,6.99,17),(8.2,-2.28,5.97,16),(9.3,-2.14,5.72,7),(11.3,-2.14,5.72,7),(13.2,-2.13,5.69,23),(14.6,-1.85,5.46,58),(16,-1.37,5.19,68)],
 'vera':[(0,*old['actors']['vera']['root'][-1][1:]),(.8,-2.40,12.48,129),(1.6,-2.20,12.24,17),(2.6,-2.03,11.35,3),(3.8,-2.01,10.39,3),(5.4,-2.03,8.76,3),(6.9,-1.86,7.26,19),(8.2,-1.23,6.35,56),(9.3,-.74,5.77,29),(11.8,-.72,5.76,9),(13.2,-.75,5.68,27),(14.6,-.62,5.46,58),(16,-.19,5.16,64)],
 'gleb':[(0,-2.11,4.75,168),(6,-2.12,4.76,171),(8.1,-2.13,4.87,177),(9.5,-2.13,5.03,177),(11.5,-2.13,5.03,177),(13,-2.20,4.86,-129),(16,-2.85,4.20,-57)],
 'porterc':[(0,-.69,4.95,-170),(6,-.73,4.96,-171),(9.3,-.73,5.08,-170),(11.8,-.73,5.08,-176),(13,-.78,4.93,-156),(16,-.91,4.17,-14)],
 'porterb':[(0,1.34,4.71,-15),(6,1.35,4.72,-9),(9.3,1.20,4.59,-21),(11.35,1.07,4.52,-8),(13.2,1.07,4.52,4),(14.6,2.25,4.58,-83),(16,3.05,4.49,-81)]}
 a={};p={};hs={};w=lambda r,h,t,v,frac:hs.setdefault((r,h),[]).append([t,*v,frac])
 for t in ts:
  for idx,(hero,who,h,hn,sg) in enumerate([('denis','gleb','r','l',-1),('vera','porterc','l','r',1)]):
   c='v' if idx else 'd';x,y,yaw=at(routes[hero],t);ang=radians(yaw);dx,dy=sg*cos(ang),sg*sin(ang);fx,fy=sin(ang),-cos(ang)
   px=x+.20*dx+.10*fx;py=y+.20*dy+.10*fy;p.setdefault('civic_fob_'+c,[]).append((t,px,py,.915,0,0,yaw))
   xc,yc,_=at(routes[who],t);touch=[(-.54 if idx else -2.30),5.40 if idx else 5.37,1.19]
   travel=at([(0,0),(7.2,0),(9.3,1),(11.3,1),(16,1)],t)[0];rf=at([(0,0),(10.7,0),(12.05,1),(16,1)],t)[0]
   x9,y9,_=at(routes[hero],9.3);anchor=touch if t>=9.3 else [touch[0]+x-x9,touch[1]+y-y9,touch[2]];tb=[px,py,.960];dest=[xc+sg*.195,yc+.13,1.14+.025*sin(t*.94)];q=[v+(g-v)*travel for v,g in zip(tb,anchor)];q=[v+(g-v)*rf for v,g in zip(q,dest)]
   p.setdefault('owner_key_'+c,[]).append((t,*q));w(hero,h,t,[q[0]-.052,q[1],q[2]+.007],at([(0,0),(6,0),(7.2,1),(10.7,1),(11.3,0),(16,0)],t)[0]);w(who,hn,t,[q[0]+.052,q[1],q[2]+.012],at([(0,0),(8.8,0),(10.15,1),(16,1)],t)[0])
  xx,yy,yw=at(routes['porterb'],t);aq=radians(yw);fr=at([(0,0),(11.35,0),(12,1),(16,1)],t)[0];pz=at([(0,1.224),(11.35,1.224),(12,1.31),(12.8,1.14),(16,1.07)],t)[0]
  sx=1.03+fr*(xx+.26*sin(aq)-1.03);sy=4.18+fr*(yy-.26*cos(aq)-4.18);p.setdefault('wet_service_sign',[]).append((t,sx,sy,pz,0,0,yw*fr))
  for sign,h in [(-1,'r'),(1,'l')]:w('porterb',h,t,[sx+sign*.206*cos(aq*fr)-.023*sin(aq*fr),sy+sign*.206*sin(aq*fr)+.023*cos(aq*fr),pz+.068],at([(0,0),(9.8,0),(11.25,1),(16,1)],t)[0])
 for r,track in routes.items():
  prev=old['actors'].get(r);start=prev['neck'][-1][1:] if prev and prev.get('neck') else (3,1,0)
  a[r]=rig(track,[(0,*start),(2,3,-4,0),(5,5,7,0),(7.2,10,-7,0),(9.3,18,4,0),(10.7,14,-3,0),(12.1,6,8,1),(14.4,4,7,0),(16,5,2,0)])
  for (role,h),q in hs.items():
   if role==r:hand(a[r],h,q,[[z[0],z[4]*.55] for z in q]);a[r]['hands'][h]['pad']='palm_locked'
  if r in ['denis','vera','gleb','porterc','porterb']:a[r]['drop']=[[0,0],[6,0],[8.6,-.072],[11,-.085],[13,-.07],[16,-.03]]
  feet={h:u[-1][1:] for h,u in prev['feet'].items()} if prev else None;bake(a[r],16,feet)
  if r in ('denis','vera'):
   # Dry elevated pavement is 6 cm above the garage slab. Inherit the previous two planted soles, then descend with the step at y≈8.
   a[r]['elevation']=[[0,prev.get('elevation',[[0,0]])[-1][1]],[1,.06],[5.3,.06],[6.3,0],[16,0]]
   for h,f in a[r]['feet'].items():
    first=f[0][1:];delta=at(a[r]['elevation'],0)[0];a[r]['feet'][h]=[[q[0],*q[1:3],q[3]+at(a[r]['elevation'],q[0])[0]*min(1,q[0]/.45)] for q in f];a[r]['feet'][h][0]=[0,*first]
  for h,tab in a[r]['feet'].items():a[r]['feet'][h]=bounded_linear(tab)
 p={n:tr(*v) for n,v in p.items()}
 for n in ('owner_key_d','owner_key_v'):p[n]['visible']=[[0,0],[7.075,0],[7.12,1],[16,1]]
 for n,z in old['props'].items():
  val={}
  for k,v in z.items():
   end=v[-1][1:];val[k]=[[0,*end],[16,*end]]
  p[n]=val
 return a,p
def lens(r,a,p,old):
 idx=r=='vera';other='v' if idx else 'd';lines=[(0,*old[4:]),(.8,-2.6,13.6,1.3,22),(1.6,-2.67,10.0,1.06,22),(3.0,-2.6,8.1,1.22,22),(5,-1.95,6.1,1.20,22),(7.2,-.74 if idx else -2.11,4.86,1.39,23),(8.3,-.75 if idx else -2.13,5.0,1.32,25),(9.3,-.54 if idx else -2.30,5.40 if idx else 5.37,1.20,26),(11.4,-.54 if idx else -2.30,5.40 if idx else 5.37,1.20,29),(12.6,-.60 if idx else -2.72,5.34,1.05 if idx else .913,24),(14.3,1.76,4.58,1.14,24),(16,2.80,4.47,1.16,24)]
 out=[]
 for t in sorted(set(ts)|{q[0] for q in lines}):
  if not t:out.append([0,*old[1:]]);continue
  x,y,_=at(a[r]['root'],t);tx,ty,tz,l=at(lines,t)
  if 9.3<=t<=11.35:tx,ty,tz=at(p['owner_key_'+other]['transform'],t)[:3]
  d=max(.001,hypot(tx-x,ty-y));z=(1.52 if idx else 1.59)+.007*sin(t*2.7);out.append([t,x+.16*(tx-x)/d,y+.16*(ty-y)/d,z,tx,ty,tz,l])
 return out
def create(root=ROOT):
 root=Path(root);gr={};back=root/(V+'e07_receipt_review.glb')
 for n,s,r,pn in [(1,'d','denis',7),(2,'v','vera',8)]:
  last=json.loads((root/(V+f'clips/e07_receipt_p{pn:02}.json')).read_bytes());a,p=movements(last);mod=V+f'e07_return_{s}.glb';kit(s).emit(root/mod);combine_static(root/mod,back)
  clip=V+f'clips/ce07s05p{n:02}.json';write(root/clip,dict(version=1,clock='shot',baked=True,duration=D,camera=lens(r,a,p,last['camera'][-1]),actors=a,props=p));gr[f'E07.S05.P{n:02}']=dict(set='courtyard',setup='measured',model=V+'e07_civic_link.glb',dressing={'model':mod},cast=[dict(role=q,model=V+MODELS[q]+'.glb') for q in a],clip=clip)
 merge(root,'E07',{'schema':1,'shots':gr},gr)
if __name__=='__main__':create()
