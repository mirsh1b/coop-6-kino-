"""Procedural, original civilian rain shelter: two doors, a paper sign and two parked city buses. No real locations or people. Deterministic GLB, no outside assets."""
from pathlib import Path
from io import BytesIO
from math import sin,cos,pi
import random
from PIL import Image,ImageDraw,ImageFont
from e03_court_model import Model,ROOT
V='assets/visual/'
def printed(m,n,lines,fg=(53,68,66),bg=(220,215,193),size=(768,320)):
 w,h=size;im=Image.new('RGB',size,bg);d=ImageDraw.Draw(im);rng=random.Random(sum(n.encode()));
 for i in range(1200):
  x,y=rng.randrange(w),rng.randrange(h);s=rng.randrange(-7,8);d.point((x,y),fill=tuple(max(0,min(255,a+s)) for a in bg))
 d.rectangle((12,12,w-13,h-13),outline=tuple((a+b)//2 for a,b in zip(fg,bg)),width=3)
 for txt,k,y in lines:
  ft=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf',k);d.text((w/2,y),txt,font=ft,anchor='mm',fill=fg)
 b=BytesIO();im.save(b,'JPEG',quality=84);m.maps[n]=('image/jpeg',b.getvalue());m.mat(n,'ffffff',.86,0,n)
def sign(m,node,mat,x,y,z,w,h):
 m.quad(node,mat,(x-w/2,y,z-h/2),(x+w/2,y,z-h/2),(x+w/2,y,z+h/2),(x-w/2,y,z+h/2),[(0,1),(1,1),(1,0),(0,0)])
def palettes(m):
 for n,h,r,k in [('wet','646e70',.30,.09),('seal','4d5b5e',.40,.11),('puddle','82908f',.21,.20),('sill','a9ada4',.55,.18),('tile','b0b7ad',.88,0),('mortar','848c86',.91,0),('enamel','55736d',.48,.29),('skinblue','407a94',.43,.30),('skincream','b7aea0',.46,.21),('steel','99a5a1',.37,.64),('black','3c484a',.61,.14),('rubber','374143',.91,0),('glass','71878a',.22,.42),('seat','718486',.90,0),('oak','aa9376',.81,0),('paper','d4cbb5',.89,0),('amber','c8ae78',.44,.15),('red','895f57',.56,.12),('cloth','526b68',.91,0),('seams','9eab9a',.85,0),('rail','7d928e',.71,.21)]:m.mat(n,h,r,k)
 return m

def bus(m,n,x,y,length,tone,flipped):
 # Local X runs the length of the parked bus; the near side has real inset windows and double folding doors.
 L=length;flip=-1 if flipped else 1
 def box(mat,xx,yy,zz,dx,dy,dz):m.box(n,mat,(x+xx*flip,y+yy,zz),(dx,dy,dz))
 def tube(mat,a,b,r,N):m.tube(n,mat,(x+a[0]*flip,y+a[1],a[2]),(x+b[0]*flip,y+b[1],b[2]),r,N)
 box('black',0,0,.62,L-.38,1.66,.35);box(tone,0,0,1.08,L,1.78,.78);box(tone,0,0,2.61,L,1.78,.21);box('sill',0,0,2.76,L-.16,1.70,.085)
 for s in (-1,1):
  yy=.883*s;box('rubber',0,yy,1.48,L,.027,.059);box('black',0,yy,2.45,L,.034,.052)
  for i in range(6):
   xx=-L*.5+.29+(L-.59)*i/6;ww=(L-.70)/6;box('glass',xx+ww/2,yy-.018*s,1.98,ww-.05,.024,.91);box(tone,xx,yy,1.97,.057,.089,1.00);box('steel',xx+ww/2,yy+.018*s,2.20,ww-.05,.020,.025)
  for xx in (-L*.32,L*.32):
   for mat,r,off in [('rubber',.455,.01),('black',.276,.033),('steel',.193,.040)]:tube(mat,(xx,yy-.040*s,.478),(xx,yy+off*s,.478),r,32 if r>.3 else 22)
   for k in range(8):
    a=k*pi/4;tube('black',(xx+.106*cos(a),yy+.036*s,.478+.106*sin(a)),(xx+.106*cos(a),yy+.045*s,.478+.106*sin(a)),.013,8)
 for e in (-1,1):
  xx=L*.5*e;box('black',xx,0,.69,.07,1.65,.105);box('rubber',xx,0,1.98,.058,1.67,.96);box('glass',xx+e*.036,0,1.99,.018,1.53,.81);box('sill',xx+e*.047,0,2.20,.010,.030,.41)
  for s in (-1,1):box('amber' if e<0 else 'red',xx+e*.042,s*.66,1.07,.024,.207,.079)
 for xx in (-L*.40,L*.17):
  box('black',xx,-.915,1.47,.74,.05,1.71)
  for k in (-1,1):
   px=xx+k*.177;box(tone,px,-.946,1.45,.335,.027,1.62);box('glass',px,-.964,1.75,.261,.017,.89);box('rubber',px,-.966,.98,.249,.018,.43);box('amber',px,-.980,2.17,.085,.011,.023)
 # Roof vent slats, body inspection flap, side reflectors and windscreen wipers; civic transport, no insignia.
 box('sill',-.20,0,2.87,.86,.51,.12)
 for k in range(9):box('black',-.55+k*.079,0,2.935,.035,.40,.012)
 for xx in (-L*.41,-L*.15,L*.10,L*.42):box('amber',xx,-.907,.802,.091,.012,.032)
 for i in range(11):box('black',L*.405,-.910,.911+.025*i,.47,.008,.009)
 for off in (-.43,.33):tube('black',(-L*.5-.056,off,1.59),(-L*.5-.059,off-.26,1.91),.010,8)

def square():
 m=palettes(Model());n='shelter_civic';B=lambda mat,pos,size:m.box(n,mat,pos,size);T=lambda mat,a,b,r:m.tube(n,mat,a,b,r,10)
 B('wet',(0,1,-.114),(31,28,.228));rand=random.Random(631)
 for k in range(190):
  x=rand.uniform(-11,11);y=rand.uniform(-7,6);z=.002;rx=rand.uniform(.024,.23);ry=rand.uniform(.014,.080);m.quad(n,'puddle',(x-rx,y,z),(x-.16*rx,y-ry,z),(x+rx,y+.09*ry,z),(x+.19*rx,y+ry,z))
 for x in range(-14,15,3):B('seal',(x,.6,.003),(.010,25,.003))
 for y in range(-11,14,3):B('seal',(0,y,.003),(29,.011,.003))
 # Actual building, two separated passable portals. Their openings are empty, not painted false doors.
 for lo,hi in [(-12,-4.36),(-2.70,2.64),(4.30,12)]:
  B('tile',((lo+hi)/2,6.70,1.75),(hi-lo,.36,3.5));B('sill',((lo+hi)/2,6.49,.165),(hi-lo,.13,.33))
  k=lo+.65
  while k<hi-.4:
   B('mortar',(k,6.516,1.82),(.007,.009,3.27));k+=.70
 for x in (-3.53,3.47):
  for xx in (x-.843,x+.843):B('enamel',(xx,6.37,1.38),(.071,.23,2.76));B('steel',(xx,6.24,1.02),(.040,.02,.17))
  B('enamel',(x,6.38,2.75),(1.72,.22,.094));B('black',(x,7.53,1.33),(1.62,.08,2.65));B('oak',(x,7.47,.49),(1.18,.06,.12));
  B('enamel',(x,5.94,2.90),(2.62,1.16,.11));T('steel',(x-1.10,6.49,2.27),(x-1.10,5.50,2.845),.018);T('steel',(x+1.10,6.49,2.27),(x+1.10,5.50,2.845),.018)
 for i in range(9):
  x=-10.8+i*2.7;B('enamel',(x,6.487,3.29),(1.87,.045,.36));B('glass',(x,6.456,3.29),(1.76,.024,.285));B('steel',(x,6.439,3.29),(.032,.016,.29));
 for x in (-10.95,10.45):T('steel',(x,6.47,.13),(x,6.47,3.5),.05)
 printed(m,'shelter_sign',[('ПУНКТ ПОМОЩИ',69,122),('ВХОД',47,225)]);sign(m,n,'shelter_sign',.06,6.498,2.31,1.72,.65)
 # Host table and two steel legs, with rubber ferrules; a narrow central slot holds a closed folio.
 B('oak',(0,.05,.875),(.90,.60,.038));
 for x in (-.37,.37):
  for y in (-.20,.30):B('steel',(x,y,.427),(.038,.038,.852));B('rubber',(x,y,.015),(.065,.065,.03))
 for i in range(5):B('sill',(-.34+.09*i,.278,.899),(.045,.018,.009))
 bus(m,'shelter_blue_bus',-5.73,3.42,5.24,'skinblue',False);bus(m,'shelter_cream_bus',6.77,4.78,5.72,'skincream',True)
 # Three separate rails keep the empty umbrellas upright; no hand is hidden inside a moving canopy.
 for i,x in enumerate((1.24,2.14,3.04)):
  y=1.43+.20*i;B('black',(x,y,.029),(.38,.37,.056));T('steel',(x,y,.042),(x,y,.52),.035)
 return m


def showers(m):
 rng=random.Random(63113);m.mat('drizzle','9ca9a8',.29,.19)
 for i in range(3):
  n='shelter_drizzle_'+str(i+1)
  for k in range(86):
   x,y,z=rng.uniform(-7.3,7.3),rng.uniform(.8,5.1),rng.uniform(.52,3.2);h=rng.uniform(.028,.070);w=rng.uniform(.0015,.0029);m.quad(n,'drizzle',(x,y,z),(x+w,y,z),(x+w-.21*h,y,z+h),(x-.21*h,y,z+h))
def drizzle(start,dur):
 from e02_street_reels import tr
 ret={}
 for i in range(3):
  cyc=.72+.027*i;phase=.19*i;events={0,dur};n=0
  while n*cyc-phase<start+dur+cyc:
   t=n*cyc-phase-start
   for dt in (0,.001,cyc-.013,cyc-.012):
    if 0<t+dt<dur:events.add(round(t+dt,5))
   n+=1
  rows=[];vis=[]
  for t in sorted(events):
   v=(t+start+phase)%cyc
   if v>cyc-.00001 or v<.00001:v=0
   rows.append([t,.095*v/cyc,0,-.52*v/cyc]);vis.append([t,int(.0008<=v<cyc-.0124)])
  ret['shelter_drizzle_'+str(i+1)]={**tr(*rows),'visible':vis}
 return ret
def canopies(w):
 for n,mat in enumerate(('cloth','umbrella_blue','umbrella_sand')):
  x=(1.24,2.14,3.04)[n];y=1.43+.20*n;h=1.93+.055*n;o='shelter_canopy_'+str(n+1);post='shelter_posts';w.mat('umbrella_blue','456779',.86,0);w.mat('umbrella_sand','9b8e76',.88,0);w.tube(post,'steel',(x,y,.04),(x,y,h+.044),.012,10);w.tube(post,'rubber',(x,y,.64),(x,y,.78),.025,10);w.tube(post,'black',(x,y,h+.018),(x,y,h+.056),.018,12)
  def pt(j,r):
   a=j*2*pi/20.;return (x+r*cos(a),y+r*sin(a),h-.33*r-.32*r*r-(.040 if j%2 else 0)*(r/.432)**2)
  for j in range(20):
   for ra,rb in [(0,.12),(.12,.27),(.27,.432)]:
    a,b,c,d=pt(j,ra),pt(j,rb),pt(j+1,rb),pt(j+1,ra)
    if ra==0:w.mesh[o][mat].face([a,b,c]);w.mesh[o][mat].face([a,c,b]);
    else:w.quad(o,mat,a,b,c,d);w.quad(o,mat,d,c,b,a)
   if j%2==0:
    for ra,rb in [(.022,.20),(.20,.428)]:
     a,b=pt(j,ra),pt(j,rb);w.tube(o,'steel',(a[0],a[1],a[2]-.008),(b[0],b[1],b[2]-.008),.0025,7)
    a,b=pt(j,.10),pt(j,.40);w.tube(o,'seams',(a[0],a[1],a[2]+.002),(b[0],b[1],b[2]+.002),.0014,6)
  w.tube('shelter_runner_'+str(n+1),'rubber',(0,0,-.041),(0,0,.041),.026,12);w.tube('shelter_runner_'+str(n+1),'steel',(0,0,.030),(0,0,.044),.030,12)
  w.tube(o,'enamel',(x,y,h+.005),(x,y,h+.024),.024,14)

def shelter(root=ROOT):
 # Sewn vertex topology is invariant. Radius increases while the hem lifts relative to the real fixed crown.
 import numpy as np,json,struct
 from e03_court_model import js,align
 p=Path(root)/V/'e06_shelter.glb';m=square();canopies(m);showers(m);m.emit(p);d=p.read_bytes();L=struct.unpack_from('<I',d,12)[0];g=json.loads(d[20:20+L]);b=bytearray(d[28+L:]);
 def append(a,bounds):
  a=a.astype('<f4');raw=align(a.tobytes());g['bufferViews'].append(dict(buffer=0,byteOffset=len(b),byteLength=len(raw),target=34962));b.extend(raw);info=dict(bufferView=len(g['bufferViews'])-1,componentType=5126,count=len(a),type='VEC3');
  if bounds:info.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist());
  g['accessors'].append(info);return len(g['accessors'])-1
 for n in range(3):
  x,y=(1.24,2.14,3.04)[n],1.43+.20*n;mesh=next(z for z in g['meshes'] if z['name']=='shelter_canopy_'+str(n+1));mesh.update(weights=[0.0],extras={'targetNames':['spread']})
  for prim in mesh['primitives']:
   idx=prim['attributes']['POSITION'];a=g['accessors'][idx];start=g['bufferViews'][a['bufferView']]['byteOffset'];pts=np.frombuffer(b,dtype='<f4',count=a['count']*3,offset=start).reshape(-1,3).copy();rad=np.hypot(pts[:,0]-x,pts[:,2]+y);closed=pts.copy();closed[:,0]=x+.105*(pts[:,0]-x);closed[:,2]=-y+.105*(pts[:,2]+y);closed[:,1]=pts[:,1]-.74*rad;delta=pts-closed;b[start:start+closed.nbytes]=closed.astype('<f4').tobytes();a.update(min=closed.min(axis=0).tolist(),max=closed.max(axis=0).tolist());
   ni=g['accessors'][prim['attributes']['NORMAL']];ns=g['bufferViews'][ni['bufferView']]['byteOffset'];normal=np.frombuffer(b,'<f4',count=ni['count']*3,offset=ns).reshape(-1,3).copy();rr=np.maximum(rad,1e-8);nc=normal.copy();nc[:,0]=(normal[:,0]+.74*(pts[:,0]-x)/rr*normal[:,1])/.105;nc[:,2]=(normal[:,2]+.74*(pts[:,2]+y)/rr*normal[:,1])/.105;nc/=np.maximum(1e-8,np.linalg.norm(nc,axis=1))[:,None];b[ns:ns+nc.nbytes]=nc.astype('<f4').tobytes();ni.update(min=nc.min(axis=0).tolist(),max=nc.max(axis=0).tolist());prim['targets']=[{'POSITION':append(delta,True),'NORMAL':append(normal-nc,False)}]
 g['buffers'][0]['byteLength']=len(b);j=align(js(g),b' ');p.write_bytes(struct.pack('<III',0x46546c67,2,28+len(j)+len(b))+struct.pack('<II',len(j),0x4e4f534a)+j+struct.pack('<II',len(b),0x004e4942)+b)

if __name__=='__main__':shelter()
