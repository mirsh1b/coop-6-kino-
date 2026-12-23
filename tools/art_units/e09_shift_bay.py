"""E09.S02 only: restore the printshop's real outer envelope, then dress the
production floor as a working bindery. All added geometry and surfaces are
original. No image, text, file or dialogue from either role is put in public art.
Coordinates are metres, Z-up. Build off the immutable, already shipped hall.
"""
from pathlib import Path
from math import sin,cos,pi,radians,sqrt
import argparse, json, os, struct
from io import BytesIO
import numpy as np
from PIL import Image,ImageFilter
from e03_court_model import Model,ROOT,align,js
from e07_key_return import combine_static
BASE='assets/visual/e09_printworks.glb'
SHELL='assets/visual/e09_printworks_return.glb'
OUT='assets/visual/e09_shift_bindery.glb'
ID={f'E09.S02{seat}.P{i:02}' for seat in ('D','V') for i in range(1,7)}
PREFIX='p52_s02_bay_'

def enamel_texture():
 # Repeating original cast/paint surface, irregular scuffed regions follow
 # the finer hammer tone; bare patches keep a quiet oxidised, not chrome, look.
 rng=np.random.default_rng(10832);n=448
 tile=lambda k:np.asarray(Image.fromarray(rng.integers(16,239,(k,k),dtype=np.uint8)).resize((n,n),Image.Resampling.BICUBIC),float)
 broad=tile(14);micro=tile(147);fleck=rng.normal(0,2.1,(n,n))
 ct=np.clip((45-broad)*.14+(98-micro)*.035,0,1)[:,:,None]
 tint=((broad-119)*.048+(micro-127)*.083+fleck)[:,:,None]
 rgb=np.array([69.,90.,83.])+tint
 rgb=rgb*(1-ct)+(np.array([107.,99.,82.])+tint*.8)*ct
 out=BytesIO();Image.fromarray(np.uint8(np.clip(rgb,0,255)),'RGB').save(out,format='JPEG',quality=86,optimize=True)
 return out.getvalue()

def stock():
 w=Model();w.maps['bay_enamel']=('image/jpeg',enamel_texture())
 mats=[('paint','ffffff',.68,.22,'bay_enamel'),('iron','394447',.67,.43,None),('rail','777f79',.45,.53,None),
  ('rubber','30393b',.86,.02,None),('wood','8d755a',.82,.03,None),('grain','a78f70',.81,.02,None),
  ('paper','cec5ac',.94,0,None),('page_back','aaa48f',.94,0,None),('stock_edge','968f79',.94,0,None),
  ('linen','9a9581',.92,0,None),('slate','586f72',.43,.22,None),('shine','9caeaa',.38,.22,None),
  ('slab','70746c',.84,.12,None),('practical','cad4c9',.44,.05,None),('rust','89755f',.87,.15,None)]
 for k,c,r,m,tex in mats:w.mat(PREFIX+k,c,r,m,tex)
 def B(n,m,p,s):w.box(PREFIX+n,PREFIX+m,p,s)
 def L(n,m,a,b,r,sides=8,r2=None):w.tube(PREFIX+n,PREFIX+m,a,b,r,sides,r2)
 def Q(n,m,a,b,c,d):w.quad(PREFIX+n,PREFIX+m,a,b,c,d)
 # Heavy drying rack in the gap between the distant storage bays. Trays
 # actually slope on rear pivots; both rails join the uprights and sheets
 # rest on their own wires instead of floating over a texture plane.
 n='drying_trolleys';xx=6.57;yy=.98
 for x in [xx-.35,xx+.35]:
  for y in [yy-.61,yy+.61]:
   L(n,'rubber',(x-.018,y,.072),(x+.018,y,.072),.064,12)
   B(n,'rail',(x,y,.158),(.07,.063,.11))
   B(n,'paint',(x,y,1.04),(.042,.049,1.73))
 for y in (yy-.61,yy+.61):
  for z in (.22,1.79):L(n,'rail',(xx-.35,y,z),(xx+.35,y,z),.017,8)
 for x in (xx-.35,xx+.35):
  for z in (.22,1.79):L(n,'paint',(x,yy-.61,z),(x,yy+.61,z),.022,8)
 for i in range(8):
  z=.31+i*.179;lift=.012+.014*(i%3)
  for y in (yy-.54,yy+.54):L(n,'iron',(xx-.31,y,z),(xx+.32,y,z+lift),.014,8)
  for x,dz in ((xx-.31,0),(xx+.32,lift)):L(n,'rail',(x,yy-.54,z+dz),(x,yy+.54,z+dz),.011,8)
  for j in range(6):
   y=yy-.462+j*.183;L(n,'rail',(xx-.30,y,z+.004),(xx+.315,y,z+.004+lift),.004,6)
  if i not in (1,5):
   # Slight lift toward the free outer corner; no text or printed private marks.
   for j in range(5):
    def p(k,side):
     u=k/5;x=xx-.285+.55*u;y=yy+side*(.425-.028*u)+(.014*(i%3-1))
     return (x,y,z+.013+lift*(x-xx+.31)/.63+.017*u*u*(1 if side==1 else .27))
    Q(n,'paper',p(j,-1),p(j+1,-1),p(j+1,1),p(j,1))
 # A separate high relief roller/inspection table in the other wall bay.
 # Bearing housings carry visible rollers with wide side drums, captive
 # paper bends around the roller rather than being a disconnected flat box.
 n='roller_frame';x=5.995;y=-.52
 for dx in (-.39,.39):
  for dy in (-.66,.66):
   B(n,'iron',(x+dx,y+dy,.063),(.166,.153,.11))
   B(n,'paint',(x+dx,y+dy,.471),(.087,.091,.72))
 for dy in (-.66,.66):
  B(n,'paint',(x,y+dy,.71),(.88,.095,.15))
 for dx in (-.39,.39):
  B(n,'paint',(x+dx,y,.73),(.073,1.39,.14))
  for dy in [-.27,.13,.43]:
   B(n,'iron',(x+dx,y+dy,.909),(.103,.163,.216))
 for j,dy in enumerate((-.27,.13,.43)):
  rad=(.123,.111,.075)[j]
  L(n,'rubber' if j==0 else 'rail',(x-.345,y+dy,.999),(x+.345,y+dy,.999),rad,24)
  for sign in (-1,1):L(n,'rail',(x+sign*.342,y+dy,.999),(x+sign*.45,y+dy,.999),.049,12)
 # Feed shelf and fine-grained surface lip.
 B(n,'wood',(x,y-.55,.947),(.795,.36,.056))
 B(n,'grain',(x,y-.735,.942),(.798,.018,.062))
 for i in range(5):
  ang0=pi*.05+i*.15;ang1=ang0+.15
  def edge(a,dx):return (x+dx,y-.27-.128*cos(a),.999+.128*sin(a))
  Q(n,'paper',edge(ang0,-.268),edge(ang0,.268),edge(ang1,.268),edge(ang1,-.268))
 Q(n,'paper',(x-.268,y-.66,.985),(x+.268,y-.66,.985),edge(pi*.05,.268),edge(pi*.05,-.268))
 # Motor belt covered by a convex polygon guard; the lifting loop and bolt
 # heads distinguish cast metal from the paper and the padded dose roller.
 L(n,'paint',(x-.42,y+.13,.93),(x-.51,y+.13,.93),.198,18)
 for j in range(5):
  a=j*2*pi/5;L(n,'rail',(x-.509,y+.13+.157*cos(a),.93+.157*sin(a)),(x-.527,y+.13+.157*cos(a),.93+.157*sin(a)),.016,6)
 # Lean paper cores beside the drying trolley, out of all performer paths.
 n='rollstand';x=6.46;y=2.50
 B(n,'wood',(x,y,.114),(.74,.52,.085))
 for dx in (-.275,0,.255):B(n,'wood',(x+dx,y,.049),(.103,.52,.082))
 for k,(dx,dy,h,r) in enumerate([(-.17,-.08,.88,.126),(.095,-.074,.75,.112),(-.012,.12,.91,.107)]):
  a=(x+dx,y+dy,.157);b=(x+dx,y+dy,.157+h)
  L(n,'linen' if k==1 else 'paper',a,b,r,22)
  L(n,'stock_edge',b,(b[0],b[1],b[2]+.004),r*.98,20)
  L(n,'iron',(b[0],b[1],b[2]+.004),(b[0],b[1],b[2]+.006),r*.21,14)
  L(n,'linen',(a[0],a[1],a[2]+h*.40),(a[0],a[1],a[2]+h*.40+.023),r+.004,20)
 # Raised clerestory, obscured panes, cast frames/reveals and real sills.
 # It sits only on the far (+X) facade, not across the cameras or bare sky.
 n='clerestory';wx=7.108
 for c in (-3.47,-1.06,1.39,3.54):
  B(n,'iron',(wx,c,3.21),(.13,1.65,.892));B(n,'slate',(wx-.083,c,3.21),(.026,1.51,.75))
  for yy in (c-.81,c,c+.81):B(n,'rail',(wx-.113,yy,3.21),(.056,.035,.905))
  for zz in (2.78,3.24,3.64):B(n,'rail',(wx-.113,c,zz),(.058,1.65,.039))
  B(n,'slab',(wx-.135,c,2.753),(.287,1.84,.087))
 for y in (-3.4,.4,3.4):
  L(n,'iron',(6.55,y,3.93),(7.10,y,3.5),.026,10)
  B(n,'iron',(6.76,y,3.94),(.71,.079,.095));B(n,'slate',(6.79,y,4.00),(.67,.53,.035))
  # Modest fluorescent diffuser, emissive only on this actual fixture.
  B(n,'practical',(6.67,y-.015,3.895),(.27,.29,.020))
 # The quiet booth has its own pitched cold roof, not a featureless open
 # sky through its back wall. Folded standing seams sit on the back/side
 # walls; the open clerestory over the front third keeps the existing
 # daylight. Steel straps bridge the actual difference in wall heights.
 n='booth_roof'
 def level(yy):return 2.82+(-1.23-yy)*.076
 for x in (3.25,4.14,5.04,5.78):
  L(n,'iron',(x,-4.41,level(-4.41)),(x,-1.23,level(-1.23)),.024,8)
  for yy in (-3.82,-2.63,-1.32):
   L(n,'rail',(x,yy,level(yy)-.018),(x,yy+.055,level(yy)-.082),.008,6)
 for yy in (-4.35,-3.15,-2.02,-1.23):
  B(n,'paint',(4.516,yy,level(yy)-.018),(2.65,.052,.061))
 for j in range(12):
  xa=3.205+j*.217;xb=xa+.215
  for a,b in [(-4.44,-3.21),(-3.21,-2.25)]:
   Q(n,'slate',(xa,a,level(a)+.008),(xb,a,level(a)+.008),(xb,b,level(b)+.008),(xa,b,level(b)+.008))
   Q(n,'rail',(xa,b,level(b)+.009),(xb,b,level(b)+.009),(xb,a,level(a)+.009),(xa,a,level(a)+.009))
   L(n,'iron',(xa,a,level(a)+.016),(xa,b,level(b)+.016),.009,6)
 # One shallow steel fascia/gutter hangs over the front mullion rather than
 # across anyone's face. Every part is non-informational scenery.
 L(n,'iron',(3.20,-1.21,2.77),(5.84,-1.21,2.77),.022,10)
 # Ink-stained heel marks are shallow physical repairs near the workshop
 # perimeter. Avoid paint floating on the middle slab or over actor feet.
 n='floor_utilities'
 # The original tiled slab ends at x=6.2; its extension is 19 mm lower.
 # A real bonded apron supports the four casters, pallet and all tool feet
 # at z=.008, rather than leaving them suspended at the old slab lip.
 B(n,'slab',(6.36,-.16,-.023),(1.72,10.05,.062))
 for yy in (-3.81,-.02,2.13):
  B(n,'rust',(6.36,yy,.0082),(1.68,.005,.001))
 for i,y in enumerate((-4.40,-1.40,2.97)):
  B(n,'iron',(6.51,y,.004),(1.04,.163,.009))
  for q in range(9):B(n,'rail',(6.05+q*.113,y,.010),(.024,.14,.006))
 from e09_bindery_finish import stock as finish_stock
 finish_stock(w)
 return w

def build(root,activate=False):
 root=Path(root);p=root/OUT;stock().emit(p);combine_static(p,root/SHELL)
 # Set just the three small diffuser panels' response; no real source/light
 # is introduced and the native daylight rig is not touched.
 raw=p.read_bytes();n=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+n]);bb=raw[28+n:]
 mat=next(x for x in g['materials'] if x['name']==PREFIX+'practical');mat['emissiveFactor']=[.19,.225,.195]
 # Reuse the embedded original cement texture already present in the
 # factory envelope for the apron/windowsills; no external or duplicate map.
 cement=next(x for x in g['materials'] if x['name']=='p52_old_cement')['pbrMetallicRoughness']
 apron=next(x for x in g['materials'] if x['name']==PREFIX+'slab')['pbrMetallicRoughness']
 apron['baseColorTexture']=dict(cement['baseColorTexture']);apron['baseColorFactor']=[.93,.94,.89,1]
 from e09_bindery_finish import finish
 bb=finish(g,bb,root)
 q=align(js(g),b' ');p.write_bytes(struct.pack('<III',0x46546c67,2,28+len(q)+len(bb))+struct.pack('<II',len(q),0x4e4f534a)+q+struct.pack('<II',len(bb),0x004e4942)+bb)
 if activate:
  p=root/'art/units/E09.json';d=json.loads(p.read_bytes())
  for k in ID:
   assert d['shots'][k]['model'] in (BASE,OUT)
   d['shots'][k]['model']=OUT
  tmp=p.with_suffix('.s02tmp');tmp.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n');os.replace(tmp,p)
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--root',type=Path,default=ROOT);a.add_argument('--activate',action='store_true');q=a.parse_args();build(q.root,q.activate)
