"""E10 neutral civil competition hall. Original set, no story papers, people, cameras or UI.
Coordinates Blender metres, Y north towards the stage. Reuse unchanged in E10.S01/S02.
"""
from pathlib import Path
from math import sin,cos,pi
from io import BytesIO
import argparse,random,json,struct
from PIL import Image,ImageDraw,ImageFilter
from e03_court_model import Model,ROOT,game,align,js
from e09_print_set import painted,face
V='assets/visual/'
LAYOUT={'entry':(-.15,-5.43,0),'podium':(0,5.75,.22),'queue':(-3.4,1.1,0),
 'intake':(-2.65,2.7,.89),'copies':(2.55,1.52,.907),'reserve':(5.25,4.2,0),
 'gutter_drop':(2.73,1.90,2.63),'window_number':(.86,4.85,1.55),
 'wet_box':(2.73,1.90,.907),'display':(.06,6.45,2.16)}
COLS={'plaster':('e2d4b8',.88,0),'plaster_old':('aaaa97',.91,0),'timber':('b59c76',.73,0),'cork':('534943',.91,0),
 'iron':('383f41',.51,.60),'brass':('967c56',.46,.65),'zinc':('898c7e',.58,.60),'downpipe':('7d776d',.54,.48),
 'stone':('77766b',.76,0),'ridge':('575957',.62,.17),'skirt':('6b5c4c',.75,.06),'curtain':('586c66',.94,0),
 'velvet':('5b6468',.90,0),'paper':('c9bf9f',.78,0),'yellow':('a69367',.68,.22),'white':('d7d4be',.67,0),
 'window':('a0bcbf',.23,.22),'glass':('ced0bd',.25,0),'darkglass':('5d746e',.33,.16),'rubber':('4a4b3b',.87,0),
 'floor_dry':('999689',.64,0),'floor_damp':('a0aaa3',.24,.17),'seam':('625b4b',.72,0),'cold':('b3ccca',.33,.1),
 'floor_wet':('8eada7',.20,.12),'cord':('695846',.77,0),'panel':('a09481',.81,0),'rail':('a49272',.43,.57),
 'brown':('6f5f42',.90,0),'bench_green':('626d62',.79,0)}
def tex(w,n,c,seed,style):
 r=random.Random(seed);d=384;im=Image.new('RGB',(d,d),c);pix=im.load()
 for y in range(d):
  for x in range(d):
   u=2*pi*x/d;v=2*pi*y/d;coarse=2.6*sin(3*u+v)+3.5*sin(2*v+u)+4*sin(5*u-2*v)
   df=r.randrange(-9,10)+coarse
   if style=='floor':
    for _ in range(1):
     if r.random()<.14:df+=r.choice((-21,-15,14,18,23))
   elif style=='grain':df+=3.8*sin(u*39+1.3*sin(v*4+u))+3*sin(u*61+v*.6)
   else:df+=2.6*sin(u*13-v*24)+1.4*sin(u*18+v*15)
   pix[x,y]=tuple(max(0,min(255,round(k+df))) for k in c)
 dr=ImageDraw.Draw(im)
 if style=='floor':
  for j in range(850):
   x=r.randint(0,d);y=r.randint(0,d);rad=r.choice([1,1,1,2,2,3]);off=r.choice([-33,-19,-13,15,28]);col=tuple(max(0,min(255,k+off)) for k in c)
   dr.polygon([(x-rad,y),(x,y-rad),(x+rad,y),(x+1,y+rad)],fill=col)
  for j in range(14):
   x=r.randrange(d);y=r.randrange(d);dr.line((x,y,x+r.randint(10,38),y+r.randint(1,8)),fill=tuple(k-10 for k in c))
 im=im.filter(ImageFilter.GaussianBlur(.31));b=BytesIO();im.save(b,'JPEG',quality=90,optimize=True)
 w.maps[n]=('image/jpeg',b.getvalue())
def tools():
 w=Model()
 for n,(c,r,m) in COLS.items():w.mat(n,c,r,m)
 tex(w,'terra_mix',(126,122,109),241,'floor');tex(w,'lime_plaster',(174,169,149),242,'plaster');tex(w,'old_oak',(121,97,65),243,'grain')
 w.mat('floor_dry','ffffff',.67,0,'terra_mix');w.mat('plaster','ffffff',.89,0,'lime_plaster');w.mat('timber','ffffff',.76,0,'old_oak')
 return w
def baked_hall():
 w=tools();B=w.box;Q=w.quad;T=w.tube
 n='contest_shell';B(n,'floor_dry',(0,.52,-.082),(13.20,13.50,.165))
 # Separated narrow end joints and repairs are below the stone surface, never hovering.
 for i in range(-9,10):
  x=i*.68
  for j in range(-7,10):
   y=j*.70+.026*(i%2);B(n,'floor_dry',(x,y,-.007),(.677,.696,.015))
 for j in range(18):
  y=-5.15+j*.68
  for x in (-5.85,5.85):
   B(n,'stone',(x,y,0),(.275,.657,.013));B(n,'brass',(x*.994,y,.009),(.014,.655,.0027))
 B(n,'plaster',(0,7.26,1.88),(13.00,.31,3.75))
 for lo,hi in [(-6.48,-1.47),(1.2,6.48)]:
  B(n,'plaster',((lo+hi)/2,-5.55,1.75),(hi-lo,.27,3.50))
 B(n,'plaster',(0,-5.56,3.037),(2.69,.27,.917))
 # Real side portals and windows, not glass painted on solid walls.
 for side in (-1,1):
  x=side*6.48
  spans=[(-5.45,-4.06),(-2.68,-1.83),(-.39,.60),(2.07,3.25),(5.16,7.24)] if side==1 else [(-5.45,7.22)]
  for lo,hi in spans:B(n,'plaster',(x,(lo+hi)/2,1.85),(.3,hi-lo,3.70))
  for j in range(15):
   y=-5.14+j*.837
   if side>0 and (3.15<y<5.4):continue
   B(n,'skirt',(side*6.294,y,.64),(.049,.826,1.28))
   B(n,'timber',(side*6.243,y,.33),(.082,.823,.563))
   B(n,'yellow',(side*6.226,y,1.278),(.087,.835,.046))
 for y0,y1 in [(-4.06,-2.68),(-1.83,-.39),(.60,2.07)]:
  x=6.385;ym=(y0+y1)/2;ww=y1-y0
  B(n,'plaster',(6.485,ym,.64),(.3,ww,1.28));B(n,'plaster',(6.49,ym,3.44),(.3,ww,.52))
  B(n,'window',(x,ym,2.257),(.024,ww-.08,1.79))
  for u in (y0,y1,ym):B(n,'iron',(6.34,u,2.253),(.114,.038,1.93))
  for z in (1.32,2.251,3.21):B(n,'iron',(6.338,ym,z),(.124,ww+.075,.047))
  for i in range(8):
   y=y0+.081+i*(ww-.16)/7
   T(n,'rail',(6.302,y,2.998),(6.302,y+.034,3.224),.006,8)
  B(n,'stone',(6.22,ym,1.287),(.304,ww+.18,.092))
 # Glazed near entry, brass handles and deep moulded frames on propped leaves.
 for x in (-1.50,1.225):
  B(n,'timber',(x,-5.41,1.23),(.259,.403,2.47));B(n,'brass',(x,-5.185,1.22),(.080,.035,2.42))
 B(n,'timber',(-.135,-5.409,2.506),(3.01,.36,.175));B(n,'cold',(-.135,-5.205,2.672),(.43,.066,.096))
 for x in (-1.27,1.01):
  B(n,'darkglass',(x,-5.724,1.39),(.060,.803,1.60));B(n,'timber',(x,-5.728,.458),(.091,.923,.389))
  for y in (-6.14,-5.30):B(n,'timber',(x,y,1.36),(.101,.115,1.70))
  T(n,'brass',(x-.07,-5.384,.89),(x-.07,-5.384,1.18),.018,12)
 B(n,'stone',(-.15,-5.40,.022),(2.75,.28,.044))
 for x in (-1.43,1.18):B(n,'rail',(x,-5.42,.022),(.032,.39,.039))
 # Reserve side doorway and unobtrusive civic lettering (does not reveal which branch uses it).
 B(n,'iron',(6.40,4.19,2.46),(.35,2.08,.184));B(n,'timber',(6.264,3.22,1.20),(.29,.13,2.46));B(n,'timber',(6.264,5.13,1.20),(.29,.13,2.46))
 B(n,'stone',(6.356,4.18,.026),(.46,2.07,.052));B(n,'darkglass',(6.75,4.18,1.25),(.054,1.942,2.36))
 for yy in (3.28,5.08):T(n,'brass',(6.44,yy,.028),(6.44,yy,2.438),.016,11)
 # Four roof joists held by side columns. No ceiling plane cuts the room's upper light cone.
 for x,y in [(-6.08,-3.39),(-6.10,.06),(-6.11,4.72),(6.08,-4.15),(6.07,-1.80),(6.09,2.23)]:
  B(n,'stone',(x,y,.124),(.400,.416,.25))
  B(n,'plaster',(x,y,1.81),(.256,.284,3.365));B(n,'timber',(x,y,3.451),(.367,.356,.16))
 for y in (-3.82,-.37,2.86,5.84):
  B(n,'timber',(0,y,3.549),(12.51,.35,.32))
  for x in (-4.65,.55,4.3):B(n,'iron',(x,y,3.475),(.047,.385,.179))
 for j in range(18):
  x=-6.1+j*.72
  B(n,'plaster_old',(x,.74,3.814),(.712,12.7,.177))
 # Gutter rails follow old rafters to the faulty central seam. Water prop drops from actual spout.
 n='contest_gutter'
 path=[(6.11,-3.43,3.324),(5.75,.08,3.277),(4.62,1.58,3.207),(3.19,1.87,3.091),(2.73,1.90,2.63)]
 for a,b in zip(path,path[1:]):
  T(n,'zinc',a,b,.066,14)
  for side in (-1,1):T(n,'brass',(a[0],a[1]+side*.049,a[2]+.023),(b[0],b[1]+side*.049,b[2]+.023),.012,8)
 for x,y,z in path:
  T(n,'iron',(x,y,z+.064),(x,y,3.72),.012,9)
  T(n,'zinc',(x,y,z-.084),(x,y,z+.069),.074,14)
 T(n,'iron',(2.73,1.90,2.60),(2.73,1.90,2.54),.038,17)
 for x,y in [(2.25,1.88),(3.04,2.23),(2.66,2.20)]:
  for i in range(15):
   a=i*2*pi/15;b=(i+1)*2*pi/15;s=.13+.072*sin(i*1.41)
   Q('contest_damp_floor','floor_damp',(x,y,.013),(x+s*cos(a),y+.66*s*sin(a),.013),(x+s*cos(b),y+.66*s*sin(b),.013),(x,y,.013))
 # Main table, dry-copy raised mat, readback booth and two archive side benches.
 for tag,x,y,z,w0,d in [('intake',-2.65,2.70,.89,2.05,.86),('copy',2.55,1.52,.907,2.24,.91),('public',-.15,4.34,.901,1.72,.69),
  ('side',4.93,2.74,.90,1.03,.76),('wall',-5.31,5.79,.93,1.69,.58)]:
  n='contest_table_'+tag
  B(n,'timber',(x,y,z-.027),(w0,d,.052));B(n,'brass',(x,y-d/2-.003,z-.032),(w0,.014,.025))
  B(n,'skirt',(x,y+d/2-.06,z-.099),(w0-.03,.048,.12))
  for a in (-1,1):
   for b in (-1,1):
    B(n,'iron',(x+a*(w0/2-.089),y+b*(d/2-.085),z*.49),(.053,.056,z*.96))
  T(n,'rail',(x-w0/2+.088,y+d/2-.065,.166),(x+w0/2-.088,y+d/2-.065,.166),.018,11)
  for dx in (-.15,.42):B(n,'rubber',(x+dx,y-.016,z+.003),(.291,.226,.007))
 # Actual physical amphitheatre platform with accessible low ramp.
 n='contest_stage';B(n,'timber',(0,5.89,.103),(6.44,2.07,.211))
 B(n,'zinc',(0,4.884,.196),(6.45,.052,.050))
 for x in (-2.82,-2.18,-1.39,-.61,.12,.87,1.55,2.21,2.86):
  B(n,'skirt',(x,4.854,.101),(.082,.033,.183))
 Q(n,'stone',(-2.92,4.10,.01),(-2.01,4.1,.01),(-2.01,4.855,.208),(-2.91,4.855,.208))
 B(n,'iron',(0,5.73,.79),(.62,.45,1.16));B(n,'timber',(0,5.73,1.379),(.719,.49,.054));B(n,'brass',(0,5.491,1.376),(.69,.021,.031))
 T(n,'rubber',(.16,5.72,1.413),(.16,5.62,1.717),.007,10)
 for i in range(25):
  x=-3.18+i*.262
  Q(n,'curtain',(x,6.66,.200),(x+.142,6.759,.200),(x+.142,6.759,3.122),(x,6.66,3.122))
  Q(n,'curtain',(x+.142,6.759,.200),(x+.268,6.66,.200),(x+.268,6.66,3.122),(x+.142,6.759,3.122))
 w.box('contest_screen_frame','iron',(.06,6.485,2.16),(3.915,.11,1.679))
 painted(w,'contest_name',[('САМЫЙ БЕЗОПАСНЫЙ ГОРОД ГОДА',29),('Городской конкурс • приём заявлений',20)],('b2ad90','314542'),(710,125))
 face(w,'contest_screen','contest_name',.06,6.409,2.16,3.765,1.56)
 # Queue furniture with actual legs, imperfect spacing and a tactile boundary strip.
 n='contest_queue'
 for j,(x,y) in enumerate([(-4.55,-.67),(-4.48,.65),(-4.45,1.97),(-4.40,3.29),(-5.58,4.32),(-5.59,1.22),(-5.54,-1.0)]):
  if j<4:
   T(n,'iron',(x,y,.018),(x,y,.072),.160,15);T(n,'rail',(x,y,.075),(x,y,.963),.019,15);T(n,'brass',(x,y,.959),(x,y,1.0),.035,15)
   if j<3:
    ny=y+1.321;nx=x+.046;T(n,'cord',(x,y,.942),((x+nx)/2,(y+ny)/2,.881),.018,11);T(n,'cord',((x+nx)/2,(y+ny)/2,.881),(nx,ny,.942),.018,11)
  else:
   B(n,'bench_green',(x,y,.449),(.466,1.46,.048));B(n,'timber',(x-.22,y,.744),(.049,1.45,.34))
   for dy in (-.599,.599):
    for dx in (-.172,.172):T(n,'iron',(x+dx,y+dy,.012),(x+dx,y+dy,.440),.016,10)
 # Small repaired number on glazing, kept public, not a document from another timeline.
 n='contest_number_glass';x,y,z=LAYOUT['window_number']
 B(n,'timber',(x,y,1.465),(.744,.061,1.45));B(n,'darkglass',(x,y-.041,z),(.653,.018,1.061));B(n,'zinc',(x,y-.064,1.875),(.685,.035,.038))
 for dx in (-.36,.355):
  B(n,'zinc',(x+dx,y-.049,1.51),(.047,.05,1.272))
 painted(w,'contest_public_031',[('031',71)],('72817e','e6ddc2'),(232,115));face(w,n,'contest_public_031',x,y-.078,z,.286,.149)
 # No props or rank state in the static model. Added practical luminaires have visible physical housings.
 for x,y in ((-3.38,-2.06),(2.86,-2.15),(-3.27,3.01),(2.76,3.16)):
  B('contest_lights','iron',(x,y,3.445),(1.04,.17,.082))
  B('contest_lights','white',(x,y,3.392),(.966,.117,.034))
 for x,y in ((-5.97,4.66),(6.072,2.77),(-6.02,-1.91)):
  B('contest_lights','brass',(x,y,2.54),(.241,.138,.294));B('contest_lights','glass',(x,y-.058,2.54),(.183,.043,.202))
 return w
def bake_hall(root=ROOT):
 out=Path(root)/V/'e10_competition_hall.glb';baked_hall().emit(out)
 bin0=out.read_bytes();n=struct.unpack_from('<I',bin0,12)[0];g=json.loads(bin0[20:20+n]);data=bin0[20+n:]
 lights=[]
 for i,(name,loc,col,intensity,reach) in enumerate([
  ('contest_glow_queue',(-3.38,-2.06,3.31),(1,.837,.661),14.7,7.6),
  ('contest_glow_copies',(2.86,-2.15,3.31),(.932,.964,1),12.8,7.2),
  ('contest_glow_public',(-3.27,3.01,3.31),(1,.820,.624),13.1,7.2),
  ('contest_glow_intake',(2.76,3.16,3.31),(.949,.968,1),12.9,7.5)]):
  lights.append({'type':'point','color':col,'intensity':intensity,'range':reach})
  g['scenes'][0]['nodes'].append(len(g['nodes']))
  g['nodes'].append({'name':name,'translation':game(loc),'extensions':{'KHR_lights_punctual':{'light':i}}})
 g['extensionsUsed']=['KHR_lights_punctual'];g['extensions']={'KHR_lights_punctual':{'lights':lights}}
 jsn=align(js(g),b' ');out.write_bytes(struct.pack('<III',0x46546c67,2,len(jsn)+len(data)+20)+struct.pack('<II',len(jsn),0x4e4f534a)+jsn+data)
 return out
if __name__=='__main__':
 arg=argparse.ArgumentParser();arg.add_argument('--root',type=Path,default=ROOT);q=arg.parse_args();print(bake_hall(q.root))
