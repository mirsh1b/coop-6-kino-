"""Private adjacent offices for E06.S04/S05. One live interviewer; a different,
role-private intercom in the second room. Saved prior orders select existing
host-only conditional image grants, never a texture containing both answers."""
from pathlib import Path
from math import sin,cos,pi
import struct,json
from PIL import Image,ImageDraw,ImageFont
from e03_court_model import Model,texture_from_set,align,js,ROOT
from e06_relief_square import V,palettes
from e02_street_reels import MODELS,rig,hand,write
from e04_balance import bake
from merge_unit import write as merge

def room(side):
 m=palettes(Model());s=1 if side=='d' else -1
 m.maps.update(wood=texture_from_set('oak-albedo'),wall=texture_from_set('plaster-albedo'))
 m.mat('woodgrain','a89780' if s==1 else 'a7a38e',.70,0,'wood');m.mat('plaster','c3b3a5' if s==1 else 'b1bdb7',.91,0,'wall')
 for n,h,r,k in [('putty','bbb7a7',.91,0),('lintel','798880',.76,0),('fabric','73796d',.99,0),('lamp','bba783',.37,.44),('frost','a9bdc1',.29,.21),('strip','d7cfb6',.72,0),('knob','455350',.50,.35),('page','dbd2b8',.94,0),('rule','94988b',.90,0),('case','6e7667' if s==1 else '777169',.88,0),('diode','94ad87',.33,.12)]:m.mat(n,h,r,k)
 n='interview_architecture';B=lambda mat,p,d:m.box(n,mat,p,d)
 B('woodgrain',(0,.10,-.074),(4,4.7,.148));B('plaster',(0,2.29,1.48),(4,.15,2.96));B('plaster',(0,-2.16,1.48),(4,.14,2.96))
 x=-1.92*s;B('plaster',(-x,.10,1.48),(.15,4.5,2.96))
 for yc,dy in [(-1.40,1.50),(1.72,1.10)]:B('plaster',(x,yc,1.48),(.14,dy,2.96))
 for z,h in [(.42,.84),(2.65,.62)]:B('plaster',(x,.26,z),(.14,1.76,h))
 for j in range(5):B('frost',(x+.045*s,-.62+j*.36+.17,1.59),(.026,.335,1.42))
 for j in range(6):B('lintel',(x+.072*s,-.63+j*.36,1.59),(.077,.025,1.51))
 for z in [.84,1.61,2.33]:B('putty',(x+.105*s,.26,z),(.095,1.91,.039))
 B('woodgrain',(x+.13*s,.28,.817),(.34,2.05,.052));B('lintel',(0,2.195,.089),(3.98,.034,.177))
 for xx in [-1.57,-1.19,1.26]:B('fabric',(xx,2.164,1.65),(.30,.056,1.18))
 for j in range(12):B('strip',(1.43*s,2.16,.27+j*.037),(.53,.040,.008))
 B('oak',(-1.03*s,2.02,.52),(.71,.31,1.02))
 for j in range(3):B('woodgrain',(-1.03*s,1.84,.22+j*.303),(.662,.035,.275));B('steel',(-1.03*s,1.811,.23+j*.303),(.10,.024,.016))
 n='interview_desk';B('woodgrain',(0,.25,.751),(1.65,.90,.074))
 for x in [-.73,.73]:
  for y in [-.12,.62]:
   B('lintel',(x,y,.365),(.046,.044,.712));B('rubber',(x,y,.023),(.057,.053,.041))
 B('case',(-.08,.04,.790),(.346,.265,.004))
 # Single blank, paper-coloured form, waiting for the decision in the next scene.
 n='interview_unsigned_form';B('page',(-.08,.03,.794),(.320,.226,.003))
 for j in range(4):B('rule',(-.093,.079-.032*j,.796),(.185 if j==3 else .243,.0012,.0007))
 B('case',(-.08,.145,.795),(.049,.009,.006))
 n='interview_pen';m.tube(n,'knob',(.133,-.075,.801),(.155,.052,.801),.0042,9);m.tube(n,'steel',(.155,.052,.801),(.156,.063,.801),.0035,9,.0007)
 n='interview_panel';B('knob',(.36,.44,.915),(.485,.064,.249));B('rubber',(.36,.44,.801),(.51,.21,.023))
 # The single-material surface is blank in this GLB. The host mounts ONE
 # private caption image after evaluating seat+saved order; ungranted images are never requested.
 n='inquiry_private_display';m.quad(n,'black',(.137,.405,.829),(.583,.405,.829),(.583,.405,1.011),(.137,.405,1.011),[(0,1),(1,1),(1,0),(0,0)])
 n='interview_panel';B('diode',(.569,.400,1.025),(.012,.006,.003))
 for i in range(8):B('rubber',(.161+i*.015,.400,1.027),(.009,.005,.003))
 n='interview_lamp';xx=-.63;yy=.55;m.tube(n,'lamp',(xx,yy,.798),(xx,yy,.815),.090,20);m.tube(n,'steel',(xx,yy,.815),(xx,yy,1.18),.009);m.tube(n,'lamp',(xx,yy,1.17),(xx+.11,yy-.045,1.23),.010);m.tube(n,'case',(xx+.11,yy-.045,1.23),(xx+.12,yy-.06,1.177),.036,16,.077)
 return m

def inspector(root):
 # Purpose-built lightweight frame fitted around the rest-pose eyes and fully bound to the existing head, not floating world-space glasses.
 raw=(root/(V+'actor17.glb')).read_bytes();jj=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+jj]);buf=bytearray(raw[28+jj:]);mw=Model();m='frame';n='inquiry_spectacles'
 for s in [-1,1]:
  def vertex(k):
   t=2*pi*k/22;return (s*.030+.026*cos(t),-(.126-.005*cos(t)**2),1.308+.016*sin(t))
  for k in range(22):mw.tube(n,m,vertex(k),vertex(k+1),.0014,6)
  mw.tube(n,m,(s*.054,-.120,1.308),(s*.070,-.049,1.310),.0016,7);mw.tube(n,m,(s*.07,-.049,1.31),(s*.066,-.029,1.291),.0016,7)
 mw.tube(n,m,(-.006,-.124,1.314),(.006,-.124,1.314),.0014,7)
 body=mw.mesh[n][m];joint=g['skins'][0]['joints'].index(next(i for i,node in enumerate(g['nodes']) if node.get('name')=='head'))
 def acc(vals,fmt,n,typ,comp,target):
  i=len(g['bufferViews']);loc=len(buf);flat=[f for q in vals for f in q];payload=struct.pack('<'+str(len(flat))+fmt,*flat);buf.extend(align(payload));g['bufferViews'].append(dict(buffer=0,byteOffset=loc,byteLength=len(payload),target=target));v=dict(bufferView=i,componentType=comp,count=len(vals),type=typ)
  if typ=='VEC3':v.update(min=list(map(min,zip(*vals))),max=list(map(max,zip(*vals))))
  g['accessors'].append(v);return len(g['accessors'])-1
 mat=len(g['materials']);g['materials'].append(dict(name='tempered_graphite',pbrMetallicRoughness=dict(baseColorFactor=[.021,.031,.033,1],roughnessFactor=.40,metallicFactor=.55)))
 for v in g['materials'][:-1]:
  key=v['name'];fac=[.53,.61,.55,1] if 'casualsuit' in key else [.49,.42,.36,1] if 'braid' in key else [.69,.63,.58,1] if 'eyebrow' in key else None
  if fac:v['pbrMetallicRoughness']['baseColorFactor']=fac
 pp=dict(attributes=dict(POSITION=acc(body.p,'f',3,'VEC3',5126,34962),NORMAL=acc(body.n,'f',3,'VEC3',5126,34962),JOINTS_0=acc([(joint,0,0,0)]*len(body.p),'B',4,'VEC4',5121,34962),WEIGHTS_0=acc([(1,0,0,0)]*len(body.p),'f',4,'VEC4',5126,34962)),indices=acc([(x,) for x in body.i],'H',1,'SCALAR',5123,34963),material=mat)
 idx=len(g['nodes']);g['nodes'].append(dict(mesh=len(g['meshes']),skin=0,name=n));g['meshes'].append(dict(name=n,primitives=[pp]));g['nodes'][g['scenes'][0]['nodes'][0]]['children'].append(idx)
 g['buffers'][0]['byteLength']=len(buf);g['asset']['generator']='Patrol 52 original fictional inspector: CC0 source actor17 with fitted head-bound glasses';b=align(js(g),b' ');(root/(V+'e06_inspector.glb')).write_bytes(struct.pack('<III',0x46546c67,2,28+len(b)+len(buf))+struct.pack('<II',len(b),0x4e4f534a)+b+struct.pack('<II',len(buf),0x004e4942)+buf)

def records(root):
 for suffix,subtitle in [('stop','«Всем стоп»'),('continue','«Продолжайте перенос»'),('v','Отметка ответа')]:
  im=Image.new('RGB',(640,400),'#2d3e40');d=ImageDraw.Draw(im);normal='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';bold=normal.replace('.ttf','-Bold.ttf')
  for x in range(40,610,32):d.line((x,170,x,252),fill=(59,77,78),width=1)
  for y in [170,191,212,233,251]:d.line((34,y,606,y),fill=(59,77,78),width=1)
  d.text((34,30),'Личный канал • '+('02' if suffix=='v' else '01'),font=ImageFont.truetype(normal,29),fill='#b9cac5');d.text((34,79),'20:16',font=ImageFont.truetype(bold,55),fill='#e8dfc7')
  for j in range(0,164):
   zz=int(2+28*abs(sin(j*.131)**2*sin(j*.327))*abs(sin(j*.48)));x=39+3.45*j;d.line((x,209-zz,x,209+zz),fill='#b7c9b8',width=2)
  d.text((34,282),subtitle,font=ImageFont.truetype(bold,35),fill='#e3decc');im.save(root/(V+'portraits/e06_record_'+suffix+'.webp'),'WEBP',lossless=True)

def create(root=ROOT):
 root=Path(root);attrs={};inspector(root);records(root)
 for s,r,n in [('d','denis',9),('v','vera',10)]:
  mod=V+f'e06_inquiry_{s}.glb';room(s).emit(root/mod);a={};q=rig([(0,0,-.50,178),(5,0,-.50,178),(16,0,-.50,178)],[(0,3,-7,0),(1.8,11,-11,0),(5,13,-8,0),(7.2,0,5,0),(11,3,7,0),(13,8,-2,0),(16,17,0,0)])
  # Both hands stay on the hero's own side of the table. The interviewer never reaches for the page.
  hand(q,'r',[[0,.20,-.26,.87,0],[6,.20,-.26,.87,0],[11,.14,-.20,.85,.58],[13.2,.15,-.161,.827,.91],[16,.152,-.143,.824,1]],[[0,.04],[13,.12],[16,.15]])
  q['hands']['r']['pad']='palm_locked';q['drop']=[[0,0],[11,0],[13,-.040],[14.6,-.144],[16,-.154]];q['spine']=[[0,0,0,0],[11,0,0,0],[13,0,0,0],[14.6,0,0,0],[16,0,0,0]];a[r]=q
  if s=='d':
   z=rig([(0,-.14,1.08,-7),(5.5,-.14,1.08,-7),(10,-.14,1.08,-7),(16,-.14,1.08,-7)],[(0,4,0,0),(2.1,10,-7,1),(4,-2,3,0),(6,3,-1,0),(9,9,13,0),(11,0,2,0),(14,6,-3,0),(16,5,0,0)])
   z['costume']='everyday';hand(z,'l',[[0,.08,.82,.97,.12],[3,.08,.82,.97,.12],[5.3,.12,.77,1.01,.75],[8.5,.15,.71,.99,.90],[10,.10,.81,.97,.30],[16,.10,.82,.97,.18]],[[0,.09],[16,.09]]);a['inspector']=z
  for x in a.values():bake(x,16)
  c0=.012 if s=='d' else .034;z0=1.52 if s=='d' else 1.50
  cam=[[0,c0,-.278,z0,.568,.40,1.025,24],[1.3,c0,-.278,z0,.40,.405,.935,26],[4.2,c0,-.27,z0,.35,.405,.922,29],[6,c0,-.273,z0,.35,.405,.922,28],[7.9,c0,-.28,z0,-.14 if s=='d' else .46,1.08 if s=='d' else .402,1.52 if s=='d' else .966,25],[10.4,c0,-.28,z0,-.14 if s=='d' else .38,1.08 if s=='d' else .403,1.50 if s=='d' else .95,25],[13,c0,-.28,z0,.12,-.06,.813,22],[16,0 if s=='d' else .025,-.29,z0,-.08,.03,.795,24]]
  clip=V+f'clips/ce06s04p{n:02}.json';write(root/clip,dict(version=1,clock='shot',baked=True,duration=16,camera=cam,actors=a,props={}))
  orig=[dict(visibility=r,node='inquiry_private_display',photo=V+'portraits/e06_record_'+suffix+'.webp',**({'when':{'eq':['flag.order.06',suffix]}} if s=='d' else {})) for suffix in (['stop','continue'] if s=='d' else ['v'])]
  attrs[f'E06.S04.P{n:02}']=dict(set='office',setup='measured',model=mod,cast=[dict(role=id,model=V+('e06_inspector' if id=='inspector' else MODELS[id])+'.glb') for id in a],clip=clip,portraits=orig)
 merge(root,'E06',dict(schema=1,shots=attrs),attrs)
if __name__=='__main__':create()
