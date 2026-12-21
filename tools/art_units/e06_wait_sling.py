"""Append a small original wet canvas sling, stitched edge and water ripple to the authoritatively granted GLB.
Original node, image, material, private label and binary offsets from the incoming role's dressing stay intact."""
import json, math, struct
from pathlib import Path
from e03_court_model import game,linear
mix=lambda a,b,t:[x+(y-x)*t for x,y in zip(a,b)]
add=lambda a,b:[x+y for x,y in zip(a,b)]
def garment(near,far,drop,sgn):
 # Folded cover is wider in the middle; a loose two-sided webbing loop wraps the near shoulder.
 # No published/private labels or invented therapeutic/tactical sign on the canvas.
 verts=[];indices=[];groups=[]
 def strip(grid,mat):
  start=len(verts);ny=len(grid);nx=len(grid[0]);verts.extend(game(p) for row in grid for p in row)
  arr=[]
  for j in range(ny-1):
   for i in range(nx-1):
    a=start+j*nx+i;arr.extend([a,a+nx,a+1,a+1,a+nx,a+nx+1])
  groups.append((mat,arr))
 def point(u,v):
  p=mix(near,far,u);fold=math.sin(math.pi*u);width=(.068+.195*fold)*math.sin(math.pi*(.10+.80*u))
  return [p[0]+v*.014*math.sin(3*u),p[1]+width*v+fold*.018*math.sin(12*u+2*v),
          p[2]-.262*fold+ .018*math.cos(15*u+3*v)*fold + .009*v*math.cos(7*u)-.015*abs(v)*fold]
 for a,b,mat in [(-1,-.93,'binding'),(-.93,.93,'canvas'),(.93,1,'binding')]:
  strip([[point(i/22,a+(b-a)*j/4) for i in range(23)] for j in range(5)],mat)
 # A loop through two sewn attachment points: narrow waxed webbing, crown falls naturally as the shoulder clears.
 def band(v,t):
  a=2*math.pi*t
  return [near[0]+sgn*(.019+.061*math.sin(a))+.012*v,near[1]+.065*(1-math.cos(a))+.002*v,
          near[2]+(.122-.065*drop)*math.sin(a)-.045*(1-math.cos(a))+.005*v]
 strip([[band(v,i/30) for i in range(31)] for v in [-1,1]],'web')
 return verts,groups
def append(base,out,states,far,sgn,platform):
 raw=Path(base).read_bytes();jlen=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+jlen]);buf=bytearray(raw[28+jlen:]);idx={}
 def binary(payload,target):
  n=len(g['bufferViews']);g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=len(payload),target=target));buf.extend(payload);buf.extend(b'\0'*(-len(buf)%4));return n
 def positions(ps):
  p=[v for point in ps for v in point];n=len(g['accessors']);g['accessors'].append(dict(bufferView=binary(struct.pack('<'+'f'*len(p),*p),34962),componentType=5126,count=len(ps),type='VEC3',min=list(map(min,zip(*ps))),max=list(map(max,zip(*ps)))));return n
 def indices(ii):
  n=len(g['accessors']);g['accessors'].append(dict(bufferView=binary(struct.pack('<'+'H'*len(ii),*ii),34963),componentType=5123,count=len(ii),type='SCALAR'));return n
 for n,col,r,m in [('canvas','586f73',.67,.02),('web','3a5259',.73,.02),('binding','90a3a0',.58,.04),('ripple','8daca9',.24,.23),('enamel','485f58',.55,.16),('ivory','e2d9bb',.54,.06)]:
  idx[n]=len(g['materials']);g['materials'].append({'name':'wait_'+n,'doubleSided':True,'pbrMetallicRoughness':dict(baseColorFactor=linear(col),roughnessFactor=r,metallicFactor=m)})
 def mesh(n,prims,extras=None):
  i=len(g['meshes']);g['meshes'].append(dict(name=n,primitives=prims,**(extras or {})));g['scenes'][g.get('scene',0)]['nodes'].append(len(g['nodes']));g['nodes'].append(dict(name=n,mesh=i))
 orig,groups=garment(states[0],far,0,sgn);access=positions(orig);tar=[]
 for i,st in enumerate(states[1:],1):
  alt,_=garment(st,far,i/(len(states)-1),sgn);tar.append({'POSITION':positions([[b-a for a,b in zip(u,v)] for u,v in zip(orig,alt)])})
 mesh('relief_wet_sling',[dict(attributes={'POSITION':access},indices=indices(ids),material=idx[mat],targets=tar) for mat,ids in groups],
      dict(weights=[0]*len(tar),extras={'targetNames':['ease','clear','settle']}))
 vs=[];ii=[];N=44
 for i in range(N+1):
  t=2*math.pi*i/N
  for r in (.87,1.):vs.append(game((r*.099*math.cos(t),r*.082*math.sin(t),.0008*math.sin(3*t))))
  if i<N:
   a=i*2;ii.extend([a,a+1,a+2,a+1,a+3,a+2])
 mesh('relief_ripple',[dict(attributes={'POSITION':positions(vs)},indices=indices(ii),material=idx['ripple'])])
 # A small non-private enamel route pictogram attached to the top board: no wording, treatment or operational directions.
 cx,cy=platform;px,py=cx+.37,cy+.165
 def plate(poly,h,material):
  xyz=[game((px+x,py+y,.2978+h+.005*(y+.047))) for x,y in poly]
  ii=[v for j in range(1,len(xyz)-1) for v in (0,j,j+1)]
  return dict(attributes={'POSITION':positions(xyz)},indices=indices(ii),material=idx[material])
 pp=[plate([(-.120,-.050),(.101,-.050),(.118,-.034),(.118,.049),(-.120,.049)],.0010,'enamel')]
 for x in (-.039,.028):
  pp.append(plate([(x-.04,-.032),(x+.003,-.032),(x+.048,0),(x+.005,0)],.0018,'ivory'))
  pp.append(plate([(x+.005,0),(x+.048,0),(x+.003,.032),(x-.04,.032)],.0018,'ivory'))
 mesh('relief_route_plate',pp)

 g['buffers'][0]['byteLength']=len(buf);j=json.dumps(g,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode();j+=b' '*(-len(j)%4)
 Path(out).write_bytes(struct.pack('<5I',0x46546c67,2,28+len(j)+len(buf),len(j),0x4e4f534a)+j+struct.pack('<2I',len(buf),0x004e4942)+buf)
