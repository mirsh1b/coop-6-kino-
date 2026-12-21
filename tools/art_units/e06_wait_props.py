"""Append three tiny, textureless authored prop meshes without repacking any private artwork."""
from pathlib import Path
from math import sin,cos,pi
from tempfile import TemporaryDirectory
import json,struct
from e03_court_model import Model,js,align
def details():
 m=Model();m.mat('relief_ochre','a4814e',.86);m.mat('relief_edge','5c5140',.91);m.mat('relief_blue','7397b7',.90);m.mat('relief_blue_light','90afbd',.96)
 # Old chipped, painted stop, captured as hospital set dressing, not a diagram.
 n='relief_worn_chock';xy=[(-.053,-.067,.008),(.057,-.067,.008),(.057,.061,.008),(-.053,.061,.008)]
 hi=[(x,y,.019 if i<2 else .072) for i,(x,y,_) in enumerate(xy)]
 m.quad(n,'relief_ochre',*hi);m.quad(n,'relief_edge',*reversed(xy))
 for i in range(4):j=(i+1)%4;m.quad(n,'relief_edge' if i in (0,2) else 'relief_ochre',xy[i],xy[j],hi[j],hi[i])
 for i in range(4):
  x=-.045+i*.024;m.tube(n,'relief_blue',(x,.004,.049),(x+.012,.015,.055),.0025,6)
 # Uneven faded chalk, sleeved on the posed lower forearm (one dab, not a cuff).
 for j,(lo,hi) in enumerate([(-.58,.22),(.27,.57),(.64,.82)]):
  a,b=lo,hi
  for i in range(8):
   x=a+(b-a)*i/8;y=a+(b-a)*(i+1)/8
   def p(v,high):return (.052*cos(v),.115+.008*sin(3*v)+(.013 if high else 0),.052*sin(v))
   m.quad('relief_sleeve_dab','relief_blue_light' if j==2 else 'relief_blue',p(x,False),p(y,False),p(y,True),p(x,True))
 m.box('relief_frame_dab','relief_blue',(.002,.003,.003),(.071,.018,.003));return m
def unpack(path):
 data=Path(path).read_bytes();j=struct.unpack_from('<I',data,12)[0];return json.loads(data[20:20+j]),data[28+j:]
def append(base,out):
 with TemporaryDirectory() as work:
  fp=Path(work)/'prop.glb';details().emit(fp);addon,tail=unpack(fp)
 old,raw=unpack(base);assert not addon.get('textures') and not addon.get('skins')
 offsets={n:len(old[n]) for n in ('accessors','bufferViews','materials','meshes','nodes')}
 for v in addon['bufferViews']:v['byteOffset']=v.get('byteOffset',0)+len(raw)
 for a in addon['accessors']:a['bufferView']+=offsets['bufferViews']
 for mesh in addon['meshes']:
  for p in mesh['primitives']:
   p['indices']+=offsets['accessors'];p['material']+=offsets['materials'];p['attributes']={k:v+offsets['accessors'] for k,v in p['attributes'].items()}
 for node in addon['nodes']:node['mesh']+=offsets['meshes']
 for n in offsets:old[n]+=addon[n]
 old['scenes'][old.get('scene',0)]['nodes'] += [v+offsets['nodes'] for v in addon['scenes'][0]['nodes']]
 buf=raw+tail;old['buffers'][0]['byteLength']=len(buf);header=align(js(old),b' ')
 Path(out).write_bytes(struct.pack('<5I',0x46546c67,2,28+len(buf)+len(header),len(header),0x4e4f534a)+header+struct.pack('<2I',len(buf),0x004e4942)+buf)
