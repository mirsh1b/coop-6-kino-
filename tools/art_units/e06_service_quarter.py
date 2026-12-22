"""Neutral reverse sides of the maintained bus station: a repair hall, neighborhood avenue,
and an elevated regional rail right-of-way. All first-party metric solids; no backdrop wall,
sky-cap, prop on a camera, lights, cast, or variant-specific content in this shared model.

The original assets and E06.S02.P90 remain individually reproducible. Other cuts use
this expanded location built on that approved public foreground and southern sightline.
"""
import argparse
from io import BytesIO
from math import hypot, sin, cos, pi
import json
from pathlib import Path
from random import Random
from PIL import Image, ImageDraw
from e03_court_model import Model
from e06_observer_yard import extend

ROOT=Path(__file__).resolve().parents[2]
PREFIX='assets/visual/'
BASE=PREFIX+'e06_shelter.glb'
ANCHOR=PREFIX+'e06_s02_transfer_context.glb'
OUT=PREFIX+'e06_shelter_district.glb'
# Explicit production locations only; a new scene must be reviewed before it joins.
EXPECTED={sc+'.P'+p for sc,n in {'E06.S01':'01 02 03 04 05 06 90 91','E06.S02':'01 02 03 04 05 06 07 08 09 10',
    'E06.S03':'01 02 03 04 05 06 07 08 09 10 90','E06.S04':'01 02 03 04 05 06 07 08','E06.S05':'04 05'}.items() for p in n.split()}

def grain(name,rgb):
 rng=Random({'brick':1922,'soil':1972,'road':5622}[name]);w,h=256,192
 pixels=bytes(max(0,min(255,c+rng.randrange(-6,7))) for _ in range(w*h) for c in rgb)
 im=Image.frombytes('RGB',(w,h),pixels);p=ImageDraw.Draw(im)
 if name=='brick':
  for y in range(0,h,12):
   p.line((0,y,w,y),fill=(156,144,131));p.line((0,y+1,w,y+1),fill=(117,103,91))
   for x in range(-18+(y//12%2)*18,w,36):p.line((x,y+1,x,y+12),fill=(151,142,127))
 if name=='road':
  for _ in range(66):
   x,y=rng.randrange(w),rng.randrange(h);p.line((x,y,x+rng.randrange(1,7),y+1),fill=(139,141,137))
 b=BytesIO();im.save(b,format='JPEG',optimize=True,quality=82);return 'image/jpeg',b.getvalue()

def district():
 m=Model();m.maps.update(brick=grain('brick',(167,151,134)),soil=grain('soil',(156,161,150)),road=grain('road',(151,152,146)))
 for name,col,rough,metal,tex in [('road','afb2af',.74,.01,'road'),('paving','b7b7ac',.80,0,None),('verge','94a08d',.94,0,'soil'),('ballast','92938b',.89,.01,None),
    ('rail','8c9290',.76,.18,None),('brick','c0aba0',.87,0,'brick'),('mortar','b3ada2',.89,0,None),('aluminum','8f9e9a',.54,.35,None),('pane','738688',.36,.24,None),('door','829990',.68,.22,None),('rim','6c7977',.66,.25,None),('ochre','c4b598',.82,0,None),('leaf','829783',.91,0,None)]:m.mat('dq_'+name,col,rough,metal,tex)
 def B(gr,mat,pos,d):m.box('s6b_'+gr,'dq_'+mat,pos,d)
 def Q(gr,mat,*pts):m.quad('s6b_'+gr,'dq_'+mat,*pts)
 def T(gr,mat,a,b,r,n=6,r2=None):m.tube('s6b_'+gr,'dq_'+mat,a,b,r,n,r2)
 def slab(gr,mat,x0,x1,y0,y1,top):B(gr,mat,((x0+x1)/2,(y0+y1)/2,top-.12),(x1-x0,y1-y0,.24))
 # The long road is aligned to the already visible transit entrance; the pavement
 # steps down at the two workshop entrances. No decal or prop occupies the set.
 slab('surface','verge',-98,-15.48,-12.99,76,-.069)
 slab('surface','verge',-15.48,15.46,14.98,76,-.069)
 slab('surface','verge',15.46,85,44.98,76,-.069)
 slab('surface','verge',-98,-47.98,-83,-12.96,-.069)
 slab('surface','road',-25.93,-19.05,-33,34,-.024)
 slab('surface','road',-47.98,-25.90,-25,-19,-.026)
 slab('surface','road',-41,42,19.05,25.15,-.024)
 slab('surface','paving',-27.41,-25.96,-17.2,17,.018)
 slab('surface','paving',-19.02,-17.46,-18.96,17,.018)
 slab('surface','paving',-39,39,25.16,26.86,.02)
 for lo,hi in [(-18.5,-11),(-5,1.4),(7.7,16.9)]:slab('surface','mortar',-26.09,-25.95,lo,hi,.074)
 for x in (-7.9,-6.8,-5.7,-4.6,-3.5,-2.4):slab('surface','ochre',x,x+.39,19.42,24.72,-.016)
 for y in (-15,-7,1,9,16):slab('surface','mortar',-22.56,-22.46,y,y+2.60,-.017)
 # Main repair hall: each bay has a ribbed door/setback, transom and threshold.
 def workshop(cx,cy,w,d,n,height):
  B('repair_hall','brick',(cx,cy,height/2),(w,d,height));face=cx+w/2
  B('repair_hall','rim',(cx,cy,height+.10),(w+.40,d+.37,.24))
  for side in (-1,1):
   B('repair_hall','mortar',(cx,cy+side*(d/2+.033),.34),(w+.08,.09,.68))
  for i in range(n):
   y=cy+d*((i+.5)/n-.5);bay=min(4.0,d/n-.65);dh=3.68
   B('repair_hall','rim',(face+.035,y,dh/2),(.09,bay+.21,dh+.12))
   B('repair_hall','door',(face+.097,y,dh/2),(.055,bay,dh))
   for j in range(1,12):B('repair_hall','aluminum',(face+.137,y,dh*j/12),(.025,bay-.13,.018))
   for j in (-1,0,1):B('repair_hall','pane',(face+.142,y+j*bay*.259,2.52),(.028,bay*.188,.30))
   B('repair_hall','paving',(face+.76,y,-.002),(1.54,bay+.16,.088))
   B('repair_hall','rim',(face+.14,y,4.21),(.25,.87,.116))
  for j in (-1,1):
   y=cy+j*d*.27;B('repair_hall','pane',(cx, y,height+.40),(w*.42,.63,.54));B('repair_hall','aluminum',(cx,y,height+.70),(w*.42+.25,.79,.07))
 workshop(-35.6,-.3,12,23.5,4,4.85)
 workshop(-44.4,-32.6,12.7,18.3,3,4.42)
 # North side: a two-story depot office and modest neighboring blocks.
 # Windows have pronounced reveals, a continuous gutter, and one public entrance.
 def block(cx,cy,w,d,stories,mat):
  h=stories*2.83+.28;face=cy-d/2
  B('office_blocks',mat,(cx,cy,h/2),(w,d,h));B('office_blocks','rim',(cx,cy,h+.12),(w+.35,d+.31,.24))
  B('office_blocks','mortar',(cx,face-.027,.27),(w+.02,.11,.54));n=max(2,round(w/3.15));
  for j in range(stories):
   for i in range(n):
    x=cx+w*((i+.5)/n-.5);z=1.89+2.83*j
    if i==n//2 and j==0:
     B('office_blocks','door',(x,face-.077,1.09),(1.22,.13,2.18));B('office_blocks','pane',(x,face-.152,1.45),(.89,.035,.87));B('office_blocks','rim',(x,face-.40,2.49),(2.14,.91,.095));continue
    B('office_blocks','rim',(x,face-.052,z),(1.42,.09,1.26));B('office_blocks','pane',(x,face-.108,z),(1.29,.032,1.12));B('office_blocks','mortar',(x,face-.173,z-.67),(1.59,.239,.062))
  for x in (cx-w*.45,cx+w*.43):T('office_blocks','aluminum',(x,face-.16,.19),(x,face-.16,h-.09),.052)
 block(-20.4,34.4,18,10,2,'mortar');block(5.3,35.8,19.2,12.4,2,'brick');block(29.3,43.2,14.1,10.6,2,'ochre');block(54.5,.4,10.1,11.4,2,'mortar');block(-46.2,22.9,11.5,9.3,2,'brick')
 # Leave the east service alley open at grade. A smaller power-services annex
 # one block behind it is the real far-side termination, not a plate in the lane.
 slab('surface','verge',64.96,80,-25.1,14.2,-.057)
 block(70.8,-10.4,9.3,18.3,2,'mortar')
 for y in (-15.3,-11.2,-7.1):
  B('office_blocks','rim',(66.09,y,1.76),(.12,1.52,1.72))
  for n in range(8):B('office_blocks','aluminum',(65.997,y,.99+n*.211),(.081,1.40,.061))
 # A continuous, bent raised right-of-way, not a line of vertical panels.
 # Side slopes are 2.2–3.1 horizontal metres per vertical metre. The crest
 # carries a ballast shoulder and paired rails; its irregular profile lets
 # genuine open sky and office roofs remain visible between the trees.
 spine=[(-92,-76,4.70),(-76,-62,4.87),(-65,-42,5.04),(-58,-20,5.18),(-53,2,5.26),(-45,20,5.12),(-33,37,5.0),(-17,48,4.84),(2,55,4.78),(21,59,4.68),(43,60,4.60),(64,56,4.52),(84,51,4.44)]
 ribbons=[]
 for i,(x,y,z) in enumerate(spine):
  p=spine[max(0,i-1)];n=spine[min(len(spine)-1,i+1)];dx,dy=n[0]-p[0],n[1]-p[1];l=hypot(dx,dy);u,v=-dy/l,dx/l
  ribbons.append([(x+w*u,y+w*v,top)for w,top in [(-16.1,-.078),(-3.3,z-.22),(-1.65,z),(-.74,z+.08),(-.68,z+.08),(.68,z+.08),(.74,z+.08),(1.65,z),(3.3,z-.22),(14.6,-.078)]])
 for a,b in zip(ribbons,ribbons[1:]):
  for i,mat in enumerate(['verge','ballast','ballast','rail','ballast','rail','ballast','ballast','verge']):Q('railway',mat,a[i],b[i],b[i+1],a[i+1])
 # Small groves form a windbreak along the raised right-of-way, rather than
 # randomly placed cut-outs. Crowns are tapered solids and share draw calls.
 for x,y,h in [(-52,-34,5.1),(-50,-29,5.8),(-44.7,8,4.0),(-40.3,13.7,3.8),(-35,23,4.6),(-31,26.4,5.3),(14.1,46,5.7),(19.8,47,5.1),(26,48.8,4.8),(56,44.5,4.9)]:
  T('windbreak','rim',(x,y,-.02),(x+.11,y,h*.64),.14,7,.073)
  for dx,dy,dz,r in [(-.62,.12,.58,1.1),(.72,.18,.65,1.15),(.05,-.21,.78,1.35)]:T('windbreak','leaf',(x+dx,y+dy,h*dz-.30),(x+dx*.6,y+dy,h*dz+1.32),r,7,r*.30)
 return m

def mount(root):
 p=root/'art/units/E06.json';a=json.loads(p.read_bytes());rows=a['shots'];selected={k for k,v in rows.items()if v.get('model') in (BASE,OUT)}
 if selected!=EXPECTED or not (root/OUT).is_file() or any(rows[k].get('set') not in ('relief','courtyard')for k in EXPECTED):raise ValueError('unexpected E06 location set or unreviewed new shot')
 for k in sorted(EXPECTED):rows[k]['model']=OUT
 p.write_text(json.dumps(a,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n')

def build(root):
 class Buffer:
  def write_bytes(self,data):self.data=data
 b=Buffer();district().emit(b);(root/OUT).write_bytes(extend((root/ANCHOR).read_bytes(),b.data))
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=ROOT);g=p.add_mutually_exclusive_group();g.add_argument('--mount',action='store_true');g.add_argument('--mount-only',action='store_true');a=p.parse_args()
 if not a.mount_only:build(a.root)
 if a.mount or a.mount_only:mount(a.root)
