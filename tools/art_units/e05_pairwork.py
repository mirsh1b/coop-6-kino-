"""Common tools, not common performances: each of the seven archive entrance
branches defines distinct objects, blocking, contact phases and two lenses.
The agreed incoming boxes and the public room remain intact. A branch GLB
contains no other branch's objects, even as hidden meshes."""
from pathlib import Path
from math import cos,sin,pi,hypot
from tempfile import TemporaryDirectory
from copy import deepcopy
import struct,json
from e03_court_model import Model,js,align
from e04_reels import at
from e04_balance import vector,bake
from merge_unit import write as merge
ROOT=Path(__file__).resolve().parents[2];V='assets/visual/';DUR=23
def load(root,p):return json.loads((Path(root)/p).read_bytes())
def save(root,p,data):
 dest=Path(root)/p;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(json.dumps(data,separators=(',',':'),allow_nan=False)+'\n')
def geometry():
 m=Model()
 for n,col,rough,metal in [('cloth','627579',.94,0),('stitch','9baaad',.85,0),('paper','d4cbb1',.88,0),('buff','b09b7e',.86,0),('slate','4e605f',.73,.1),('wood','765e49',.74,0),('brass','a38c64',.48,.45),('steel','657875',.48,.45),('ink','515958',.88,0),('red','965d55',.79,0),('glass','b3c9c7',.3,.05),('photo','9b9990',.83,0),('light','c8c0ab',.89,0),('dark','585d5b',.86,0)]:m.mat('pair_'+n,col,rough,metal)
 return m
def box(m,n,mat,p,dim):m.box(n,'pair_'+mat,p,dim)
def tube(m,n,mat,a,b,r,count=10):m.tube(n,'pair_'+mat,a,b,r,count)
def frame(m,n,w,d,z,mat='wood',thick=.009):
 for x in (-w/2,w/2):box(m,n,mat,(x,0,z),(thick,d+thick,thick))
 for y in (-d/2,d/2):box(m,n,mat,(0,y,z),(w+thick,thick,thick))
def paper(m,n,w,d,mat='paper'):
 box(m,n,mat,(0,0,.002),(w,d,.004))
 for j in range(5):box(m,n,'ink',(-.015+(j%2)*.012,-d*.28+j*d*.105,.0046),(w*(.44+.05*(j%3)),.0016,.0006))
def unpack(path):
 data=Path(path).read_bytes();j=struct.unpack_from('<I',data,12)[0];return json.loads(data[20:20+j]),data[28+j:]
def mount(base,out,m):
 with TemporaryDirectory() as work:
  fp=Path(work)/'prop.glb';m.emit(fp);g,tail=unpack(fp)
 old,raw=unpack(base);assert not g.get('textures') and not g.get('skins')
 offsets={n:len(old[n]) for n in ('accessors','bufferViews','materials','meshes','nodes')}
 for v in g['bufferViews']:v['byteOffset']=v.get('byteOffset',0)+len(raw)
 for a in g['accessors']:a['bufferView']+=offsets['bufferViews']
 for material in g['materials']:
  if material['name']=='pair_glass':
   material['alphaMode']='BLEND';material['doubleSided']=True;material['pbrMetallicRoughness']['baseColorFactor'][3]=.13
 for mesh in g['meshes']:
  for p in mesh['primitives']:
   p['indices']+=offsets['accessors'];p['material']+=offsets['materials'];p['attributes']={k:v+offsets['accessors'] for k,v in p['attributes'].items()}
 for node in g['nodes']:node['mesh']+=offsets['meshes'];node['extras']={'stageGrantOnly':True}
 for n in offsets:old[n]+=g[n]
 old['scenes'][old.get('scene',0)]['nodes'] += [v+offsets['nodes'] for v in g['scenes'][0]['nodes']]
 buf=raw+tail;old['buffers'][0]['byteLength']=len(buf);header=align(js(old),b' ')
 Path(out).write_bytes(struct.pack('<5I',0x46546c67,2,28+len(buf)+len(header),len(header),0x4e4f534a)+header+struct.pack('<2I',len(buf),0x004e4942)+buf)
def tr(rows):
 return {'transform':[[t,*xyz,*([0,0,0,1] if len(xyz)==3 else [1] if len(xyz)==6 else [])] for t,*xyz in rows]}
def shift(rows,off):return [[t,*[a+b for a,b in zip(row,off)],1]for t,*row in rows]
def hand(actor,side,keys,grip=None,early=3.18):
 h=actor['hands'][side];h['keys']=[k for k in h['keys'] if k[0]<=early]+keys
 if grip:h['grip']=[k for k in h['grip'] if k[0]<=early]+grip
def look(actor,neck,spine=None):
 actor['neck']=[v for v in actor['neck'] if v[0]<=3.18]+neck
 if spine:actor['spine']=[v for v in actor['spine'] if v[0]<=3.18]+spine
def rest(actor,side,t,x,y,z):return [t,x,y,z,.18]
def setroot(actor,keys,until=3.18):
 old=actor.pop('feet');actor['root']=[v for v in actor['root'] if v[0]<=until]+keys
 bake(actor,DUR,{k:tuple(v[0][1:]) for k,v in old.items()})
def base(root):
 meta=load(root,'art/units/E05.json')['shots']['E05.S02.P01'];q=load(root,meta['clip']);a=q['actors'];p={k:v for k,v in q['props'].items() if not k.startswith('ledger_')}
 # Preserve the incoming shared carry and resting boxes. No actor keeps
 # reaching for the absent basket, papers or screen from another variant.
 for name,st in a.items():
  rx,ry,yaw=st['root'][0][1:];sg=-1 if name=='archivist' else 1
  for s,h in st['hands'].items():
   x=rx+(.12 if s=='l' else -.12)*sg;y=ry-.13*sg
   hand(st,s,[[4.25,x,y,1.02,.15],[8.2,x,y,1.03,.12],[14.5,x,y,1.01,.12],[23,x,y,1.01,.12]],[[4.25,.12],[23,.12]])
 return meta,a,p
def cameras(root,aims):
 out=[]
 for k in (0,1):
  c=load(root,V+'clips/e05_ledger_p0'+str(k+1)+'.json')['camera']
  focus=aims[k];cam=[]
  for t in sorted({i/4 for i in range(93)}|{v[0]for v in focus}):
   if t==0:cam.append(c[0]);continue
   eye=at(c,t)[:3];bias=at(aims[2][k],t) if len(aims)>2 else (0,0,0);eye=[x+y for x,y in zip(eye,bias)];u,v,z,f=at(focus,t);cam.append([t,*eye,u,v,z,f])
  out.append(cam)
 return out
def generate(root,src,code,model,score):
 root,src=Path(root),Path(src);g,a,p=base(src);aims=score(a,p);clips=cameras(src,aims);nums=2*((int(code[0])-1)*3+int(code[1])-1)+1;units={}
 name=V+'e05_branch_'+code+'.glb';mount(src/(V+'e05_intake.glb'),root/name,model())
 for i,cam in enumerate(clips):
  n=nums+i;id='E05.S02.P%02d'%n;path=V+'clips/e05_pair_%s_%s.json'%(code,'dv'[i]);save(root,path,dict(version=1,clock='shot',duration=23,camera=cam,actors=a,props=p))
  grant={k:v for k,v in g.items() if k not in ('clip','dressing')};units[id]=dict(grant,dressing={'model':name},variantOnly=True,performances={code:{'clip':path}})
 merge(root,'E05',dict(schema=1,shots=units),units);return units
