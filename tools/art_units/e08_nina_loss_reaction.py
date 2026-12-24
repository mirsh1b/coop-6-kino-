"""The existing fictional accident: visible tremor, airborne dust, and a civilian's
reaction. No new outcome, cue, private prop or posthumous speech. Limited to the
middle 45 seconds of the established continuous take; before/after keys unchanged.
"""
from pathlib import Path
import math,json,struct
from copy import deepcopy
from e04_reels import at
ROOT=Path(__file__).resolve().parents[2]
CLIPS='assets/visual/clips/e08_t01_'
KIT='assets/visual/e08_take_props.glb'
NAMES=tuple('nina_settling_dust_%02d'%i for i in range(7))
def rnd(x):return round(float(x),6)
def lin(track,t):
 if t<=track[0][0]:return track[0][1:]
 for a,b in zip(track,track[1:]):
  if t<=b[0]:
   u=(t-a[0])/(b[0]-a[0]);return [i+(j-i)*u for i,j in zip(a[1:],b[1:])]
 return track[-1][1:]
def pulse(track,t):
 return at(track,t)[0]
# Over each of the already authored raised-foot intervals, take a small lateral
# step away from the newly moving board. Each planted shoe stays put until lift.
FEET={
 'l':[(45,0),(50.933333,0),(51.366667,-.46),(52.666667,-.46),(53.1,-.74),(58.3,-.74),(58.733333,-.40),(64.166667,-.40),(64.6,0),(90,0)],
 'r':[(45,0),(51.4,0),(51.833333,-.46),(54.366667,-.46),(54.8,-.74),(58.766667,-.74),(59.2,-.40),(60.5,-.40),(60.933333,0),(90,0)]}
VERA_FEET={
 'l':[(45,0),(52.133333,0),(52.566667,-.27),(53.866667,-.27),(54.3,-.43),(57.166667,-.43),(57.6,0),(90,0)],
 'r':[(45,0),(52.6,0),(53.033333,-.27),(54.733333,-.27),(55.166667,-.43),(57.633333,-.43),(58.066667,0),(90,0)]}
def shift(feet,t):return sum(lin(track,t)[0] for track in feet.values())/2
def shifted(actor,feet):
 old=actor['root'];times=sorted({x[0] for x in old}|{q[0] for track in feet.values() for q in track}|{i/4 for i in range(204,258)})
 actor['root']=[[t,*[rnd(x) for x in (at(old,t)[0],at(old,t)[1]+shift(feet,t),at(old,t)[2])]] for t in times]
 actor['root'][0]=old[0];actor['root'][-1]=old[-1]
 for side,track in actor['feet'].items():
  actor['feet'][side]=[[t,x,rnd(y+lin(feet[side],t)[0]),z] for t,x,y,z in track]
  actor['feet'][side][0]=track[0];actor['feet'][side][-1]=track[-1]
 # The hand targets are in world metres too. Moving the actor without moving
 # these same existing hand gestures would stretch a stationary hand unnaturally.
 for hand in actor['hands'].values():
  if hand['space']!='world':continue
  old=hand['keys'];times=sorted({q[0] for q in old}|{i/4 for i in range(204,258)})
  new=[]
  for t in times:
   x,y,z,k=lin(old,t);new.append([t,rnd(x),rnd(y+shift(feet,t)),rnd(z),rnd(k)])
  new[0]=old[0];new[-1]=old[-1];hand['keys']=new
def retime(raw,role):
 data=deepcopy(raw)
 shifted(data['actors']['denis'],FEET)
 shifted(data['actors']['vera'],VERA_FEET)
 # Retain exactly the same camera owner and initial/end key. The own
 # viewpoints follow the existing world target from the actor's current mount.
 if role in 'kv':
  feet=FEET if role=='k' else VERA_FEET
  data['camera']=[[t,x,rnd(y+shift(feet,t)),z,tx,ty,tz,f] for t,x,y,z,tx,ty,tz,f in data['camera']]
 if role=='v':
  # One continuous chest-length mount stays in front of the same performer.
  # At the downward glance the older side-offset aimed back through a lapel;
  # ease around the same fixed radius and use the waist-to-face composition.
  ramp=[(45,0),(51.8,0),(52.72,.5),(53.36,1),(57.8,1),(61.8,0),(90,0)]
  c=[]
  for t,x,y,z,tx,ty,tz,f in data['camera']:
   w=pulse(ramp,t)
   px,py,_=at(data['actors']['vera']['root'],t)
   gx=tx+(1.95-tx)*w;gy=ty+(4.42-ty)*w;gz=tz+(.43-tz)*w
   d=math.hypot(gx-px,gy-py)
   desiredx=px+.303*(gx-px)/max(.001,d);desiredy=py+.303*(gy-py)/max(.001,d)
   c.append([t,rnd(x+w*(desiredx-x)),rnd(y+w*(desiredy-y)),rnd(z+.205*w),rnd(gx),rnd(gy),rnd(gz),f])
  data['camera']=c
 if role=='m':
  aim=[(45,0),(51.65,0),(53.1,.8),(53.9,1),(57.8,1),(62.2,0),(90,0)]
  c=[]
  for t,x,y,z,tx,ty,tz,f in data['camera']:
   w=pulse(aim,t)
   c.append([t,x,y,z,rnd(tx+w*(2.02-tx)),rnd(ty+w*(4.42-ty)),rnd(tz+w*(.36-tz)),f])
  data['camera']=c
 # Only the existing witnesses glance downward; the settled victim stays frozen.
 for r in ('denis','vera','asya'):
  a=data['actors'][r];track=a['neck'];times=sorted({x[0] for x in track}|{51.48,52.46,54.1,56.9,59.7,62.1})
  nod=[(45,0),(51.48,0),(52.46,13 if r=='asya' else 10),(54.1,19 if r=='asya' else 13),(56.9,12),(59.7,4),(62.1,0),(90,0)]
  a['neck']=[[t,rnd(at(track,t)[0]+pulse(nod,t)),*[rnd(v) for v in at(track,t)[1:]]]for t in times]
  a['neck'][0]=track[0];a['neck'][-1]=track[-1]
 # Board jolt coincides with the existing near-a/near-b ambience's measured
 # common transient at take time 52.0. It resumes the original settled mark.
 board=data['props']['take_sill_board']['transform'];old0,old1=board[0],board[-1]
 data['props']['take_sill_board']['transform']=[old0,[51.65,0,0,0,0,0,0,1],[51.89,0,.001,-.002,0,0,-.12,1],
  [52.04,0,.004,-.012,0,0,.20,1],[52.22,0,.002,-.004,0,0,-.08,1],[52.47,0,.002,-.007,0,0,0,1],
  [52.91,0,.002,-.006,0,0,0,1],old1]
 for i,name in enumerate(NAMES):
  angle=(i*2.39996323+.2);dx=math.cos(angle);dy=math.sin(angle);s=51.90+i*.065
  start=[.12*dx,.075*dy,0];peak=[.32*dx-.20,.22*dy-.035,.27+.039*(i%3)];end=[.52*dx-.51,.36*dy-.06,.52+.055*(i%3)]
  def tr(t,p,k):return [rnd(t),*[rnd(x)for x in p],0,0,0,rnd(k)]
  data['props'][name]={'transform':[tr(45,start,.12),tr(s,start,.12),tr(s+.58,peak,.57),tr(s+1.57,end,1.12),
   tr(s+2.35,[end[0]+.12*dx,end[1]+.09*dy,end[2]+.025],.65),tr(s+3.15,[end[0]+.18*dx,end[1]+.1*dy,end[2]+.02],.035),
   tr(90,end,.035)],'visible':[[45,0],[rnd(s)-.001,0],[rnd(s),1],[rnd(s+3.151),0],[90,0]]}
 return data
def add_dust(path):
 raw=path.read_bytes();n=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+n]);bn=20+n
 nb=struct.unpack_from('<I',raw,bn)[0];binary=bytearray(raw[bn+8:bn+8+nb]);assert len(g['buffers'])==1
 if any(n['name'] in NAMES for n in g['nodes']):raise ValueError('already installed')
 def item(data,fmt,typ,count,target,bounds=None):
  while len(binary)%4:binary.append(0)
  begin=len(binary);blob=struct.pack('<'+fmt*len(data),*data);binary.extend(blob)
  view=len(g['bufferViews']);g['bufferViews'].append({'buffer':0,'byteOffset':begin,'byteLength':len(blob),'target':target})
  acc={'bufferView':view,'componentType':5126 if fmt=='f' else 5123,'type':typ,'count':count}
  if bounds:acc.update(min=bounds[0],max=bounds[1])
  g['accessors'].append(acc);return len(g['accessors'])-1
 # Three irregular, crossed soft particles. Vertex alpha falls to zero at every
 # edge; the surfaces are tiny and never billboard toward the camera. No image
 # textures, persistent debris or props that leak information across the choice.
 pos=[];col=[];norm=[];idx=[]
 for p in range(4):
  theta=p*math.pi/4;c=math.cos(theta);s=math.sin(theta);base=len(pos)//3
  pos.extend([0,0,0]);norm.extend([-s,0,c]);col.extend([.68,.64,.55,.23])
  for ring,radius in enumerate((.047,.098,.155)):
   for i in range(12):
    a=math.tau*i/12;rr=radius*(.86+.12*math.sin(3*a+theta));x=rr*math.cos(a);y=rr*.66*math.sin(a)
    pos.extend([x*c,y,x*s]);norm.extend([-s,0,c]);col.extend([.68,.64,.55,(.175,.062,0)[ring]])
  for i in range(12):
   j=(i+1)%12;idx.extend([base,base+1+i,base+1+j])
   for ring in range(2):
    a=base+1+ring*12+i;b=base+1+ring*12+j;c0=a+12;d=b+12
    idx.extend([a,c0,b,b,c0,d])
 p=item(pos,'f','VEC3',len(pos)//3,34962,([-0.16,-.12,-.16],[.16,.12,.16]))
 normal=item(norm,'f','VEC3',len(norm)//3,34962);color=item(col,'f','VEC4',len(col)//4,34962);ind=item(idx,'H','SCALAR',len(idx),34963)
 mat=len(g['materials']);g['materials'].append({'name':'court_airborne_neutral_dust','alphaMode':'BLEND','doubleSided':True,'pbrMetallicRoughness':{'baseColorFactor':[.72,.69,.62,1],'roughnessFactor':.99,'metallicFactor':0},'emissiveFactor':[.026,.022,.018]})
 mesh=len(g['meshes']);g['meshes'].append({'name':'neutral settling particulate','primitives':[{'attributes':{'POSITION':p,'NORMAL':normal,'COLOR_0':color},'indices':ind,'material':mat}]})
 for i,name in enumerate(NAMES):
  j=len(g['nodes']);g['nodes'].append({'name':name,'mesh':mesh,'translation':[3.19,.062,-4.775],'extras':{'stageGrantOnly':True}})
  g['scenes'][g['scene']]['nodes'].append(j)
 while len(binary)%4:binary.append(0)
 g['buffers'][0]['byteLength']=len(binary);header=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode();header+=b' '*(-len(header)%4)
 path.write_bytes(struct.pack('<4sII',b'glTF',2,28+len(header)+len(binary))+struct.pack('<II',len(header),0x4e4f534a)+header+struct.pack('<II',len(binary),0x004e4942)+binary)
def produce(root=ROOT):
 root=Path(root);add_dust(root/KIT)
 for r in 'mkrv':
  p=root/(CLIPS+r+'_2l.json');data=retime(json.loads(p.read_bytes()),r);p.write_text(json.dumps(data,separators=(',',':'),ensure_ascii=False,allow_nan=False)+'\n')
if __name__=='__main__':produce()
