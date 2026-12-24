"""Existing fictional adult E09.S05 L-only film mark. No change to event, actors,
private dialogue, decisions or injury rules. Separate branch-only dressings.
The authored cue is a modest theatrical cloth/floor stain, not an exposed wound.
"""
from pathlib import Path
from math import cos,sin,pi
import json,struct
ROOT=Path(__file__).resolve().parents[2]
V=ROOT/'assets/visual'

def attach(src,dst):
 raw=src.read_bytes();j=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+j]);b=bytearray(raw[28+j:]);del b[g['buffers'][0]['byteLength']:]
 def acc(data,fmt,typ,n,component,target):
  while len(b)%4:b.append(0)
  i=len(g['bufferViews']);packed=struct.pack('<'+str(len(data))+fmt,*data);g['bufferViews'].append(dict(buffer=0,byteOffset=len(b),byteLength=len(packed),target=target));b.extend(packed)
  a=dict(bufferView=i,componentType=component,count=len(data)//n,type=typ)
  if n==3:a.update(min=[min(data[k::3]) for k in range(3)],max=[max(data[k::3]) for k in range(3)])
  g['accessors'].append(a);return len(g['accessors'])-1
 def node(name,parts):
  primitives=[]
  for rgb,verts,inds in parts:
   m=len(g['materials']);g['materials'].append(dict(name=name+'_'+str(len(primitives)),doubleSided=True,pbrMetallicRoughness=dict(baseColorFactor=[*rgb,1],metallicFactor=0,roughnessFactor=.88)))
   p=acc([c for xyz in verts for c in xyz],'f','VEC3',3,5126,34962);i=acc(inds,'H','SCALAR',1,5123,34963)
   primitives.append(dict(attributes=dict(POSITION=p),indices=i,material=m))
  mi=len(g['meshes']);g['meshes'].append(dict(name=name,primitives=primitives));g['scenes'][g.get('scene',0)]['nodes'].append(len(g['nodes']));g['nodes'].append(dict(name=name,mesh=mi,extras={'stageGrantOnly':True}))
 def patch(radius,z,rgb):
  n=47;outer=[(radius*(.75+.17*sin(a*2.7+.8)+.07*cos(a*7))*cos(a),z,radius*.58*(1+.075*sin(a*5.4))*sin(a)) for a in [2*pi*k/n for k in range(n)]]
  return rgb,[(0,z+.0002,0),*outer],[k for i in range(n) for k in (0,1+i,1+(i+1)%n)]
 # Two nested non-graphic matte stage paint colours on the existing wet floor.
 node('r28_floor_mark',[patch(.125,.0018,(.123,.040,.032)),patch(.099,.0024,(.089,.024,.020))])
 # Distinct fitted cloth arcs follow the actual forearm in physical bone metres.
 for role,rad in [('denis',.0715),('vera',.0608)]:
  def band(r,colour,a0,a1,w):
   vertices=[];indices=[];n=42
   for i in range(n+1):
    a=a0+(a1-a0)*i/n
    for s in (-1,1):
     h=w*s*(.80+.20*sin(a*3+.4))+.0029*cos(a*5)
     vertices.append((r*cos(a),h,r*.96*sin(a)))
    if i<n:j=2*i;indices.extend([j,j+2,j+1,j+1,j+2,j+3])
   return colour,vertices,indices
  node('r28_cloth_'+role,[band(rad,(.155,.044,.035),-2.95,2.95,.016),band(rad+.0009,(.091,.023,.020),-2.0,.90,.009)])
 while len(b)%4:b.append(0)
 g['buffers'][0]['byteLength']=len(b);head=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode();head+=b' '*(-len(head)%4)
 dst.write_bytes(struct.pack('<III',0x46546c67,2,len(head)+len(b)+28)+struct.pack('<II',len(head),0x4e4f534a)+head+struct.pack('<II',len(b),0x004e4942)+b)

def revised(root):
 for seat in ('d','v'):attach(V/f'e09_exit_{seat}.glb',V/f'e09_exit_loss_mark_{seat}.glb')
 cat=ROOT/'art/units/E09.json';d=json.loads(cat.read_bytes());shots=d['shots']
 for number in ('05','06'):
  grant=shots['E09.S05.P'+number]
  for q in (grant,grant['insideVeraCut']):
   seat=q['dressing']['model'][-5];assert seat in 'dv';q['dressing']['model']='assets/visual/e09_exit_loss_mark_'+seat+'.glb'
   f=ROOT/q['clip'];x=json.loads(f.read_bytes());inside='denis' if f.stem.endswith('_d') else 'vera'
   p=x['props'];already_authored='r28_floor_mark' in p;p['r28_floor_mark']={'transform':[[0,3.185,-3.24,.0004,0,0,0,1],[10,3.185,-3.24,.0004,0,0,0,1]],'visible':[[0,0],[4.35,0],[4.36,1],[10,1]]}
   p['r28_cloth_'+inside]={'worn':{'actor':inside,'bone':'lowerarm_r','offset':[0,.146,0]},'visible':[[0,0],[2.46,0],[2.47,1],[10,1]]}
   # Keep the authenticated entry and motion. After the first beat, widen the
   # seated witness view above the near shoulders; include the original incident
   # and its floor mark in the lower portion instead of cropping both away.
   c=x['camera'];neg=c[0][2]<-1.3
   for i,r in enumerate(c):
    t=r[0]
    if already_authored or t<2.4:continue
    w=.50 if t<3 else 1
    target=[2.18 if neg else 2.40,-2.16 if neg else -1.19,1.91 if neg else 2.01,3.24,-2.65,.85,19.5 if neg else 20.5]
    c[i]=[t,*[round(a+(b-a)*w,5) for a,b in zip(r[1:],target)]]
   f.write_text(json.dumps(x,separators=(',',':'),ensure_ascii=False)+'\n')
 cat.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n')
if __name__=='__main__':revised(ROOT)
