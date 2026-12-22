"""Real work-bay perimeter and texture source for E09.S06 only.

The center action, original printworks foundation, authored takes and role
dressing are unmodified. All newly placed objects are outside the four
sightline lanes. Source textures are original deterministic procedural art;
the positive-referenced urban image is direction, never sampled.
"""
from io import BytesIO
from pathlib import Path
import argparse, json, random
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from e03_court_model import Model, ROOT
from e07_key_return import combine_static

BASE='assets/visual/e09_printworks.glb'
OUT='assets/visual/e09_printworks_return.glb'
PREF='E09.S06.P'
# Clear interior min/max, Blender XYZ metres. Camera/action fits within this.
ROOM=(-9.20,7.28,-6.27,5.87,-.019,4.45)
NODE='p52_return_perimeter'

def emit_jpeg(rgb):
 buf=BytesIO();Image.fromarray(np.uint8(np.clip(rgb,0,255)),'RGB').save(buf,'JPEG',quality=90,subsampling=0,optimize=True)
 return buf.getvalue()

def material_tile(kind, rgb, seed, size=768):
 # UV scale is .83 tile / metre in Model.Surface: material structure is
 # deliberately broad enough to survive a wide camera without sparkling.
 rng=np.random.default_rng(seed);r=rng.normal(size=(size,size)).astype('f')
 def octave(n):
  a=gaussian_filter(r,n,mode='wrap');return a/max(a.std(),.001)
 a=octave(46);b=octave(13);d=octave(2)
 axis=(np.arange(size)+.5)/size;v,u=np.meshgrid(axis,axis,indexing='ij')
 grain=3.0*a+2.55*b+2.1*d+1.25*r
 if kind=='plaster':
  # Mineral grime gathers under irregularly damp strips and patch repairs;
  # no regular comb and no high-contrast baked photograph shadows.
  runoff=gaussian_filter(r,(58,2.4),mode='wrap');runoff/=max(runoff.std(),.001)
  grain+=2.6*np.maximum(-.6,runoff)*(0.58+.42*np.cos(2*np.pi*v)) + 1.65*b
 elif kind=='cement':
  grain+=2.2*np.where(d>1.3,d-1.3,0)-2.4*np.maximum(-a,0)
 elif kind=='brick':
  row=np.floor(v*4);by=np.mod(v*4,1);bx=np.mod(u*5+.5*np.mod(row,2),1)
  mortar=(np.minimum(by,1-by)<.045)|(np.minimum(bx,1-bx)<.034)
  grain+=np.where(mortar,32,4.0*np.sin(2.07*row+3.99*np.floor(u*5)))
 elif kind=='metal':
  grain+=1.3*np.sin(2*np.pi*u*110)+2.5*d
 return np.array(rgb,dtype='f')[None,None,:]+grain[:,:,None]*np.array([1.,.98,.91])

def hall():
 w=Model();r=random.Random(921609);n=NODE
 materials={
  'p52_worn_plaster':('plaster',(149,143,128),917,.91),
  'p52_old_cement':('cement',(116,117,111),919,.89),
  'p52_service_brick':('brick',(127,104,89),923,.86),
  'p52_roller_steel':('metal',(109,111,102),929,.77),
 }
 for name,(pattern,color,seed,rough) in materials.items():
  w.maps[name]=('image/jpeg',emit_jpeg(material_tile(pattern,color,seed)))
  w.mat(name,'ffffff',rough,0,name)
 for name,c,rgh,met in [
  ('p52_angle_iron','535851',.76,.17),('p52_niche','353b3a',.91,0),
  ('p52_darkglass','4c6267',.49,.14),('p52_veneer','817465',.79,0),
  ('p52_kraft','938276',.94,0),('p52_wrap','a5a18e',.87,0)]:
  w.mat(name,c,rgh,met)
 floor='p52_old_cement';pl='p52_worn_plaster';brick='p52_service_brick'
 metal='p52_roller_steel';st='p52_angle_iron';dark='p52_niche'
 wood='p52_veneer';glass='p52_darkglass';carton='p52_kraft';wrap='p52_wrap'
 box=lambda m,p,s:w.box(n,m,p,s)
 tube=lambda m,a,b,d:w.tube(n,m,a,b,d,8)
 x0,x1,y0,y1,z0,z1=ROOM;xc=(x0+x1)/2;yc=(y0+y1)/2;sw=x1-x0;sd=y1-y0
 # Backing is a real sealed foundation, clear of the original finished slab.
 # Full faces behind recesses avoid looking out of boundary through a reveal.
 box(floor,(xc,yc,z0-.071),(sw+.40,sd+.40,.142))
 # Keep the existing daylight and corrugated canopy. The active cameras
 # never leave the useful open-top frustum toward a world edge.
 for y in (y0-.12,y1+.12):box(pl,(xc,y,2.225),(sw+.44,.240,4.490))
 for x in (x0-.12,x1+.12):box(pl,(x,yc,2.225),(.240,sd+.44,4.490))
 # Taller service band; repeated bays split the old front into near/mid/far.
 for y,s in ((y0,1),(y1,-1)):
  box(brick,(xc,y+s*.037,.32),(sw,.074,.64))
  box(floor,(xc,y+s*.071,.66),(sw,.106,.065))
  for x in (-7.75,-4.50,-.80,2.63,6.18):
   box(floor,(x,y+s*.12,2.27),(.29,.240,4.54))
   box(st,(x,y+s*.244,3.54),(.57,.038,.091))
 for x,s in ((x0,1),(x1,-1)):
  box(brick,(x+s*.037,yc,.32),(.074,sd,.64))
  box(floor,(x+s*.071,yc,.66),(.106,sd,.065))
  for y in (-4.65,-1.69,1.08,4.25):
   box(floor,(x+s*.12,y,2.27),(.240,.25,4.54))
 # Far loading door: deep set liner, worn rolling slats, lintel and foot track.
 for x,width in ((-3.10,2.35),(4.55,2.15)):
  y=y0+.045;box(dark,(x,y,1.30),(width+.27,.075,2.64))
  box(metal,(x,y+.05,1.30),(width,.064,2.58))
  for j in range(18):
   z=.15+j*.133;box(st,(x,y+.085,z),(width,.017,.013))
  for k in (-1,1):
   box(floor,(x+k*(width/2+.065),y+.110,1.31),(.16,.29,2.63))
  box(floor,(x,y+.102,2.63),(width+.31,.34,.207))
  box(st,(x,y+.135,.074),(width+.19,.12,.061))
  box(wood,(x+.44,y+.093,1.06),(.17,.032,.072))
 # Actual laid-in workshop windows, not floating gradients. The opaque rear
 # glazing is recessed behind contrasting frames/sills and catches light.
 for x,z in ((-6.14,2.43),(1.04,2.63)):
  y=y0+.058;box(dark,(x,y,z),(1.40,.066,1.11))
  box(glass,(x,y+.049,z),(1.27,.048,1.02))
  for dx in (-.68,0,.68):box(st,(x+dx,y+.089,z),(.047,.046,1.113))
  for dz in (-.54,-.05,.54):box(st,(x,y+.089,z+dz),(1.40,.052,.045))
  box(wood,(x,y+.132,z-.59),(1.48,.29,.12))
 # Full eastern side wall behind the nearer cast: shallow shelving and work
 # stores are outside x>6.26. Neutral stacks have no story-bearing marks.
 for center in (-4.30,-.65,3.94):
  xx=x1-.41
  for x in (xx-.30,xx+.28):
   for y in (center-.80,center+.80):
    box(st,(x,y,1.07),(.045,.044,2.14))
  for z in (.14,.65,1.15,1.68,2.12):
   box(wood,(xx,center,z),(.67,1.69,.060))
  for j in range(7):
   z=(.16,.68,1.19,1.71)[j%4]+.08
   y=center+(-.46 if j%2==0 else .44)+r.uniform(-.075,.075)
   box(carton if j%3 else wrap,(xx+r.uniform(-.075,.03),y,z),(.43+r.uniform(.02,.09),.35+r.uniform(.01,.13),.17))
   box(wrap,(xx-.252,y,z+.04),(.010,.102,.018))
 # Rough pipes, base conduits and bundled stock carry depth without cluttering
 # the action. The box silhouettes are all past the positive-Y old front wall.
 for x in (-5.85,-.16,4.82):
  for i in range(3):
   box(wood,(x,4.82,.06+i*.095),(1.23,.69,.067))
  for j in range(3):
   box(carton if j%2 else wrap,(x+(j-1)*.31,4.83,.40),(.29,.64,.235))
 for y,sg in ((y0,1),(y1,-1)):
  for z in (3.47,3.62):
   tube(metal,(x0+.19,y+sg*.19,z),(x1-.19,y+sg*.19,z),.030)
   for x in (-7.4,-3.5,.51,4.65,6.44):
    box(st,(x,y+sg*.18,z),(.059,.102,.088))
 for x in (-6.5,-2.36,2.21,6.50):
  box(st,(x,y0+.64,4.29),(.173,1.28,.26))
  box(metal,(x,y0+.64,4.14),(.27,1.28,.058))
 return w

def activate(root):
 p=Path(root)/'art/units/E09.json';d=json.loads(p.read_bytes())
 allowed={f'{PREF}{i:02}' for i in range(1,21)}
 assert {k for k in d['shots'] if k.startswith(PREF)}==allowed
 for k in allowed:
  s=d['shots'][k];assert s['model'] in (BASE,OUT)
  s['model']=OUT
 p.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n')

def build(root, enable=False):
 root=Path(root);path=root/OUT
 hall().emit(path);combine_static(path,root/BASE)
 if enable:activate(root)

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=ROOT);p.add_argument('--activate',action='store_true');a=p.parse_args()
 build(a.root,a.activate)
