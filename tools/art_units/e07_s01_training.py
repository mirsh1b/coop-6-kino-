"""E07.S01 training: real public-route archive frames projected onto a technical classroom screen."""
from pathlib import Path
from math import sin,cos,pi,radians
import argparse,random,struct,json
from e09_print_set import model,painted,face,top
from e04_score import rows
from e04_balance import bake
from e04_final_tracks import xform
from e05_s04_transfer_open import stance,hands,write,ROOT,V,O
from merge_unit import write as merge
D,VV,G,T='denis','vera','gleb','timur'
CAST={D:1,VV:2,G:11,T:7}
def room(root):
 w=model()
 cols={'wood_face':('786c53',.76,0),'wall':('93998b',.89,0),'ceiling':('a5a89a',.91,0),'soundpanel':('4b514a',.93,0),'floor':('676960',.77,0),'clear_glass':('829895',.31,0),'screenback':('303935',.72,0),'screenblank':('6b726b',.91,0),'warmemit':('bb9b65',.38,0),'noble':('a29984',.61,0),'textile':('4f5c57',.92,0)}
 for n,(c,r,m) in cols.items():w.mat(n,c,r,m)
 n='lesson_architecture';B=lambda m,p,s:w.box(n,m,p,s)
 B('floor',(0,.30,-.064),(8.27,8.52,.126))
 for i in range(13):
  x=-3.90+.65*i
  for j in range(16):
   y=-3.8+.53*j;m='noble' if (i*37+j*19)%53==0 else 'floor'
   B(m,(x,y,-.022),(.647,.527,.044))
 for x in (-4.051,4.051):B('wall',(x,.3,1.56),(.22,8.42,3.12))
 B('wall',(0,4.44,1.55),(8.1,.22,3.1));B('wall',(0,-3.84,1.54),(8.1,.17,3.08));B('ceiling',(0,.20,3.08),(8.10,8.29,.17))
 for j in range(17):
  x=-3.83+j*.478;B('soundpanel',(x,4.28,.70),(.463,.059,1.4));B('darkmetal',(x,4.246,1.408),(.463,.074,.035));B('wood_face',(x,-3.71,.19),(.45,.042,.38))
 for x in (-3.937,3.937):
  B('darkmetal',(x,.28,.085),(.034,8.22,.133))
  for j in range(15):
   y=-3.48+j*.55
   if x>0 and (j in range(3,8)):continue
   B('soundpanel',(x,y,1.59),(.025,.513,1.47))
 # Daylight from a bank of frosted side windows, with one shade partly down.
 for y in (-1.79,-.67,.45):
  B('darkmetal',(3.92,y,1.84),(.051,1.041,1.44));B('window',(3.884,y,1.84),(.024,.976,1.373))
  for z in (1.34,2.1,2.54):B('steel',(3.85,y,z),(.066,1.049,.032))
  for yy in (y-.52,y+.52):B('steel',(3.865,yy,1.83),(.046,.032,1.44))
  B('wood_face',(3.796,y,1.099),(.262,1.185,.052))
 for j,y in enumerate((-2.08,.41,2.86)):
  for x in (-2.32,2.18):
   B('steel',(x,y,2.955),(1.54,.162,.076));B('warmemit',(x,y,2.912),(1.43,.123,.019))
 # Ceiling bracket and an actual separate projector assembly with dark vents and glass optic.
 x,y,z=0,-1.69,2.61;n='lesson_projector'
 w.tube(n,'darkmetal',(x,y,z+.08),(x,y,2.961),.035,12)
 w.box(n,'steel',(x,y,z),(.473,.298,.137))
 w.box(n,'darkmetal',(x,y-.151,z),(.452,.013,.121))
 for i in range(11):w.box(n,'darkmetal',(x-.197+i*.039,y+.143,z+.017),(.016,.017,.031))
 w.tube(n,'darkmetal',(x,y+.143,z),(x,y+.203,z),.072,26)
 w.tube(n,'warmemit',(x,y+.202,z),(x,y+.207,z),.052,25)
 w.tube(n,'rubber',(x-.11,y-.09,z+.056),(x-.11,y-.51,z+.317),.009,11)
 # Physical screen and luminous print surface. Clear blank shared model, no RGBA of either role inside.
 B=lambda m,p,s:w.box('lesson_screen_case',m,p,s)
 B('screenback',(0,4.154,1.962),(3.634,.112,2.189))
 B('darkmetal',(0,4.092,3.025),(3.743,.117,.090));B('darkmetal',(0,4.085,.915),(3.620,.054,.083))
 face(w,'lesson_screen','screenblank',0,4.077,1.970,3.528,2.205)
 # The thin scattering volume has physically separated envelope sections. Projection is not a painted line on walls.
 for i in range(8):
  a=i*2*pi/8;b=(i+1)*2*pi/8
  p=lambda t,u:(t*1.72*cos(u)+.045*(1-t)*cos(u),-1.482+5.539*t,2.61-.64*t+(1.03*t+.035*(1-t))*sin(u))
  w.quad('e07_projector_haze','clear_glass',p(0,a),p(1,a),p(1,b),p(0,b))
 # Solid worktables, practical cable race, stools, rolled civilian records. Actors remain off the furniture.
 for k,(x,y) in enumerate([(-1.20,1.68),(1.14,1.62),(-2.04,-.20),(2.09,-.23)]):
  n='lesson_table'+str(k)
  w.box(n,'wood_face',(x,y,.923),(1.61,.62,.045));w.box(n,'steel',(x,y,.883),(1.58,.59,.041))
  for dx in (-.72,.72):
   for dy in (-.254,.254):w.box(n,'darkmetal',(x+dx,y+dy,.436),(.047,.048,.870))
  for yy in (y-.85,y+.86):
   w.box(n,'textile',(x,yy,.449),(.458,.435,.048));w.box(n,'textile',(x,yy-.20,.719),(.452,.050,.340))
   for dx in (-.184,.184):
    for dy in (-.17,.17):w.tube(n,'steel',(x+dx,yy+dy,.019),(x+dx*.92,yy+dy*.90,.44),.016,9)
   for dx in (-.189,.189):w.tube(n,'darkmetal',(x+dx,yy-.193,.43),(x+dx,yy-.20,.88),.017,10)
 for k,x in enumerate((-3.44,3.44)):
  w.box('lesson_tall_cabinet','steel',(x,3.83,1.04),(.724,.584,2.08));w.box('lesson_tall_cabinet','darkmetal',(x,3.527,1.039),(.007,.012,2.035))
  for d in (-.067,.067):w.tube('lesson_tall_cabinet','darkmetal',(x+d,3.52,1.02),(x+d,3.52,1.20),.012,8)
 painted(w,'lesson_notice',[('УЧЕБНЫЙ ЗАЛ',39),('Учебный сеанс • 01',24)],('b4b4a1','4b5957'),(432,124));face(w,'lesson_noticeplate','lesson_notice',-2.74,4.23,2.54,.92,.266)
 n='lesson_sealed_folder';w.box(n,'ink',(0,0,.007),(.30,.21,.014));w.box(n,'paper',(0,.012,.014),(.285,.18,.015))
 for j in range(8):w.box(n,'type',(0,-.045+j*.012,.022),(.229-j%3*.032,.002,.001))
 n='lesson_notebook';w.box(n,'darkmetal',(0,0,0),(.217,.147,.009));w.box(n,'paper',(0,.005,.006),(.203,.132,.007))
 for j in range(9):w.box(n,'ink',(-.02,-.051+j*.012,.01),(.155,.0011,.001))
 w.tube('lesson_pencil','ochre',(0,-.086,0),(0,.073,0),.005,6);w.tube('lesson_pencil','type',(0,.071,0),(0,.082,0),.0025,7)
 n='lesson_glance';w.box(n,'steel',(0,0,0),(.077,.141,.007));w.box(n,'darkmetal',(0,0,.006),(.073,.135,.007))
 filename=root/(V+'e07_training.glb');w.emit(filename)
 raw=filename.read_bytes();l,=struct.unpack_from('<I',raw,12);doc=json.loads(raw[20:20+l]);bd=raw[20+l:]
 for m in doc['materials']:
  if m['name']=='clear_glass':m['alphaMode']='BLEND';m['doubleSided']=True;m['pbrMetallicRoughness']['baseColorFactor'][-1]=.055
 d=json.dumps(doc,separators=(',',':')).encode();d+=b' '*((-len(d))%4);filename.write_bytes(struct.pack('<IIIII',0x46546c67,2,len(d)+len(bd)+20,len(d),0x4e4f534a)+d+bd)
def motion():
 a={};p={}
 paths={D:[(0,-1.65,.53,174),(1.4,-1.65,.53,171),(3.70,-1.64,.52,134),(5,-1.68,.64,94),(7.7,-1.65,.88,57),(9.65,-1.47,1.015,54),(12.4,-1.48,1.024,66)],
 VV:[(0,1.20,.514,-170),(1.4,1.20,.514,-170),(3.88,1.21,.57,-115),(5.5,1.19,.67,-76),(7.72,.95,.81,-66),(9.72,.83,1.05,-61),(12.4,.84,1.15,-47)],
 G:[(0,-.70,2.73,173),(1.4,-.70,2.73,173),(3.12,-.70,2.74,148),(4.86,-.66,2.64,74),(6.13,-.54,2.39,12),(8.61,-.35,2.13,-33),(10.33,-.275,2.05,-32),(12.4,-.269,2.04,-35)],
 T:[(0,.29,2.79,174),(1.40,.29,2.79,172),(2.93,.31,2.82,-172),(4.15,.45,2.83,-144),(6.81,.49,2.69,-31),(8.54,.43,2.42,-20),(10.61,.49,2.30,-21),(12.4,.53,2.20,-18)]}
 # Easing must never wrap through the crew: V keeps continuous negative yaw, T unfolds from +172 toward +342.
 for role in (D,VV,G,T):
  w=paths[role]
  for j in range(1,len(w)):
   row=w[j];w[j]=(*row[:-1],w[j-1][-1]+((row[-1]-w[j-1][-1]+180)%360)-180)
 angles={D:[(0,-6,5,0),(1.4,7,0,-1),(4.4,14,-3,1),(7.6,4,-14,0),(10,16,6,1),(12.4,8,-3,0)],VV:[(0,-3,-5,1),(1.4,3,-4,0),(4.35,1,5,1),(7.6,13,-13,0),(10.65,18,8,2),(12.4,10,-8,-1)],G:[(0,-9,4,0),(1.4,5,11,0),(3.35,22,12,1),(5.9,14,-21,0),(8.63,9,13,0),(12.4,7,-4,-1)],T:[(0,-7,-4,0),(1.4,-3,9,1),(3.25,5,7,-1),(6.1,7,-4,1),(8.65,9,-14,0),(10.2,17,5,1),(12.4,5,12,0)]}
 for r,k in paths.items():
  a[r]=stance(r,k,angles[r],[(0,1,0,0),(1.4,4,0,1),(4.48,2,-3,0),(9.65,8,1,-1),(12.4,2,0,0)],[(0,0),(1.4,-.007),(4.13,-.001),(8.9,-.028),(12.4,0)])
  a[r].pop('costume',None)
  bake(a[r],12.4)
 # Timur's hand physically breaks a small portion of the moving beam; goes back to a steady note.
 hands(a[T],'r',[(0,.48,3.10,1.56,.93,.12),(.42,.49,3.15,1.63,1,.13),(.98,.52,3.25,1.66,1,.16),(1.4,.51,3.17,1.65,1,.13),(2.04,.49,3.13,1.55,.81,.19),(3.3,.58,3.04,1.38,.55,.16),(4.77,.67,2.92,1.144,.45,.12),(6.2,.69,2.64,.998,.41,.13),(8.02,.52,2.28,1.076,.52,.13),(10.42,.70,2.05,1.022,.70,.27),(12.4,.73,1.98,1.049,.75,.30)])
 hands(a[G],'l',[(0,-.83,2.92,1.032,.22,.11),(1.4,-.83,2.92,1.041,.24,.14),(3.25,-.60,2.63,1.41,.84,.15),(5.7,-.53,2.46,1.27,.64,.14),(8.0,-.39,2.04,1.102,.42,.12),(10.18,-.34,1.82,.991,.64,.15),(12.4,-.33,1.815,1.008,.71,.18)])
 hands(a[VV],'r',[(0,1.36,.63,1.03,.22,.13),(1.44,1.34,.66,1.036,.26,.11),(4.4,1.19,.82,1.144,.47,.12),(7.61,.91,1.19,1.128,.72,.15),(9.2,.83,1.43,.976,.99,.14),(10.6,.781,1.452,.972,1,.23),(12.4,.781,1.452,.972,1,.23)])
 hands(a[D],'l',[(0,-1.77,.67,1.02,.15,.13),(1.4,-1.77,.67,1.034,.23,.14),(3.74,-1.798,.72,1.170,.47,.17),(6.12,-1.69,.99,1.094,.38,.16),(8.64,-1.36,1.12,1.06,.53,.18),(11.3,-1.34,1.33,.977,.89,.23),(12.4,-1.29,1.36,.973,.89,.18)])
 p['lesson_sealed_folder']=xform(O,(0,.92,1.496,.952,0,0,8),(12.4,.92,1.496,.952,0,0,8))
 p['lesson_notebook']=xform(O,(0,-1.23,1.46,.952,0,0,-7),(12.4,-1.23,1.46,.952,0,0,-7))
 p['lesson_pencil']=xform(O,(0,-1.02,1.51,.955,0,0,19),(12.4,-1.02,1.51,.955,0,0,19))
 p['lesson_glance']=xform(O,(0,1.23,1.82,.956,0,0,-7),(12.4,1.23,1.82,.956,0,0,-7))
 return a,p
def sub(tr,w,lo,hi):
 from e04_reels import at
 if not tr:return tr
 a=[0,*at(tr,lo)];b=[round(hi-lo,6),*at(tr,hi)]
 if w=='linear':
  def q(t):
   for k,k2 in zip(tr,tr[1:]):
    if k[0]<=t<=k2[0]:
     u=(t-k[0])/(k2[0]-k[0]);return [round(x+(y-x)*u,6) for x,y in zip(k[1:],k2[1:])]
   return at(tr,t)
  a=[0,*q(lo)];b=[round(hi-lo,6),*q(hi)]
 return [a,*[[round(t-lo,6),*k] for t,*k in tr if lo<t<hi],b]
def take(a,p,lo,hi,camera):
 out={}
 for r,m in a.items():
  d={n:sub(v,'linear' if n=='drop' else 'smooth',lo,hi) for n,v in m.items() if isinstance(v,list)}
  d['feet']={s:sub(v,'linear',lo,hi) for s,v in m['feet'].items()}
  d['hands']={s:{**h,**{n:sub(h[n],'linear',lo,hi) for n in ('keys','grip')}} for s,h in m['hands'].items()}
  out[r]=d
 return {'version':1,'clock':'shot','baked':True,'duration':round(hi-lo,6),'actors':out,'props':{n:{k:sub(v,'smooth',lo,hi) for k,v in m.items()} for n,m in p.items()},'camera':camera}
def training(root=ROOT,activate=False):
 root=Path(root);room(root);a,p=motion();g={}
 cams=[
 rows((0,-.86,.48,1.62,.015,4.077,1.97,27),(.45,-.81,.50,1.64,.055,4.077,1.98,27),(1.40,-.76,.58,1.67,.10,4.077,1.96,27)),
 rows((0,-.76,.58,1.67,.10,4.077,1.96,27),(.68,-1.04,.91,1.69,.04,3.24,1.70,34),(2,-2.62,1.01,1.68,-.08,2.7,1.53,42),(3.98,-2.83,.21,1.65,-.29,2.27,1.44,41),(6.01,-2.58,-.38,1.61,-.65,1.64,1.13,39),(7.65,-2.43,.11,1.56,-.88,1.13,1.13,38),(9.42,-2.45,.42,1.66,-.81,1.41,1.24,39),(11,-2.78,.78,1.74,-.55,1.70,1.2,41)),
 rows((0,1.94,1.95,1.62,.26,3.57,1.79,41),(1.24,2.00,1.73,1.66,-.10,2.60,1.60,39),(3.57,2.83,.77,1.58,-.05,2.63,1.44,40),(6.24,2.32,.078,1.61,.35,1.56,1.21,39),(7.74,2.32,.29,1.70,.879,1.52,1.04,41),(9.52,2.49,.62,1.76,.85,1.48,1.10,41),(11,2.73,.94,1.79,.65,1.59,1.21,39))]
 for i,n in enumerate((30,15,16)):
  sid=f'E07.S01.P{n}';fp=V+f'clips/e07_training_{n}.json'
  from e07_training_clearance import protect
  write(root/fp,protect(take(a,p,0 if i==0 else 1.4,1.4 if i==0 else 12.4,cams[i])))
  def plates(variants,roles):
   return [{'node':'lesson_screen','photo':V+f'portraits/e07_archive_{v.lower()}_{r[0]}.webp','visibility':r,'when':{'eq':['flag.opening.publicClip',v]}} for v in variants for r in roles]
  row={'set':'e07_training','setup':'measured','model':V+'e07_training.glb','cast':[{'role':r,'model':V+f'actor{k:02}.glb'} for r,k in CAST.items()],'clip':fp}
  if i==0:
   # The live classroom performance is continuous. Only the projected historical photograph changes.
   for offset,v in enumerate('ABCD'):
    g[f'E07.S01.P{30+offset}']={**row,'portraits':plates(v,(D,VV)),'variantOnly':True,'performances':{v:{}}}
   continue
  row['portraits']=plates('ABCD',(D,) if i==1 else (VV,))
  g[sid]=row
 if activate:merge(root,'E07',{'schema':1,'shots':g},list(g),replace=True)
 return g
if __name__=='__main__':
 arg=argparse.ArgumentParser();arg.add_argument('--root',type=Path,default=ROOT);arg.add_argument('--activate',action='store_true');q=arg.parse_args();training(q.root,q.activate)
