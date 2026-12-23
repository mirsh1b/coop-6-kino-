"""A role-scoped, worn enamel address tile in the old paving. Original geometry,
hand-drawn glyph outlines and a deterministic baked surface; no external assets.
Reproduce: python tools/art_units/e04_way_tile.py <checkout>. The approved old
number is voiced in E04.L013/L014. The outline of the suffix matches the two
brass uprights/crossbar already authored for e04_letter in e04_world.py."""
import io,random,sys,math
from pathlib import Path
from PIL import Image,ImageDraw
from e03_court_model import Model
ROOT=Path(__file__).resolve().parents[2]
TILE='assets/visual/e04_way_tile.glb'
X,Y=-1.98,1.98
def point(u,v,z):
 # Horizontal inlay facing the side from which Vera notices the address.
 return X+.737154*u-.675724*v,Y+.675724*u+.737154*v,z
def pattern():
 w,h=486,282;im=Image.new('RGB',(w,h),(187,183,155));px=im.load();rng=random.Random(1252)
 for y in range(h):
  for x in range(w):
   shade=math.sin(x*.085+y*.052)*1.3+math.cos(y*.11)*1.2+rng.gauss(0,4)
   px[x,y]=tuple(max(0,min(255,round(k+shade))) for k in (170,167,147))
 d=ImageDraw.Draw(im);fg=(47,65,58)
 d.rounded_rectangle((14,13,w-15,h-14),radius=17,outline=(92,111,92),width=4)
 # No font or newly invented guest/branch information; shape is authored here.
 for points in [[(85,104),(113,78),(125,77),(125,202)],[(93,202),(153,202)],[(184,88),(200,78),(240,77),(255,88),(258,110),(250,128),(227,138),(211,140)],[(227,138),(251,146),(262,162),(260,184),(249,197),(233,204),(201,203),(181,191)],[(314,78),(314,204)],[(383,78),(383,203)],[(315,139),(383,139)]]:
  d.line(points,fill=fg,width=13,joint='curve')
 for i in range(1680):
  x,y=rng.randrange(w),rng.randrange(h);r=rng.choice((1,1,1,2))
  if r==2 or im.getpixel((x,y))[0]<140:d.line((x,y,x+r,y),fill=tuple(rng.randint(b-10,b+10) for b in (167,167,143)),width=1)
 for coords in [[(1,63),(48,42),(79,45),(102,35)],[(410,279),(416,254),(431,247),(423,222)]]:d.line(coords,fill=(109,109,91),width=1)
 f=io.BytesIO();im.save(f,'JPEG',quality=91,subsampling=0);return f.getvalue()
def produce(root=ROOT):
 w=Model();w.mat('tile_bedding','756e5b',.94,0);w.mat('worn_enamel','ffffff',.62,.02,'enamel');w.maps['enamel']=('image/jpeg',pattern())
 hu,hv=.207,.119; corners=[(-hu,-hv),(hu,-hv),(hu,hv),(-hu,hv)]
 w.quad('pavement_index','worn_enamel',*(point(u,v,.0075)for u,v in corners),[(0,1),(1,1),(1,0),(0,0)])
 for (u,v),(x,y) in zip(corners,corners[1:]+corners[:1]):
  w.quad('pavement_index','tile_bedding',point(u,v,.0056),point(x,y,.0056),point(x,y,.0075),point(u,v,.0075))
 w.emit(Path(root)/TILE)
if __name__=='__main__':produce(Path(sys.argv[1])if len(sys.argv)>1 else ROOT)
