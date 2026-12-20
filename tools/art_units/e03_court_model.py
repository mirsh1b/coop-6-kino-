"""Original civic courtyard, measured in Blender metres. Deterministic GLB, no network.
The baked backdrop is grouped by surface, not by brick. Private role documents
live in separate files; loading the backdrop alone never reveals either insert.
"""
from pathlib import Path
from collections import defaultdict
from math import sin,cos,pi,sqrt
import io,json,struct,random
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[2]
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def plus(a,b):return tuple(x+y for x,y in zip(a,b))
def mul(a,q):return tuple(x*q for x in a)
def unit(a):return mul(a,1/sqrt(sum(x*x for x in a)))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def game(a):return a[0],a[2],-a[1]
def js(o):return json.dumps(o,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()
def align(b,p=b'\0'):return b+p*((-len(b))%4)
def linear(h):
 a=[int(h[i:i+2],16)/255 for i in (0,2,4)]
 return [(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in a]+[1]
class Surface:
 def __init__(self):self.p=[];self.n=[];self.uv=[];self.i=[]
 def face(self,ps,uv=None):
  normal=game(unit(cross(sub(ps[1],ps[0]),sub(ps[2],ps[0]))));k=len(self.p)
  if uv is None:
   a=unit(sub(ps[1],ps[0]));b=unit(cross(unit(cross(sub(ps[1],ps[0]),sub(ps[2],ps[0]))),a))
   uv=[(sum(x*y for x,y in zip(v,a))*.83,sum(x*y for x,y in zip(v,b))*.83) for v in ps]
  self.p.extend(game(v) for v in ps);self.n.extend([normal]*len(ps));self.uv.extend(uv)
  for j in range(1,len(ps)-1):self.i.extend((k,k+j,k+j+1))
class Model:
 def __init__(self):self.mesh=defaultdict(lambda:defaultdict(Surface));self.mats={};self.maps={}
 def mat(self,key,h,r=.72,m=0,tex=None):self.mats[key]=(linear(h),r,m,tex)
 def quad(self,o,m,a,b,c,d,uv=None):self.mesh[o][m].face([a,b,c,d],uv)
 def box(self,o,m,p,d):
  x,y,z=p;a,b,c=[v/2 for v in d]
  vs=[(x+i*a,y+j*b,z+k*c) for k in (-1,1) for j in (-1,1) for i in (-1,1)]
  for face in [(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)]:self.mesh[o][m].face([vs[i] for i in face])
 def tube(self,o,m,a,b,r,n=10,r2=None):
  axis=unit(sub(b,a));u=unit(cross(axis,(0,0,1) if abs(axis[2])<.9 else (0,1,0)));v=cross(axis,u)
  ends=[[plus(p,plus(mul(u,s*cos(j*2*pi/n)),mul(v,s*sin(j*2*pi/n)))) for j in range(n)] for p,s in [(a,r),(b,r if r2 is None else r2)]]
  self.mesh[o][m].face(ends[0][::-1]);self.mesh[o][m].face(ends[1])
  for j in range(n):self.quad(o,m,ends[0][j],ends[0][(j+1)%n],ends[1][(j+1)%n],ends[1][j])
 def emit(self,path):
  g=dict(asset={'version':'2.0','generator':'Patrol52 original civic set'},scene=0,scenes=[{'nodes':[]}],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[],buffers=[{}]);out=bytearray()
  def blob(data,target=None):
   start=len(out);out.extend(align(data));g['bufferViews'].append(dict(buffer=0,byteOffset=start,byteLength=len(data),**({'target':target} if target else {})));return len(g['bufferViews'])-1
  def acc(v,fmt,n,typ,target):
   f=[x for q in v for x in q];data=struct.pack('<'+str(len(f))+fmt,*f)
   t={'bufferView':blob(data,target),'componentType':typ,'count':len(v),'type':{1:'SCALAR',2:'VEC2',3:'VEC3'}[n]}
   if n==3 and target==34962:t.update(min=list(map(min,zip(*v))),max=list(map(max,zip(*v))))
   g['accessors'].append(t);return len(g['accessors'])-1
  mids={}
  def material(name):
   if name not in mids:
    col,rough,metal,tex=self.mats[name];pbr=dict(baseColorFactor=col,metallicFactor=metal,roughnessFactor=rough)
    if tex:
     imgs=g.setdefault('images',[]);ts=g.setdefault('textures',[]);idx=len(ts);mime,data=self.maps[tex];imgs.append(dict(name=tex,mimeType=mime,bufferView=blob(data)));ts.append({'source':len(imgs)-1});pbr['baseColorTexture']={'index':idx}
    mids[name]=len(g['materials']);g['materials'].append(dict(name=name,pbrMetallicRoughness=pbr))
   return mids[name]
  for node,surfs in self.mesh.items():
   prim=[]
   for name,s in surfs.items():
    indices=acc([(x,) for x in s.i],'I' if len(s.p)>65535 else 'H',1,5125 if len(s.p)>65535 else 5123,34963)
    prim.append(dict(attributes=dict(POSITION=acc(s.p,'f',3,5126,34962),NORMAL=acc(s.n,'f',3,5126,34962),TEXCOORD_0=acc(s.uv,'f',2,5126,34962)),indices=indices,material=material(name)))
   g['scenes'][0]['nodes'].append(len(g['nodes']));g['nodes'].append(dict(name=node,mesh=len(g['meshes'])));g['meshes'].append(dict(name=node,primitives=prim))
  g['buffers'][0]['byteLength']=len(out);j=align(js(g),b' ');path.write_bytes(struct.pack('<III',0x46546c67,2,28+len(j)+len(out))+struct.pack('<II',len(j),0x4e4f534a)+j+struct.pack('<II',len(out),0x004e4942)+out)
def texture_from_set(key):
 raw=(ROOT/'assets/visual/set01.glb').read_bytes();size=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+size]);im=next(x for x in g['images'] if x['name']==key);v=g['bufferViews'][im['bufferView']];off=28+size+v.get('byteOffset',0)
 image=Image.open(io.BytesIO(raw[off:off+v['byteLength']]));image.thumbnail((512,512));buf=io.BytesIO();image.convert('RGB').save(buf,format='JPEG',quality=84,optimize=True);return ('image/jpeg',buf.getvalue())
def base():
 w=Model();w.maps.update(timber=texture_from_set('oak-albedo'),render=texture_from_set('plaster-albedo'))
 for key,hexcode,r,m,tex in [('wall','dfd6bf',.86,0,'render'),('oak','d6b895',.65,0,'timber'),('court','787e77',.91,0,None),('joint','595b55',.93,0,None),('paint','c6bd92',.88,0,None),('gate','2c6555',.58,.44,None),('edge','77948b',.48,.46,None),('steel','8a9693',.42,.66,None),('hinge','404e4c',.48,.55,None),('roof','61796e',.67,.24,None),('shade','414e50',.83,0,None),('glass','5a7880',.29,.49,None),('brick','997961',.91,0,None),('fabric','95734d',.87,0,None),('slip','d5d1b3',.78,0,None)]:
  w.mat(key,hexcode,r,m,tex)
 o='court_built';box=lambda m,p,d:w.box(o,m,p,d);bar=lambda m,a,b,r,n=8:w.tube(o,m,a,b,r,n)
 box('court',(0,1,-.122),(34,31,.244));rnd=random.Random(5283)
 for y in range(-10,16,3):box('joint',(0,y,.001),(33,.012,.002))
 for x in range(-15,16,3):box('joint',(x,1,.001),(.012,30,.002))
 for x in (-5.9,5.9):box('paint',(x,2,.002),(.065,13,.002))
 for y in (-4.5,8.5):box('paint',(0,y,.002),(11.85,.065,.002))
 for i in range(36):
  a=i*2*pi/36;b=(i+1)*2*pi/36
  w.quad(o,'paint',*( (r*cos(t),1.9+r*sin(t),.004) for r,t in ((1.38,a),(1.44,a),(1.44,b),(1.38,b))))
 # Fenestrated brick/plaster school elevation; mullions and recessed panes.
 box('wall',(0,9.12,2.77),(30,.52,5.54));box('brick',(0,8.82,.38),(30,.10,.76))
 for k in range(15):
  x=-13.6+k*1.94;box('hinge',(x,8.79,3.04),(1.62,.13,2.4));box('glass',(x,8.705,3.04),(1.51,.045,2.26))
  for zz in (1.87,2.65,4.2):box('edge',(x,8.66,zz),(1.66,.08,.063))
  for xx in (x-.77,x,x+.77):box('edge',(xx,8.66,3.04),(.05,.08,2.35))
  box('steel',(x,8.64,1.81),(1.79,.27,.055))
 for i in range(49):
  x=rnd.uniform(-13.8,13.8);z=rnd.choice((.12,.31,.52,.67));box('joint',(x,8.757,z),(rnd.uniform(.06,.32),.004,.012))
 # A covered assembly corner. Dozens of corrugation ridges share one draw per finish.
 for x in (-6.5,-4.55,-2.6):
  bar('edge',(x,5.14,0),(x,5.14,2.7),.052,12);bar('edge',(x,7.69,0),(x,7.69,3.04),.052,12);bar('steel',(x,5.14,2.54),(x,7.69,2.88),.045)
 for i in range(44):
  x=-6.82+i*.109;z1=2.74+(i%2)*.034;z2=3.08+(i%2)*.034;d=.109
  w.quad(o,'roof',(x,4.91,z1),(x+d,4.91,2.74+((i+1)%2)*.034),(x+d,7.95,3.08+((i+1)%2)*.034),(x,7.95,z2))
 for y in (5.84,7.06):
  box('oak',(-4.65,y,.47),(3.34,.32,.07))
  for x in (-6.02,-3.28):box('gate',(x,y,.23),(.1,.30,.46))
 # Green gate: clear passage in the centre, hinges/stop/latch as real relief.
 for x in (-5.8,-1.7,1.2,5.8):
  box('gate',(x,3.85,.93),(.105,.105,1.86));box('edge',(x,3.85,1.875),(.123,.123,.032))
 for lo,hi in ((-5.8,-1.7),(1.2,5.8)):
  for z in (.18,1.46):bar('gate',(lo,3.85,z),(hi,3.85,z),.029,12)
  for j in range(1,round((hi-lo)/.13)):
   x=lo+j*.13;bar('gate',(x,3.85,.15),(x,3.85,1.61),.012,8)
 for z in (.43,1.29):bar('steel',(-1.70,3.77,z),(-1.70,3.77,z+.115),.027,12)
 # Leaning folding chairs at midground are distinct from the performer's carried set.
 def chair(node,x,y,h):
  for xx in (x-.205,x+.205):
   w.tube(node,'steel',(xx,y-.21,0),(xx,y+.16,.87),.015,10);w.tube(node,'steel',(xx,y+.23,0),(xx,y-.15,.445),.015,10)
   w.tube(node,'hinge',(xx-.016,y+.01,.39),(xx+.016,y+.01,.39),.029,12)
  w.box(node,'oak',(x,y,.446),(.456,.383,.038));w.box(node,'oak',(x,y+.135,.742),(.446,.042,.192));w.box(node,'edge',(x,y+.15,.849),(.449,.046,.014))
 for x in (-1.63,-1.04,-.45,.14):chair(o,x,1.74,0)
 # An adjustable lectern with captive microphone arm and weighted foot.
 x,y=1.77,2.47;box('hinge',(x,y,.045),(.48,.41,.09));bar('steel',(x,y,.08),(x,y,1.09),.041,16);box('oak',(x,y,1.13),(.71,.42,.056));bar('hinge',(x+.16,y+.11,1.16),(x+.15,y+.18,1.36),.012);bar('hinge',(x+.15,y+.18,1.36),(x+.05,y+.12,1.44),.014,12);bar('shade',(x+.05,y+.12,1.44),(x+.015,y+.106,1.455),.025,16)
 # Private surface grants overlay neutral paper stocks, not different public geometry.
 for x in (-1.63,-1.04):box('slip',(x,1.723,.473),(.301,.199,.011))
 # Carried folded stack local to its physical handle, with straps, sliding hinges and rubber feet.
 o='court_bundle'
 for i in range(3):
  y=(i-1)*.056
  for x in (-.20,.20):
   w.tube(o,'steel',(x,y,-.55),(x,y+.03,.20),.015,12);w.tube(o,'hinge',(x,y,-.57),(x,y,-.52),.019,12)
   w.tube(o,'steel',(x,y+.02,-.48),(x,y-.025,.01),.014,10)
  w.box(o,'oak',(0,y,-.13),(.417,.038,.37));w.box(o,'oak',(0,y+.021,.124),(.422,.038,.137))
 for x in (-.107,.107):w.box(o,'fabric',(x,0,-.17),(.038,.182,.027))
 w.tube(o,'hinge',(-.18,0,.225),(.18,0,.225),.016,12)
 # A borrowed portable floor section has five irregular boards on two battens.
 o='court_deck'
 for k in range(5):w.box(o,'oak',(0,(k-2)*.072,0),(1.54,.069,.037))
 for x in (-.58,.58):
  w.box(o,'steel',(x,0,-.041),(.055,.366,.042))
  for k in (-2,-1,0,1,2):w.tube(o,'hinge',(x,k*.072,.018),(x,k*.072,.021),.009,8)
 o='court_register';w.box(o,'shade',(0,0,0),(.204,.032,.271));w.box(o,'slip',(0,-.002,0),(.196,.031,.264))
 w.box(o,'gate',(0,-.019,0),(.203,.005,.268));w.box(o,'oak',(-.076,-.023,0),(.022,.007,.268))
 return w
def insert(seat):
 w=Model();w.mat('board','615a4d');w.mat('paper','ffffff',.86,0,'original_print')
 fontbase=Path('/usr/share/fonts/truetype/dejavu');bold=fontbase/'DejaVuSansCondensed-Bold.ttf';reg=fontbase/'DejaVuSans.ttf'
 if not bold.is_file() or not reg.is_file():raise RuntimeError('Install DejaVu Sans per art/DejaVu-LICENSE.txt')
 # Draw only the selected seat's actual, diegetic printed prop. Ink and paper, no HUD.
 def paper(n,width,height,lines):
  im=Image.new('RGB',(width,height),(239,232,206));d=ImageDraw.Draw(im);w0,h0=width,height
  for x in range(8,28,9):d.rectangle((x,x,w0-x-1,h0-x-1),outline=(108,128,112),width=2)
  for txt,size,y,weight in lines:
   f=ImageFont.truetype(str(bold if weight else reg),size);d.text((w0/2,y),txt,font=f,anchor='mm',fill=(37,58,56))
  file=io.BytesIO();im.save(file,'JPEG',quality=91,subsampling=0);w.maps[n]=('image/jpeg',file.getvalue())
 if seat=='d':
  # Both certificates occupy separate seats; one is not reskinned twice.
  for i,name in enumerate(('А. К.','И. П.')):
   key='printed_'+str(i);paper(key,768,512,[('ГРАМОТА',70,105,1),(name,67,226,1),('I МЕСТО',49,369,0)])
   w.mat(key,'ffffff',.86,0,key);x=(-1.63,-1.04)[i];y=1.723;z=.479
   w.quad('court_record_'+str(i),key,(x-.148,y-.098,z),(x+.148,y-.098,z),(x+.148,y+.098,z),(x-.148,y+.098,z),[(0,1),(1,1),(1,0),(0,0)])
 else:
  key='printed_call';paper(key,768,512,[('ОБЪЯВЛЕНИЕ',59,120,1),('ПОБЕДИТЕЛЬ',75,235,1),('ОДИН',83,345,1)])
  w.mat(key,'ffffff',.86,0,key);x,y,z=1.77,2.38,1.161;a=.178;b=.122
  w.quad('court_call',key,(x-a,y-b,z),(x+a,y-b,z),(x+a,y+b,z),(x-a,y+b,z),[(0,1),(1,1),(1,0),(0,0)])
 return w
if __name__=='__main__':
 p=ROOT/'assets/visual';base().emit(p/'e03_court.glb')
 for seat in ('d','v'):insert(seat).emit(p/('e03_court_'+seat+'.glb'))
