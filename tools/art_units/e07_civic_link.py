"""One original municipal garage and two public walkways, used across E07.S02/S03.
Blender coordinates in metres, origin at the painted garage bay. No third-party art."""
from pathlib import Path
import math,random,io
from PIL import Image,ImageDraw
from e03_court_model import Model,ROOT
V='assets/visual/'
GARAGE=(-5,5,-7,5); MOUTH_Y=5.; WALK_X=(-2.72,2.72); WALK_Y=(8.,16.)
BOARD=(2.55,10.4,1.10); PLATFORM=(-2.9,13.8,.11); LAMP=(-1.91,.56,1.33); JOURNAL=(2.93,2.71,1.10)
def image(m,key,im,quality=88):
 d=io.BytesIO();im.save(d,'JPEG',quality=quality,optimize=True);m.maps[key]=('image/jpeg',d.getvalue())
def surface(m,n,lo,hi,seed,narrow):
 rng=random.Random(seed);sz=512
 # Two bands of texture: concrete inclusions on the surface, and larger abrasion stains.
 coarse=Image.new('L',(16,16));coarse.putdata([rng.randrange(256) for _ in range(256)]);coarse=coarse.resize((sz,sz),Image.Resampling.BICUBIC)
 medium=Image.new('L',(64,64));medium.putdata([rng.randrange(256) for _ in range(4096)]);medium=medium.resize((sz,sz),Image.Resampling.BILINEAR)
 broad=coarse.tobytes();mid=medium.tobytes();raw=bytes(max(0,min(255,round(lo[k]+(hi[k]-lo[k])*(.50+(a-127)/620+(b-127)/1080)+rng.randrange(-narrow,narrow+1)))) for a,b in zip(broad,mid) for k in range(3));im=Image.frombytes('RGB',(sz,sz),raw)
 d=ImageDraw.Draw(im)
 for j in range(170):
  x,y=rng.randint(0,511),rng.randint(0,511);r=(2,2,3,7,9)[j%5];q=tuple(max(0,c-rng.randint(5,20)) for c in im.getpixel((x,y)));d.line((x,y,x+r,y+r/4),fill=q,width=1)
 image(m,n,im);return n
def civic(*, surround=True):
 m=Model();pal=[('struct','babcaa',.86,0,('concrete',(82,80,70),(171,158,138),52,7)),('paving','a8aaa4',.51,.06,('wetcrete',(55,61,57),(126,124,111),302,5)),('road','a0a092',.47,.05,('asphalt',(38,45,43),(83,92,86),722,10)),('paint','c7ba8a',.91,0,None),('white','cbc8ad',.82,0,None),('porcelain','a9ada2',.72,0,None),('seam','454d47',.86,0,None),('dry','afa999',.86,0,None),('damp','737f7d',.25,.21,None),('sill','838678',.45,.22,None),('rail','64706d',.51,.40,None),('steel','a3a595',.49,.53,None),('ivory','c6ba96',.83,0,None),('slate','57625e',.70,0,None),('window','8da8a0',.29,.35,None),('dark','272f2c',.68,0,None),('tape','8a5a43',.80,0,None),('amber','cfb787',.53,0,None),('paper','bcb59f',.75,0,None),('pine','898174',.91,0,None)]
 for k,c,r,z,src in pal:m.mat(k,c,r,z,surface(m,*src) if src else None)
 b=m.box;q=m.quad;t=m.tube
 n='set_e07_garage'
 b(n,'paving',(0,-.96,-.13),(10.2,12.1,.26));b(n,'paving',(0,-10.0,-.12),(14,6,.24));b(n,'road',(0,11,-.135),(8.2,12.0,.27))
 b(n,'struct',(-5.01,-.98,1.72),(.32,12.2,3.44));b(n,'struct',(5.01,-.98,1.72),(.32,12.2,3.44))
 b(n,'struct',(0,-1.,3.43),(10.2,12.2,.35))
 for z in (.18,1.06,2.80):
  for x in (-4.835,4.835):b(n,'seam',(x,-1.,z),(.015,12,.019))
 for x in (-4.15,4.15):
  b(n,'struct',(x,5.08,1.72),(1.8,.31,3.44));b(n,'slate',(x,4.89,.34),(1.8,.022,.67))
  b(n,'struct',(x,-7.03,1.72),(1.80,.31,3.44));b(n,'slate',(x,-6.84,.34),(1.8,.022,.67))
 for y in (-7.03,5.08):b(n,'struct',(0,y,3.05),(6.75,.31,.81))
 for y in (-5.85,-2.36,1.15,4.58):
  b(n,'struct',(0,y,3.12),(9.68,.22,.33))
  for x in (-4.63,4.63):b(n,'struct',(x,y,1.62),(.39,.51,3.24))
 for y in (-5.75,-1.30,3.27):
  for x in (-2.32,2.32):
   b('garage_luminaires','dark',(x,y,2.94),(1.76,.18,.085));b('garage_luminaires','ivory',(x,y,2.88),(1.61,.12,.028))
 for y in (-6.5,-4.9,-3.3,-1.7,-.1,1.5,3.1,4.7):
  for side in (-1,1):
   x=side*1.67;b(n,'paint',(x,y,.002),(.065,1.14,.004));b(n,'seam',(side*4.38,y,.002),(.018,1.59,.004))
 # Long glossy patches are uneven actual geometry over the subdued floor; not bloom over the whole scene.
 rng=random.Random(826)
 for i in range(33):
  x=rng.uniform(-4.4,4.4);y=rng.uniform(-6.3,4.85);w=rng.uniform(.09,.56);h=w*rng.uniform(.19,.62)
  def p(k):
   a=math.pi*2*k/8;return (x+w*math.cos(a)*(1+.16*math.cos(k*11+i)),y+h*math.sin(a),.0025)
  for z in range(8):m.mesh['garage_wet']['damp'].face([(x,y,.0025),p(z),p(z+1)])
 # A hand-work bench, physically independent caged tungsten lamp and paper/photo on the horizontal top.
 n='set_e07_counter';x,y=LAMP[:2]
 b(n,'slate',(x,y,1.025),(1.38,.57,.07));b(n,'sill',(x,y,1.064),(1.40,.58,.035))
 for dx in (-.60,.60):
  for dy in (-.23,.23):b(n,'rail',(x+dx,y+dy,.51),(.065,.065,1.02))
 b(n,'dark',(x-.46,y+.20,1.087),(.21,.16,.03));t(n,'rail',(x-.46,y+.20,1.102),(x-.43,y+.20,1.54),.019,12)
 t(n,'rail',(x-.43,y+.20,1.54),(x-.22,y+.07,1.49),.021,12);t(n,'dark',(x-.22,y+.07,1.49),(x-.157,y+.01,1.39),.057,18,.090)
 t(n,'ivory',(x-.157,y+.01,1.39),(x-.148,y+.004,1.379),.068,20)
 # Shared civil journal stationary under a window. Narrow panes are framed; no private data assets are part of the location.
 x,y,z=JOURNAL
 b(n,'dry',(x,y,.57),(1.19,.79,1.15));b(n,'paper',(x,y-.02,1.170),(.43,.39,.042));b(n,'pine',(x,y,1.144),(1.3,.84,.065))
 for i in range(9):b(n,'sill',(x-.10+(i%2)*.24,y-.175+i*.043,1.193),(.133,.006,.003))
 for xx in (x-.60,x+.60):
  for yy in (y-.4,y+.4):b(n,'steel',(xx,yy,1.56),(.048,.048,.83))
 for yy in (y-.40,y+.40):
  b(n,'steel',(x,yy,1.96),(1.25,.049,.048));b(n,'steel',(x,yy,1.42),(1.25,.034,.029))
 # Coordinated doors and two levels of the onward municipal walk.
 n='set_e07_viaduct';b(n,'struct',(0,12.60,3.73),(10.8,9.3,.40))
 for x in (-4.93,4.93):
  b(n,'struct',(x,12.65,1.78),(.48,9.41,3.55));b(n,'slate',(x*.962,12.64,.52),(.028,9.4,.99))
 for y in (8,11.02,14.04,17.1):
  b(n,'struct',(0,y,3.40),(10.4,.36,.33))
  for x in (-4.33,4.33):
   b(n,'struct',(x,y,1.64),(.55,.54,3.29));b(n,'seam',(x,y,.28),(.59,.57,.55))
 for x in (-2.72,2.72):
  b(n,'dry',(x,12.65,-.01),(2.15,9.26,.14));b(n,'sill',(x-math.copysign(1.015,x),12.65,.043),(.12,9.23,.12))
  for i in range(17):
   y=8.08+.54*i;b(n,'seam',(x,y,.061),(2.10,.011,.005))
   for j in (-1,0,1):b(n,'seam',(x+j*.546,y+.27,.061),(.012,.525,.005))
  for k in range(10):
   y=8.41+.84*k;t(n,'rail',(x-math.copysign(.992,x),y,.085),(x-math.copysign(.992,x),y,1.05),.024,9)
  for z in (.55,1.06):t(n,'rail',(x-math.copysign(.992,x),8.40,z),(x-math.copysign(.992,x),16.01,z),.024,12)
 for y in (8.35,12.15,16.0):
  for x in (-3.05,3.05):b('viaduct_luminaires','dark',(x,y,3.4),(.77,.21,.08));b('viaduct_luminaires','ivory',(x,y,3.343),(.69,.17,.022))
 x,y,z=BOARD;m.mat('walnut','696b5e',.73,0);b('e07_public_sign_base','walnut',(x,y,.535),(.06,.06,1.02))
 x,y,z=PLATFORM;b('e07_platform_base','slate',(x,y,z-.045),(1.08,.72,.093));b('e07_platform_base','pine',(x,y,z+.03),(.99,.67,.063))
 for x in (-3.77,3.77):b(n,'paving',(x,6.51,-.04),(.70,2.96,.14))
 # Quiet recessed public door, incompatible with sensitive practical layouts: deliberately stage-local and fictional.
 x,y=4.64,12.1;b(n,'slate',(x,y,1.14),(.09,1.08,2.23));b(n,'steel',(x-.052,y-.04,1.14),(.025,.034,2.28));b(n,'amber',(x-.077,y-.255,1.39),(.014,.11,.057))
 if surround:
  from e07_link_surround import dress
  dress(m)
 return m
def create(root=ROOT):civic().emit(Path(root)/(V+'e07_civic_link.glb'))
if __name__=='__main__':
 import sys
 create(*sys.argv[1:])
