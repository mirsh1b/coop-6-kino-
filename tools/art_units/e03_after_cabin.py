"""Original E03 closing cab: empty side apertures, hand-flattened hinged paper and two private physical costume inserts. Does not import E04's street, occupants or paperwork."""
from pathlib import Path
from io import BytesIO
from math import sin,cos,pi
import json,struct
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from e03_court_model import Model,align,js
from e02_street_reels import ROOT,MODELS,tr,hand,write
from e04_final_cabin import seat
from e04_reels import at
from merge_unit import write as merge
V='assets/visual/'

def loose_radio(m,root):
 src=(root/V/'e04_cabin.glb').read_bytes();jlen=struct.unpack_from('<I',src,12)[0];g=json.loads(src[20:20+jlen]);bin0=28+jlen
 def read(i):
  a=g['accessors'][i];b=g['bufferViews'][a['bufferView']];dtype={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']];dim={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']];sz=np.dtype(dtype).itemsize;return np.ndarray((a['count'],dim),dtype=dtype,buffer=src,offset=bin0+b.get('byteOffset',0)+a.get('byteOffset',0),strides=(b.get('byteStride',dim*sz),sz))
 # Reuse only the handheld municipal radio, with no E04 geometry, scenery, papers or fabrics.
 cab=[(next(n for n in g['nodes'] if n['name']=='e04_cab_radio'),False,'cab_hand_radio')]
 for n,rotate,nm in cab:
  for p in g['meshes'][n['mesh']]['primitives']:
   mat=g['materials'][p['material']];name=mat['name'];key='car_'+name.replace('.','_');pbr=mat['pbrMetallicRoughness'];assert 'baseColorTexture' not in pbr
   m.mats[key]=(pbr.get('baseColorFactor',[1,1,1,1]),pbr.get('roughnessFactor',1),pbr.get('metallicFactor',1),None);geom=m.mesh[nm][key];idx=len(geom.p);pts=read(p['attributes']['POSITION']).copy();norm=read(p['attributes']['NORMAL']).copy();
   geom.p.extend(map(tuple,pts.tolist()));geom.n.extend(map(tuple,norm.tolist()));geom.i.extend((read(p['indices'])[:,0].astype(int)+idx).tolist());geom.uv.extend(map(tuple,read(p['attributes']['TEXCOORD_0']).tolist()) if 'TEXCOORD_0' in p['attributes'] else [(0,0)]*len(pts))


def opened_ground(root):
 src=(root/V/'e03_park_car.glb').read_bytes();l=struct.unpack_from('<I',src,12)[0];g=json.loads(src[20:20+l]);bb=src[20+l:];count=0
 for n in g['nodes']:
  if n['name'] not in ('court_park_leftdoor','court_park_rightdoor'):continue
  mesh=g['meshes'][n['mesh']];prim=mesh['primitives'];keep=[p for p in prim if g['materials'][p['material']]['name']!='clear_glass'];assert len(prim)-len(keep)==1;count+=1;mesh['primitives']=keep
 assert count==2;j=align(js(g),b' ');(root/V/'e03_park_air.glb').write_bytes(struct.pack('<III',0x46546c67,2,20+len(j)+len(bb))+struct.pack('<II',len(j),0x4e4f534a)+j+bb)

def xy(x,y):return (-3.15+y+3.03,-1.80-x-4.425)
def aligned(a,p,cam):
 for r,actor in a.items():
  for v in actor['root']:v[1:3]=xy(*v[1:3]);v[3]-=90
  s=-1 if r=='denis' else 1;rv=actor['root'][0];actor['root'].extend([[10,*rv[1:]],[13,*rv[1:3],6*s]])
  for h in actor['hands'].values():
   for row in h['keys']:row[1:3]=xy(*row[1:3])
  for ft in actor['feet'].values():
   for row in ft:row[1:3]=xy(*row[1:3])
 for name,v in p.items():
  if 'transform' not in v:continue
  for row in v['transform']:row[1:3]=xy(*row[1:3]);row[6]-=90
 for row in cam:row[1:3]=xy(*row[1:3]);row[4:6]=xy(*row[4:6]);
 for name,angle in [('court_park_leftdoor',42),('court_park_rightdoor',-42)]:p[name]=tr((0,0,0,0,0,0,angle),(13,0,0,0,0,0,angle))
def grant(path,side,root):
 m=Model();loose_radio(m,root);m.mat('pulp','e5d7b6',.89,0);m.mat('foldshadow','c3b79a',.91,0);m.mat('ink','6a7569',.85,0);m.mat('paint','75987a',.84,0);m.mat('cotton','a5a9a0',.98,0);m.mat('hem','758681',.97,0)
 # This diploma belongs to this episode. Print UVs meet across the physical opening crease.
 im=Image.new('RGB',(800,530),(226,216,190));d=ImageDraw.Draw(im);f=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf',s);d.rectangle((20,20,780,510),outline=(93,110,89),width=4);d.rectangle((31,31,769,499),outline=(151,150,119),width=2);d.text((400,150),'БЛАГОДАРНОСТЬ',anchor='mm',font=f(63),fill=(62,83,74));
 for y,sz in [(258,315),(282,370),(306,311)]:d.line((400-sz/2,y,400+sz/2,y),fill=(144,141,118),width=4)
 b=BytesIO();im.save(b,'JPEG',quality=84);m.maps['court_thanks_print']=('image/jpeg',b.getvalue());m.mat('official','ffffff',.89,0,'court_thanks_print')
 # Horizontal sheet in the lap, 240×162mm. Last 28 mm bends independently along its real hinge.
 for n,a,h,u,v in [('thank_sheet',-.12,.092,0,.88333),('thank_edge',0,.028,.88333,1)]:
  m.box(n,'pulp',((a+h)/2,0,0),(h-a,.162,.0015));m.quad(n,'official',(a,-.081,.001),(h,-.081,.001),(h,.081,.001),(a,.081,.001),[(u,1),(v,1),(v,0),(u,0)])
 if side=='d':
  # A broken, irregular daub on a corresponding 40mm patch of the right cuff, not a floating icon.
  for j,(xx,zz,r) in enumerate([(-.016,-.002,.0020),(-.010,-.001,.0023),(-.004,.000,.0022),(.003,.003,.0019),(.010,.004,.0014)]):m.tube('sleeve_paint','paint',(xx,0,zz),(xx+.0046,-.00015,zz+.0014),r,7)
 else:
  # Three folded pieces sharing their cloth vertices, with an uneven hem and one crisp turned corner.
  p1=(-.026,0,-.013);p2=(.035,-.006,.002);p3=(.006,-.008,.037);p4=(-.015,-.004,.014);p5=(.008,-.011,.020)
  for a,b0,c,mat in [(p1,p2,p5,'cotton'),(p2,p3,p5,'cotton'),(p3,p4,p5,'hem'),(p1,p5,p4,'cotton')]:m.mesh['handkerchief_corner'][mat].face([a,b0,c]);m.mesh['handkerchief_corner'][mat].face([a,c,b0]);
  m.tube('handkerchief_corner','hem',p2,p3,.0013,6);m.tube('handkerchief_corner','cotton',p3,p4,.0011,6)
 m.mat('tray','36403f',.90,0);m.box('park_console_tray','tray',(-3.151,-1.758,.608),(.140,.165,.016));
 m.emit(path);d=path.read_bytes();l=struct.unpack_from('<I',d,12)[0];g=json.loads(d[20:20+l]);bb=d[20+l:];next(n for n in g['nodes'] if n['name']=='cab_hand_radio')['extras']={'stageReplaces':'vera:radio'}
 j=align(js(g),b' ');path.write_bytes(struct.pack('<III',0x46546c67,2,20+len(j)+len(bb))+struct.pack('<II',len(j),0x4e4f534a)+j+bb)

def choreo(side):
 # Same two occupied seats, no observer or private questionnaire represented in the geometry.
 de=seat('denis',[(0,10,3,0),(1.6,14,7,0),(2.82,21,5,-1),(3.73,22,6,0),(4.5,15,12,1),(6.1,3,19,0),(8.2,0,17,-1),(10.2,-2,18,-1),(12.2,1,6,0),(13,1,6,0)],[(0,4,0,0),(2.8,11,-4,2),(4.6,9,-3,1),(7.7,3,3,0),(10.5,2,2,0),(13,3,0,0)],-.52)
 ve=seat('vera',[(0,3,-7,0),(1.2,0,-13,-1),(3.0,12,-5,0),(5,18,-8,0),(6.2,4,-10,0),(8.6,8,-17,-1),(10.7,3,-17,0),(13,-1,-5,0)],[(0,3,-3,0),(2.52,5,-4,0),(5.4,11,-7,1),(6.77,7,-4,0),(8.8,3,-5,0),(11,4,-2,0),(13,2,0,0)],-.47)
 a={'denis':de,'vera':ve};q=[(0,-4.223,-3.39,.814),(1.2,-4.220,-3.38,.829),(2.82,-4.207,-3.34,.870),(3.73,-4.204,-3.34,.866),(5.1,-4.209,-3.34,.851),(7.65,-4.248,-3.365,.820),(10.3,-4.259,-3.372,.804),(13,-4.259,-3.372,.801)];rad=[(0,-4.355,-2.77,1.083,0,0,0),(1.6,-4.355,-2.77,1.083,0,0,0),(2.44,-4.343,-2.786,1.077,-8,0,3),(3.45,-4.318,-2.847,1.017,-25,0,9),(4.93,-4.385,-2.933,.855,-56,0,19),(5.65,-4.453,-3.012,.702,-72,0,11),(6.24,-4.467,-3.031,.634,-90,0,6),(13,-4.467,-3.031,.634,-90,0,6)];
 q=[(t,x+.135,y,z+.016) for t,x,y,z in q];p={'cab_hand_radio':tr(*rad),'thank_sheet':tr(*q)};ts=sorted({i/8 for i in range(105)}|{1.60,2.44,2.82,3.10,3.38,3.73,4.93,5.65,6.24,6.65,7.65,10.3});ed=[];hh={k:[] for k in ('dl','dr','vl','vr')}
 for t in ts:
  x,y,z=at(q,t);xx,yy,zz,rx,ry,rz=at(rad,t);phi=at([(0,-54),(2.82,-54),(3.10,-36),(3.38,-17),(3.73,0),(13,0)],t)[0];ed.append([t,x+.092,y,z,0,phi,0]);theta=phi*pi/180;offset=.024
  hh['dl'].append([t,x-.106,y-.034,z+.006,1]);hh['dr'].append([t,x+.092+offset*cos(theta),y-.017+at([(0,-.034),(2.82,-.041),(3.73,.048),(5.1,.048),(7.65,0),(13,-.028)],t)[0],z-offset*sin(theta)+.013,1]);hh['vr'].append([t,xx+.01,yy-.01,zz+.008,at([(0,.68),(1.6,1),(6.24,1),(6.65,0),(13,0)],t)[0]]);hh['vl'].append([t,-4.172+at([(0,0),(4,.01),(7,-.015),(10.3,-.011),(13,0)],t)[0],-2.485,.82,1]);
 for who,obj in [('d',de),('v',ve)]:
  for h in 'lr':hand(obj,h,hh[who+h],[[0,.40],[2.82,.48],[3.73,.34],[5.65,.53],[6.24,.42],[6.65,.14],[13,.20]])
 p['thank_edge']=tr(*ed);n='sleeve_paint' if side=='d' else 'handkerchief_corner';p[n]={'worn':{'actor':'vera' if side=='d' else 'denis','bone':'lowerarm_r','offset':[.0618,.185,-.002] if side=='d' else [.0505,.238,-.003],'rotation':[0,0,-88]}}
 return a,p

def create(root=ROOT):
 root=Path(root);opened_ground(root);gr={};cams={'d':[[0,-3.89,-3.24,1.188,-4.24,-3.35,.963,23],[1.8,-3.93,-3.20,1.16,-4.206,-3.35,.907,26],[3.1,-3.86,-3.19,1.19,-4.06,-3.33,.906,27],[4.12,-3.93,-3.18,1.17,-4.219,-3.31,.927,24],[6.1,-3.89,-3.05,1.179,-4.36,-2.94,.97,25],[8.6,-3.96,-2.85,1.15,-4.304,-2.886,.848,25],[10.7,-3.96,-2.85,1.15,-4.304,-2.886,.848,24],[13,-3.95,-3.10,1.20,-4.395,-2.87,1.13,23]],'v':[[0,-3.92,-2.77,1.19,-4.38,-2.73,1.08,22],[2.60,-3.95,-2.77,1.17,-4.333,-2.79,1.052,25],[4.93,-3.97,-2.77,1.18,-4.38,-2.92,.887,24],[6.40,-4.00,-2.82,1.17,-4.44,-3.010,.715,23],[8.0,-4.04,-2.77,1.25,-4.126,-3.44,.925,24],[10.30,-4.04,-2.77,1.25,-4.126,-3.44,.925,26],[11.7,-3.93,-3,1.18,-4.29,-3.40,.947,25],[13,-3.94,-2.965,1.185,-4.37,-3.40,1.04,23]]}
 for s,n in [('d',7),('v',8)]:
  a,p=choreo(s);aligned(a,p,cams[s]);adjust={1.8:[-3.66,-2.23,1.25,-3.47,-2.10,.95],3.1:[-3.65,-2.22,1.26,-3.45,-2.13,.91],4.12:[-3.63,-2.22,1.25,-3.45,-2.12,.93],6.1:[-3.54,-2.22,1.17,-3.04,-1.95,.87],8.6:[-3.4,-2.07,1.26,-3.005,-1.927,.847],10.7:[-3.4,-2.07,1.26,-3.005,-1.927,.847]} if s=='d' else {2.60:[-2.75,-2.22,1.14,-2.96,-1.90,1.06],4.93:[-2.75,-2.22,1.14,-3.03,-1.86,.90],8.0:[-2.9,-2.07,1.14,-3.57,-2.21,.95],10.30:[-2.9,-2.07,1.14,-3.58,-2.21,.946],11.7:[-2.90,-2.07,1.14,-3.58,-2.21,.945]};
  for row in cams[s]:
   if row[0] in adjust:row[1:7]=adjust[row[0]]
  dress=V+f'e03_quiet_cab_{s}.glb';clip=V+f'clips/ce03s04p0{n}.json';grant(root/dress,s,root);write(root/clip,dict(version=1,clock='shot',baked=True,duration=13,camera=cams[s],actors=a,props=p));gr[f'E03.S04.P0{n}']=dict(set='courtyard',setup='measured',model=V+'e03_park_air.glb',dressing={'model':dress},cast=[dict(role=r,model=V+MODELS[r]+'.glb') for r in a],clip=clip)
 merge(root,'E03',dict(schema=1,shots=gr),gr,replace=True)
if __name__=='__main__':create()
