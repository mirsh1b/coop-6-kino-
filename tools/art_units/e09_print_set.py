"""Original civilian relief desk in a disused letterpress works. Blender XYZ metres.
No external source: the two private evidence surfaces are separate embedded GLBs.
Regenerate: python tools/art_units/e09_print_open.py .
"""
from pathlib import Path
from math import sin,cos,pi
from io import BytesIO
from PIL import Image,ImageDraw,ImageFont
from e03_court_model import Model
ROOT=Path(__file__).resolve().parents[2];V='assets/visual/'
COLS={'oak':('81674e',.58,0),'plaster':('ded5bd',.88,0),'darkmetal':('394e51',.37,.53),'steel':('a0b7b3',.31,.68),'ink':('294347',.71,0),'type':('687172',.38,.67),'tile':('9faaa3',.72,0),'paper':('e8dfc7',.75,0),'brick':('a77f68',.77,0),'puddle':('527f87',.19,.25),'porcelain':('bed1c9',.27,0),'amber':('d9af66',.5,.18),'red':('9b4e3e',.65,0),'rubber':('384448',.92,0),'ochre':('e3c587',.67,0),'window':('698a91',.26,.32)}
def model():
 w=Model()
 for n,(c,r,m) in COLS.items():w.mat(n,c,r,m)
 return w
def painted(w,key,lines,palette=('ded3ae','254e56'),size=(512,192),signature=False):
 ww,hh=size;im=Image.new('RGB',size,'#'+palette[0]);d=ImageDraw.Draw(im);fg='#'+palette[1];ff='/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'
 d.rounded_rectangle((6,6,ww-7,hh-7),radius=10,outline=fg,width=3); y=15
 for label,px in lines:
  f=ImageFont.truetype(ff,px);d.text((ww//2,y),label,font=f,fill=fg,anchor='mt');y+=px+11
 if signature:
  d.line([(44,hh-23),(ww-46,hh-23)],fill=fg,width=2);d.line([(ww*.47,hh-26),(ww*.50,hh-37),(ww*.48,hh-20),(ww*.54,hh-36),(ww*.53,hh-25),(ww*.58,hh-32),(ww*.61,hh-26),(ww*.69,hh-29)],fill=(62,79,140),width=3)
 out=BytesIO();im.save(out,format='PNG');w.maps[key]=('image/png',out.getvalue());w.mat(key,'ffffff',.79,0,key)
def face(w,node,material,x,y,z,width,height):
 w.quad(node,material,(x-width/2,y,z-height/2),(x+width/2,y,z-height/2),(x+width/2,y,z+height/2),(x-width/2,y,z+height/2),[(0,1),(1,1),(1,0),(0,0)])
def top(w,node,material,x,y,z,width,depth):
 w.quad(node,material,(x-width/2,y-depth/2,z),(x+width/2,y-depth/2,z),(x+width/2,y+depth/2,z),(x-width/2,y+depth/2,z),[(0,1),(1,1),(1,0),(0,0)])
def arch(w,n,x,y,z,r,wide):
 for i in range(13):
  a=pi*i/13;b=pi*(i+1)/13;w.tube(n,'brick',(x+r*cos(a),y,z+r*sin(a)),(x+r*cos(b),y,z+r*sin(b)),wide,6)
def common():
 w=model();n='press_hall';B=lambda m,p,s:w.box(n,m,p,s);T=lambda m,a,b,r,k=10:w.tube(n,m,a,b,r,k)
 B('tile',(0,0,-.074),(12.4,12.4,.148));B('plaster',(0,3.54,1.67),(11.8,.29,3.34));B('ink',(0,3.37,.39),(11.7,.04,.78));B('amber',(0,3.332,.794),(11.7,.016,.028));B('brick',(-5.65,1.0,1.50),(.27,5.3,3.0))
 for x in (-4.2,-2.36,.15,2.52,4.22):
  B('window',(x,3.32,1.89),(1.21,.045,1.60));arch(w,n,x,3.278,2.45,.65,.085)
  for dx in (-.62,0,.62):B('darkmetal',(x+dx,3.24,1.90),(.056,.05,1.70))
  for z in (1.08,1.90,2.67):B('darkmetal',(x,3.24,z),(1.31,.05,.042))
  B('oak',(x,3.18,1.04),(1.42,.24,.085))
 # Corrugated shelter, structural ribs and a pitched gutter over a real cart.
 for i in range(41):
  y=-1.38+i*.102;z=2.92+(y+1.38)*.071;B('darkmetal' if i%2 else 'steel',(-1.75,y,z),(4.65,.108,.031))
 for x in (-4.02,.52):
  T('darkmetal',(x,1.96,0),(x,1.96,3.18),.057,10);T('steel',(x,-1.47,2.87),(x,2.64,3.18),.037,8)
 T('steel',(-3.98,-1.46,2.84),(.55,-1.46,2.89),.044);T('steel',(-3.98,-1.46,2.84),(-3.98,-1.46,2.56),.052)
 # Four wheels, open zinc sides, a separate visible inner floor and rolled rim.
 cx,cy=-3.98,-1.46
 B('steel',(cx,cy,.41),(.84,.72,.035));
 for dx in (-.43,.43):B('steel',(cx+dx,cy,.49),(.024,.76,.19));T('steel',(cx+dx,cy-.39,.59),(cx+dx,cy+.39,.59),.019)
 for dy in (-.37,.37):B('steel',(cx,cy+dy,.49),(.86,.023,.19));T('darkmetal',(cx-.42,cy+dy,.59),(cx+.42,cy+dy,.59),.012)
 for dx in (-.32,.32):
  for dy in (-.27,.27):T('rubber',(cx+dx-.034,cy+dy,.12),(cx+dx+.034,cy+dy,.12),.117,18);B('darkmetal',(cx+dx,cy+dy,.265),(.039,.042,.25))
 # Rain as a real separate tube and ripples. Vertices sit locally, tracks place them.
 w.tube('p09_rain','puddle',(0,0,0),(0,0,2.13),.012,8)
 for q in (1,2):
  r=.034*q
  for i in range(20):
   a=i*pi/10;b=(i+1)*pi/10;w.tube('p09_ripple','porcelain',(r*cos(a),r*sin(a),.001),(r*cos(b),r*sin(b),.001),.002,5)
 # Printmaker's furniture, drawers for lead type, composing stick and untidy proofs.
 for x in (-3.35,3.63):
  B('oak',(x,2.66,.47),(1.34,.66,.94));B('darkmetal',(x,2.66,.967),(1.43,.75,.054))
  for h in range(9):
   z=.13+h*.091;B('ink',(x,2.308,z),(1.23,.035,.067));B('amber',(x,2.28,z),(.14,.013,.028))
   for xx in (-.40,.40):T('type',(x+xx-.041,2.265,z),(x+xx+.041,2.265,z),.009,8)
 for i in range(7):B('paper',(3.53+i*.005,2.48,1+i*.012),(.38,.235,.011))
 painted(w,'old_type',[('ТИПОГРАФИЯ',48),('приём объявлений',25)],('53665f','eee1c0'))
 face(w,n,'old_type',.12,3.215,2.86,1.48,.46)
 for x in (-.68,.68):
  B('oak',(x,.72,.817),(1.23,.73,.081));B('darkmetal',(x,.72,.773),(1.18,.66,.038));
  for xx in (-.51,.51):
   for dy in (-.27,.27):B('darkmetal',(x+xx,.72+dy,.386),(.044,.045,.772))
  B('ink',(x,.72,.866),(.57,.40,.015));B('amber',(x,.496,.862),(.36,.012,.008))
 # Gracefully curved headband, padded ear cups and coiled cord. Grip at centre of arch.
 for i in range(16):
  a=i*pi/16;b=(i+1)*pi/16;w.tube('p09_headset','darkmetal',(.093*cos(a),.070*sin(a),.016),(.093*cos(b),.070*sin(b),.016),.007,8)
 for x in (-.093,.093):w.tube('p09_headset','rubber',(x,-.017,.014),(x,.016,.014),.026,14)
 for i in range(9):
  x=-.09-.011*i;w.tube('p09_headset','ink',(x,-.01+.004*(-1)**i,.005),(x-.011,-.01-.004*(-1)**i,.005),.002,6)
 # A folded public sheet is common; the other seat's actual private paper is not in this geometry.
 w.box('p09_plan','paper',(0,0,0),(.28,.195,.007));w.box('p09_plan','ink',(0,.016,.005),(.202,.003,.001));
 for x in (-.064,.063):w.box('p09_plan','ochre',(x,.007,.006),(.039,.045,.001))
 return w
def private(role):
 w=model()
 if role=='denis':
  n='p09_gauge';w.box(n,'plaster',(-2.51,.0,.76),(.35,.076,1.52));w.box(n,'puddle',(-2.51,-.045,.61),(.35,.019,.089));w.box(n,'red',(-2.51,-.044,.48),(.34,.018,.024))
  for k in range(11):w.box(n,'ink',(-2.61+(.029 if k%2 else .006),-.043,.34+k*.08),(.069 if k%2 else .13,.008,.009))
  painted(w,'gauge_plate',[('ПЛОЩАДКА 2',52),('уровень воды',29)]);face(w,n,'gauge_plate',-2.51,-.043,1.33,.33,.14)
 else:
  n='p09_paper';w.box(n,'ink',(.86,.513,.881),(.233,.214,.008));w.box(n,'paper',(.88,.514,.894),(.228,.206,.006));w.box(n,'paper',(.88,.542,.901),(.222,.15,.005));painted(w,'signed_receipt',[('ВЕДОМОСТЬ',41),('приём / копия',24)],signature=True);top(w,n,'signed_receipt',.88,.542,.905,.221,.148)
 return w
def write(root=ROOT):
 root=Path(root);common().emit(root/(V+'e09_printworks.glb'))
 for seat in ('denis','vera'):private(seat).emit(root/(V+'e09_print_'+seat+'.glb'))
