"""Original, fictional residential courtyard. Coordinates are Blender metres, Z-up.
Rebuild with Python + Pillow. No source images, real addresses, identifiers or external assets.
"""
from pathlib import Path
from math import sin,cos,pi,hypot
from io import BytesIO
import json,struct,random
from PIL import Image,ImageDraw,ImageFilter,ImageFont
from e03_court_model import Model,ROOT,game,align,js,linear
V='assets/visual/'
DOORS={'west':(-3.15,5.25),'east':(3.28,5.22)}
POST=(4.72,2.50)
NAV=(0.03,4.52)
SEAM=3.12
LIT=[('night_window_w',-2.05,5.807,2.89),('night_window_e',2.08,5.807,3.54)]

def tex(m,key,col,seed,style):
 r=random.Random(seed);sz=512;img=Image.new('RGB',(sz,sz));pixel=img.load();low=Image.new('L',(32,32));low.putdata([r.randrange(15,236) for _ in range(1024)]);wet=low.resize((sz,sz),Image.Resampling.BICUBIC)
 c=[int(col[i:i+2],16) for i in [0,2,4]]
 for y in range(sz):
  for x in range(sz):
   b=(wet.getpixel((x,y))-127)/23+r.triangular(-13,10);b+=sin(x*.07+y*.019)*2.1
   if style=='wall':b+=max(0,sin(x*.119)*sin(y*.006))*(-15+7*sin(y*.048))
   if style=='tile':b-=5 if x%128<2 or y%128<2 else 0
   pixel[x,y]=tuple(max(0,min(255,round(z+b*(1 if i==0 else .90)))) for i,z in enumerate(c))
 d=ImageDraw.Draw(img)
 for i in range(580):
  x,y=r.randrange(sz),r.randrange(sz);w=r.randrange(1,5);b=r.choice([-13,-6,9,16]);h=3 if style=='pavement' else r.randrange(4,17)
  d.line((x,y,x+w,y+h),fill=tuple(max(0,min(255,a+b)) for a in c),width=1)
 bio=BytesIO();img.save(bio,format='JPEG',quality=84,optimize=True);m.maps[key]=('image/jpeg',bio.getvalue())

def surface():
 m=Model();cs=[('asphalt','4e585c',.48,.10,'asphalt_noise'),('stair','757d79',.75,.02,'stone_noise'),('stucco','747b72',.86,0,'plaster_noise'),('footwall','545e56',.82,.12,'plaster_noise'),('steel','5a6768',.48,.45,None),('streak','676d60',.89,.02,None),('trim','92918b',.72,.02,'plaster_noise'),('paint','c6c1ae',.75,.04,None),('wet','5c6e73',.22,.31,None),('wet_edge','46565a',.282,.18,None),('iron','333b3d',.56,.36,None),('glass','303b43',.23,.26,None),('pine','786958',.85,0,'stone_noise'),('brick','7b625c',.72,0,'stone_noise'),('soil','30362f',.99,0,None),('leaf','475648',.96,0,None),('damp_leaf','544e3a',.73,.02,None),('exposed','756e69',.72,.05,None),('egress','8da6a0',.71,.19,None),('watch','d3be91',.57,.12,None),('warm_w','b98d52',.41,.10,None),('warm_e','957757',.44,.09,None),('pedestal','515f5b',.79,0,None)]
 for k,h,r,me,tx in cs:m.mat(k,'ffffff' if tx else h,r,me,tx)
 for k,col,seed,f in [('asphalt_noise','445358',8300,'pavement'),('stone_noise','7a7b71',8401,'tile'),('plaster_noise','72786e',8402,'wall')]:tex(m,k,col,seed,f)
 B=m.box;T=m.tube;Q=m.quad; r=random.Random(80125)
 # The old courtyard has slabs, wet repairs and a darker expansion seam in the actual pavement.
 B('night_ground','asphalt',(0,2.19,-.085),(14.6,10.15,.17))
 B('night_ground','wet_edge',(1.12,SEAM,.003),(5.48,.076,.008))
 for n in range(52):
  x=r.uniform(-6.9,6.9);y=r.uniform(-1.3,5.27);xw=r.uniform(.09,.60);yw=r.uniform(.03,.31)
  if y>4.5 and abs(x)<1.9:continue
  name='night_puddles'
  ring=[]
  for j in range(16):
   a=2*pi*j/16;w=r.uniform(.69,1.21);ring.append((x+xw*cos(a)*w,y+yw*sin(a)*w,.006))
  for j in range(16):m.mesh[name]['wet' if n%4!=3 else 'wet_edge'].face([(x,y,.006),ring[j],ring[(j+1)%16]])
 for i in range(18):
  x=-4.31+i*.486;y=3.20+.014*sin(i)
  if i%7==6:continue
  Q('night_white_track','paint',(x,y,.009),(x+.455,y+.004,.009),(x+.442,y+.067,.009),(x-.012,y+.064,.009))
 n='night_shell'
 # Wide matte surfaces with separate deep recesses and actual door jambs, not an image pasted on flat wall.
 # Retain site perimeter, but cut real windows through the former solid
 # near elevations, where the programme's two worn cameras actually pan.
 from e08_gallery import materials,section,door
 materials(m)
 section(m,(0,1,-1,0),-2.485,5.865,7.14,3.60,(1.93,4.96,1.05,2.39),'stucco',.18)
 section(m,(0,1,1,0),-2.270,5.950,7.14,2.88,(2.27,5.29,1.10,2.38),'brick',.18)
 for lo,hi in [(-7.3,-3.88),(-2.39,2.53),(4.03,7.3)]:
  if lo==-2.39:
   B(n,'stucco',((lo+hi)/2,5.947,1.27),(hi-lo,.27,2.54))
   B(n,'footwall',((lo+hi)/2,5.777,.43),(hi-lo,.15,.86))
  else:
   section(m,(1,0,0,1),lo,hi,5.812,2.54,(lo+.27,hi-.37,1.04,2.23),'stucco',.27)
 B(n,'stucco',(0,5.95,3.95),(14.6,.27,2.82))
 for z in [2.54,4.63,5.26]:B(n,'trim',(0,5.777,z),(14.6,.19,.082))
 for k,(dx,dy) in DOORS.items():
  side='night_entry_'+k
  door(m,dx)
  for x in [-.76,.76]:
   B(side,'trim',(dx+x,5.78,1.25),(.13,.41,2.50))
   B(side,'brick',(dx+x,6.10,1.125),(.12,.67,2.25))
  B(side,'trim',(dx,5.69,2.46),(1.55,.65,.14))
  for i in range(4):
   h=.046+i*.046;yc=dy-.22+i*.212
   B(side,'stair',(dx,yc,h/2),(1.49,.222,h));B(side,'paint',(dx,yc-.107,h+.001),(1.39,.022,.004))
  B(side,'stair',(dx,6.144,.092),(1.45,.64,.184))
  for x in [-.715,.715]:
   for yy,zz in [(dy-.18,.70),(dy+.43,.86)]:T(side,'steel',(dx+x,yy,zz-.70),(dx+x,yy,zz),.018,12)
   T(side,'iron',(dx+x,dy-.22,.71),(dx+x,dy+.59,.886),.026,14)
  for lane in [-.68,.64]:B(side,'exposed',(dx+lane,6.364,.99),(.05,.024,.185))
 for i,x in enumerate([-5.91,-4.76,-2.05,-.66,.77,2.08,4.51,6.06]):
  z=[2.92,3.68,2.89,3.51,2.86,3.54,3.01,3.66][i];w=.88+.094*(i%3)
  B(n,'iron',(x,5.797,z),(w+.11,.082,.92));B(n,'glass',(x,5.740,z),(w,.023,.82))
  B(n,'trim',(x,5.689,z-.465),(w+.22,.31,.06))
  B(n,'steel',(x,5.691,z),(.031,.07,.87));B(n,'steel',(x,5.690,z-.119),(w+.023,.069,.032))
  if i in (0,3,7):
   for j in range(7):B(n,'streak',(x,5.724,z+.26-j*.065),(w*.84,.014,.028))
 # Hardware and runner shelter with cast geometry, distinct from the gate light.
 n='night_canopy'
 for x in (-1.84,1.94):
  T(n,'steel',(x,4.15,0),(x,4.15,2.52),.038,17)
  B(n,'pedestal',(x,4.15,.077),(.21,.21,.154));T(n,'steel',(x,4.16,2.50),(x,5.52,2.65),.027,14)
 for j in range(16):
  x=-1.87+j*.241
  B(n,'iron',(x,4.78,2.57+j%2*.014),(.238,1.6,.042))
 B(n,'pine',(-.96,5.36,.45),(1.45,.33,.083))
 for x in (-1.43,-.54):T(n,'steel',(x,5.36,.07),(x,5.36,.41),.026,14)
 n='night_gate'
 for x in (4.72,6.56):
  B(n,'brick',(x,2.5,.922),(.29,.30,1.844));B(n,'stair',(x,2.50,1.87),(.35,.34,.087))
 for j in range(13):
  x=4.83+j*.139;T(n,'steel',(x,2.521,.12),(x,2.521,1.752),.012,10)
 for z in (.17,1.61):T(n,'iron',(4.79,2.521,z),(6.51,2.521,z),.023,13)
 for j in range(10):
  x=4.75-.039*j;T(n,'steel',(x,2.468,.99-.011*abs(j-4)),(x-.042,2.468,.981-.011*abs(j-4)),.009,11)
 for step in (0,1):
  x=4.41-.34*step;B(n,'watch',(x,2.523,1.47-.018*step),(.29,.025,.166));T(n,'iron',(x-.089,2.50,1.48),(x+.093,2.50,1.48),.007,9)
 # Old doorway paint is material rather than UI; original apartment-like block without address or mapping.
 for x in [-5.64,5.60]:
  for j in range(20):
   yy=-2.10+j*.183;B('night_gravel_border','stair',(x,yy,.058),(.22,.176,.117))
  B('night_gravel_border','soil',(x*1.10,-.44,.018),(.92,3.39,.038))
  for j in range(43):
   xx=x*1.10+r.uniform(-.38,.38);yy=r.uniform(-2.09,1.16);h=r.uniform(.036,.16)
   Q('night_gravel_border','leaf',(xx-.031,yy,.022),(xx+.039,yy-.018,.022),(xx+.004,yy-.006,.022+h),(xx-.012,yy+.018,.025+h))
 for j in range(183):
  x=r.uniform(-7.12,7.12);y=r.uniform(-2.53,5.63);w=r.uniform(.014,.054);h=r.uniform(.015,.055)
  if abs(y-SEAM)<.11:continue
  Q('night_leaf_litter','damp_leaf',(x-w*.50,y,.011),(x,y-h*.72,.012),(x+w*.61,y-.002,.014),(x+.003,y+h*.63,.018))
 B('night_fixed_lamp','iron',(4.86,2.51,2.33),(.10,.092,.17))
 B('night_fixed_lamp','glass',(4.86,2.462,2.291),(.075,.03,.046))
 return m

def rolling(tag):
 m=Model();m.mat('fold','51636c',.89,0);m.mat('rubber','303638',.87,0);m.mat('metal','869095',.32,.68);m.mat('reflector','8c4a3e',.51,.10);m.mat('cloth_edge','6c797e',.87,0);m.mat('page','c3c4aa',.82,0);m.mat('graph','4d5b59',.86,0);m.mat('warm_w','bd8b52',.48,.15);m.mat('warm_e','a68159',.48,.12)
 B=m.box;T=m.tube;Q=m.quad
 n='night_empty_chair'
 for x in (-.26,.26):
  T(n,'metal',(x,-.266,.128),(x,.286,.156),.018,14)
  T(n,'metal',(x,.11,.14),(x,.23,.991),.018,18)
  T(n,'metal',(x,-.265,.128),(x,-.201,.56),.018,16)
  T(n,'metal',(x,-.195,.558),(x,.282,.59),.022,16)
  T(n,'rubber',(x,.251,.963),(x,.369,.98),.025,17)
  B(n,'reflector',(x,.266,.702),(.027,.018,.046))
 B(n,'rubber',(0,-.331,.123),(.376,.171,.035))
 for j in range(12):
  u=-.232+j*.0386
  for i in range(10):
   v=-.192+i*.039
   def p(x,y):return x,y,.519+.016*(x/.24)**2+.005*sin(y*13+x*7)
   Q(n,'cloth_edge' if i in (0,9) else 'fold',p(u,v),p(u+.039,v),p(u+.039,v+.039),p(u,v+.039))
   z=.550+i*.036
   def q(x,z):return x,.226-.033*cos(pi*x/.466)+.055*((z-.55)**1.11),z
   Q(n,'cloth_edge' if j in (0,11) else 'fold',q(u,z),q(u+.038,z),q(u+.038,z+.036),q(u,z+.036))
 for side in ['fl','fr','rl','rr']:
  node='night_side_'+side;r=.083 if side[0]=='f' else .132
  for rr,key,w in [(r,'rubber',.032),(r*.72,'metal',.035),(r*.25,'rubber',.048)]:
   T(node,key,(-w/2,0,0),(w/2,0,0),rr,26)
  for i in range(8):
   a=2*pi*i/8;T(node,'metal',(.024,0,0),(.022,.065*sin(a)*r/.132,.065*cos(a)*r/.132),.004,8)
 for key,x,y,z in LIT:
  for a in (-.23,.23):
   for b in (-.22,.21):B(key,'warm_w' if key.endswith('_w') else 'warm_e',(x+a,y-.124,z+b),(.418,.020,.387))
 # Page geometry is held in the same hand for both public views. The readable marks are granted only to Vera.
 B('night_nina_page','page',(0,0,0),(.241,.173,.005))
 if tag=='v':
  for j in range(6):
   y=-.069+j*.025
   B('night_nina_graph','graph',(-.006,y,.003),(.16,.0016,.0008))
  for (x,y),(xx,yy) in [((-.06,-.033),(.04,-.033)),((.04,-.033),(.04,.035)),((.04,.035),(.078,.046)),((-.06,.04),(-.035,.04))]:
   T('night_nina_graph','graph',(x,y,.0037),(xx,yy,.0037),.0025,8)
 # Practical visible in Asya's hand; light is a bounded world-space emitter, not a camera filter.
 n='night_hand_lamp'
 T(n,'rubber',(0,-.082,0),(0,.079,0),.026,16)
 T(n,'metal',(0,-.097,0),(0,-.0725,0),.035,18)
 T(n,'warm_e',(0,-.100,0),(0,-.096,0),.028,17)
 return m

def inject(path,windows):
 data=path.read_bytes();n=struct.unpack_from('<I',data,12)[0];g=json.loads(data[20:20+n]);tail=data[20+n:]
 lights=[]
 def practical(light,name,loc,parent=None):
  ext={'KHR_lights_punctual':{'light':len(lights)}};lights.append(light);o={'name':name,'translation':game(loc),'extensions':ext}
  k=len(g['nodes']);g['nodes'].append(o)
  if parent:g['nodes'][next(i for i,v in enumerate(g['nodes']) if v['name']==parent)].setdefault('children',[]).append(k)
  else:g['scenes'][0]['nodes'].append(k)
 if windows:
  for tag,x,y,z in LIT:practical(dict(type='point',color=[1,.72,.44],intensity=12.0,range=5.1),tag+'_emitter',(x,y-.30,z+.18),tag)
  # Small working lamp moves with the holder, toggles into shot, but does not flood the courtyard.
  practical(dict(type='point',color=[.70,.83,.97],intensity=2.1,range=2.15),'night_hand_lamp_emitter',(0,-.12,.025),'night_hand_lamp')
 else:
  practical(dict(type='point',color=[.60,.79,1],intensity=11.4,range=5.3),'night_gate_static_emitter',(4.83,2.40,2.27))
  practical(dict(type='point',color=[1,.84,.68],intensity=8.2,range=4.85),'night_canopy_static_emitter',(-.12,4.62,2.49))
 if windows:
  for mat in g['materials']:
   if mat.get('name') in ('warm_w','warm_e'):mat['emissiveFactor']=[.56,.274,.101] if mat['name']=='warm_w' else [.40,.213,.107]
 g['extensionsUsed']=['KHR_lights_punctual'];g['extensions']={'KHR_lights_punctual':{'lights':lights}}
 j=align(js(g),b' ');path.write_bytes(struct.pack('<III',0x46546c67,2,20+len(j)+len(tail))+struct.pack('<II',len(j),0x4e4f534a)+j+tail)

 # The two glass gates and open galleries are only in the static real courtyard.
 if not windows:
  from e08_gallery import pack
  pack(path)

def build_static(root=ROOT):
 base=Path(root)/V/'e08_night_court.glb';surface().emit(base);inject(base,False)
 from e08_courtyard_backing import build as finish_outer_district
 finish_outer_district(base,base)
 from e08_gate_mount import fit
 from tempfile import TemporaryDirectory
 with TemporaryDirectory(prefix='p52-e08-mount-') as name:
  mounted=Path(name)/'mounted.glb';fit(base,mounted);base.write_bytes(mounted.read_bytes())
 from e08_canopy_return import fit as mount_canopy_return
 mount_canopy_return(base,base)
 from e08_inhabited_galleries import fit as furnish_side_galleries
 furnish_side_galleries(base,base)
 from e08_porch_practical import fit as fit_porch_practical
 fit_porch_practical(base,base)
 from e08_gallery_workrooms import fit as furnish_workrooms
 furnish_workrooms(base,base)
 for tag in 'dvx':
  path=Path(root)/V/('e08_court_reels_'+tag+'.glb');rolling(tag).emit(path);inject(path,True)
if __name__=='__main__':build_static()
