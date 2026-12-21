"""E05.S04: conservation supplies in the original civic reading room, Blender XYZ in metres.
The archival strip has actual open perforations; no transparent black rectangles.
Only one diegetic private print is serialized in the requested view/time segment.
"""
from pathlib import Path
from math import sin,cos,pi
from io import BytesIO
import json,struct,random
from PIL import Image,ImageDraw
from e03_court_model import js,align
from e09_print_set import model,painted,top,face
ROOT=Path(__file__).resolve().parents[2];V='assets/visual/'
def supply(w):
 for name,col,r,m in [('fibre','bc9e71',.91,0),('fibreedge','ba9560',.95,0),('grain','c5b697',.93,0),('film','683e26',.33,.12),('emulsion','aa8863',.35,.04),('emulight','c7a77e',.38,0),('perfrim','795f43',.34,.12),('leader','d6a652',.65,0),('wax','e0cd9d',.73,0),('clear','c6d6d5',.19,.08),('clear_rim','aac2bb',.23,.20),('wet','494840',.18,.25),('line','898875',.83,0),('cord','c5b990',.82,0),('record','e3dac6',.81,0),('spool','535c5a',.31,.61),('reeltape','7a6854',.43,.16),('oxide','54483f',.69,0),('clip','77837f',.36,.63)]:w.mat(name,col,r,m)
 # Actual corrugated archive interleaf. Paper mostly diffuse, worn layered edge more visible on side.
 rnd=random.Random(62154);im=Image.new('RGB',(192,192),(179,158,124));pix=im.load()
 for y in range(192):
  for x in range(192):
   v=rnd.randrange(-11,12)+3*sin(y*.88+x*.05);pix[x,y]=tuple(max(0,min(255,round(k+v))) for k in (184,164,132))
 d=ImageDraw.Draw(im)
 for i in range(500):
  x=rnd.randrange(192);y=rnd.randrange(192);c=rnd.choice(['#ac9776','#bfaf8e','#bbab89']);d.line((x,y,x+rnd.randrange(1,6),y+rnd.choice([-1,0,1])),fill=c)
 buf=BytesIO();im.save(buf,'JPEG',quality=84);w.maps['transfer_paper_fibre']=('image/jpeg',buf.getvalue());w.mat('fibre','ffffff',.87,0,'transfer_paper_fibre')
 n='transfer_board';w.box(n,'fibreedge',(0,0,.0036),(.37,.269,.0072))
 for k in range(3):w.box(n,'grain',(0,-.1348,.001+k*.0023),(.367,.0005,.0006))
 top(w,n,'fibre',0,0,.0078,.37,.269)
 # Some strips have a dry, uncoated leader; explicit emulsion segmentation and tiny edge sprocket holes remain transparent.
 w.box('transfer_card_blank','record',(0,0,0),(.192,.133,.003))
 n='transfer_film'
 def strip(x,y):
  z=.0045+(.004*sin((x+.08)*19)**2 if x>-.055 else .0003);return (x,y,z)
 def patch(x0,x1,y0,y1,mat):
  w.quad(n,mat,strip(x0,y0),strip(x1,y0),strip(x1,y1),strip(x0,y1))
 x0=-.137;inc=.00478
 for k in range(57):
  a=x0+k*inc;b=a+inc;mat='wax' if k<10 else 'emulsion' if (k//5)%3 else 'emulight'
  patch(a,b,-.0109,.0109,mat);patch(a,b,-.013,-.0109,'perfrim');patch(a,b,.0109,.013,'perfrim')
  for sign in (-1,1):
   lo,hi=sorted([sign*.0158,sign*.0175]);patch(a,b,lo,hi,'perfrim')
   lo,hi=sorted([sign*.013,sign*.0158]);patch(a,a+.002,lo,hi,'perfrim')
  if k>=10 and k%5==0:patch(a,a+.00038,-.0107,.0107,'oxide')
 for k in range(3):w.box(n,'leader',(-.114+k*.008,0,.0063),(.003,.020,.0007))
 # Symmetric separate transparent archival transfer trays, each has raised tactile corners and a handling tab.
 for suffix in ('original','extract'):
  n='transfer_tray_'+suffix;w.box(n,'clear',(0,0,.0035),(.27,.183,.007))
  for dy in (-.089,.089):w.box(n,'clear',(0,dy,.0154),(.269,.0045,.0252));w.box(n,'clear_rim',(0,dy,.0271),(.269,.005,.0018))
  for dx in (-.1327,.1327):w.box(n,'clear',(dx,0,.0154),(.0045,.177,.0252));w.box(n,'clear_rim',(dx,0,.0271),(.005,.177,.0018))
  for dx in (-.114,.114):
   for dy in (-.074,.074):w.tube(n,'clear_rim',(dx,dy,.005),(dx,dy,.0095),.0042,8)
 # Two different-size windings; spindle holes remain open along with four negative spaces in the spool.
 for suffix,R in [('original',.079),('extract',.059)]:
  n='transfer_reel_'+suffix
  for i in range(40):
   a=2*pi*i/40;b=2*pi*(i+1)/40
   def p(r,a,z):return r*cos(a),r*sin(a),z
   for z in (.002,.020):w.quad(n,'reeltape',p(R-.005,a,z),p(R-.005,b,z),p(R,b,z),p(R,a,z))
   w.quad(n,'oxide',p(R,a,.002),p(R,b,.002),p(R,b,.020),p(R,a,.020))
   for j in range(4):r=R*(.34+.16*j);w.quad(n,'emulsion',p(r,a,.0201),p(r+.001,a,.0201),p(r+.001,b,.0201),p(r,b,.0201))
   w.quad(n,'spool',p(.007,a,.022),p(.015,a,.022),p(.015,b,.022),p(.007,b,.022))
   w.quad(n,'spool',p(R-.007,a,.022),p(R+.001,a,.022),p(R+.001,b,.022),p(R-.007,b,.022))
   if (i%10)<2:w.quad(n,'spool',p(.014,a,.022),p(R-.005,a,.022),p(R-.005,b,.022),p(.014,b,.022))
 # Existing cart stands in a scored parquet seam. Five short segments darken sequentially, not particle spam.
 pts=[(2.42,-.95),(2.57,-1.00),(2.73,-.986),(2.89,-.992),(3.00,-.96),(3.08,-.948)]
 for i,((x,y),(xx,yy)) in enumerate(zip(pts,pts[1:])):
  n='transfer_seam'+str(i);width=.008 if i<2 else .014;w.quad('transfer_dry_seam','line',(x,y-width,.0021),(xx,yy-width*.6,.0021),(xx,yy+width*.5,.0021),(x,y+width,.0021))
  w.quad(n,'wet',(x,y-width*.90,.0025),(xx,yy-width*.51,.0025),(xx,yy+width*.45,.0025),(x,y+width*.85,.0025))
 # Route the ordinary sill cord through a real cornice eyelet. Tracks change its slack under hand in pair 3.
 n='transfer_cornice';w.tube(n,'spool',(4.20,.85,2.25),(4.36,.85,2.25),.014,12)
 for i in range(20):
  a=2*pi*i/20;b=2*pi*(i+1)/20
  w.tube(n,'clip',(4.204,.85+.028*cos(a),2.215+.028*sin(a)),(4.204,.85+.028*cos(b),2.215+.028*sin(b)),.0038,8)
 for k in range(9):w.tube('transfer_cord'+str(k),'cord',(0,0,0),(0,0,.15),.0044,8)
def local_surface(w,seat,pair):
 if seat=='vera' and pair==1:
  n='transfer_versions';painted(w,'transfer_version_print',[('АРХИВНАЯ КОПИЯ',30),('версия 02 / печать 01',32)],('e7dbb8','314c55'),(512,140));top(w,n,'transfer_version_print',0,0,.0017,.188,.128)
 if seat=='vera' and pair==2:
  for i,words in enumerate([[('ЯРЛЫК ИСХОДНИКА',20),('городская мастерская',24)],[('ЯРЛЫК РАСПЕЧАТКИ',20),('расход бумаги',24)]]):
   n='transfer_origin_'+str(i);w.box(n,'record',(0,0,0),(.136,.071,.002));painted(w,n,words,('d7d1b3','394b4a'),(384,100));top(w,n,n,0,0,.0011,.133,.068)
 if seat=='denis' and pair==3:
  n='transfer_timebound';w.box(n,'record',(0,0,0),(.153,.074,.0021));painted(w,n,[('СОГЛАСОВАНО',24),('00:00 — 00:08',31)],('e4d8b7','334d4a'),(384,120));top(w,n,n,0,0,.00115,.15,.071)
def glass(path):
 raw=path.read_bytes();l=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+l]);bn=raw[20+l:];
 for mat in g['materials']:
  if mat['name']=='clear':mat['alphaMode']='BLEND';mat['doubleSided']=True;mat['pbrMetallicRoughness']['baseColorFactor'][3]=.22
  if mat['name']=='clear_rim':mat['alphaMode']='BLEND';mat['pbrMetallicRoughness']['baseColorFactor'][3]=.67
  if mat['name'] in ('perfrim','wax','emulsion','emulight'):mat['doubleSided']=True
 j=align(js(g),b' ');path.write_bytes(struct.pack('<III',0x46546c67,2,20+len(j)+len(bn))+struct.pack('<II',len(j),0x4e4f534a)+j+bn)

def stations(w):
 # Independent hanging circumaural listening cups, silent once the prior interaction is over.
 # Municipal frames are anchored in the sill return rather than hanging in empty space.
 for i,(x,y) in enumerate([(4.02,-1.40),(4.02,.08)]):
  n='transfer_headphone_'+str(i)
  for m,col,r,me in [('tw_axle','707d7a',.38,.54),('tw_pad','384244',.91,0),('tw_stitch','8d9180',.87,0),('tw_ink','4b5957',.45,.21)]:w.mat(m,col,r,me)
  z=1.37
  w.tube(n,'tw_axle',(x+.003,y,z+.09),(4.455,y,z+.09),.0085,12);w.box(n,'tw_ink',(4.446,y,z+.09),(.023,.055,.065))
  for j in range(20):
   a=pi*j/20;b=pi*(j+1)/20
   w.tube(n,'tw_pad',(x,y+.084*cos(a),z+.095*sin(a)),(x,y+.084*cos(b),z+.095*sin(b)),.0075,10)
   w.tube(n,'tw_axle',(x+.008,y+.086*cos(a),z+.095*sin(a)),(x+.008,y+.086*cos(b),z+.095*sin(b)),.0035,8)
  for s in (-1,1):
   w.tube(n,'tw_ink',(x,y+s*.085,z+.01),(x,y+s*.098,z-.047),.0062,10)
   w.tube(n,'tw_pad',(x,y+s*.075,z-.060),(x,y+s*.096,z-.060),.043,20)
   w.tube(n,'tw_ink',(x,y+s*.0965,z-.060),(x,y+s*.106,z-.060),.040,20)
   for j in range(11):
    q=j*2*pi/11;w.tube(n,'tw_stitch',(x+.039*cos(q),y+s*.094,z-.06+.039*sin(q)),(x+.040*cos(q),y+s*.095,z-.06+.041*sin(q)),.001,5)
  off=[(x,y+.09,z-.098),(x+.015,y+.10,z-.19),(x+.045,y+.08,z-.22),(x+.16,y+.052,z-.18),(4.31,y+.011,z-.15)]
  for q,p in zip(off,off[1:]):w.tube(n,'tw_pad',q,p,.0023,8)

