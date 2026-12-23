"""Rest the released sewn loop on the existing unoccupied rubber cap, not in
mid-air. The opposite carrier keeps the original fixed end. A folded wetted
canvas has a narrow section, woven surface, soft creases and continuous normals.
No change to the cart, source rig, authorisations or timing."""
import io,json,struct
from pathlib import Path
import numpy as np
from PIL import Image
V=Path('assets/visual')
MODELS=('e06_wait_d','e06_wait_v','e06_wait_fixed_d','e06_wait_fixed_v','e06_wait_fixed_t','e06_wait_observer')
TRACKS=('ce06s02p09','ce06s02p10','e06_wait_fixed_d','e06_wait_fixed_v','e06_wait_fixed_t','e06_wait_observer')
ANCHOR=np.array([.055,.813,-3.645])
def fabric():
 rng=np.random.default_rng(52);Y,X=np.mgrid[:144,:144];y=(np.sin(X*np.pi/2)*(.72+.28*np.cos(Y*np.pi/3))*.11+np.sin(Y*2*np.pi/3)*.10+rng.normal(0,.035,X.shape));col=(np.array([115.,112.,95.])[None,None,:]*(1+y[:,:,None])).clip(0,255).astype('uint8');o=io.BytesIO();Image.fromarray(col).save(o,format='JPEG',quality=86);return o.getvalue()
def prop(path):
 raw=path.read_bytes();n=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+n]);b=bytearray(raw[28+n:]);m=next(x for x in g['meshes'] if x['name']=='relief_wet_sling')
 if m.get('extras',{}).get('restedOnCap'):return False
 pr=m['primitives'];p=pr[0]
 def data(acc):
  a=g['accessors'][acc];vv=g['bufferViews'][a['bufferView']];return np.frombuffer(b,dtype='<f4',count=a['count']*3,offset=vv.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,3).astype(float)
 def overwrite(acc,v):
  a=g['accessors'][acc];vv=g['bufferViews'][a['bufferView']];i=vv.get('byteOffset',0)+a.get('byteOffset',0);val=v.astype('<f4');raw=val.tobytes();b[i:i+len(raw)]=raw;a['min']=val.min(0).tolist();a['max']=val.max(0).tolist()
 def view(d,target=None):
  i=len(g['bufferViews']);g['bufferViews'].append(dict(buffer=0,byteOffset=len(b),byteLength=len(d),**({'target':target} if target else {})));b.extend(d);b.extend(b'\0'*(-len(b)%4));return i
 def attr(v,ty):
  out=v.astype('<f4');i=len(g['accessors']);g['accessors'].append(dict(bufferView=view(out.tobytes(),34962),componentType=5126,count=len(v),type=ty));return i
 base=data(p['attributes']['POSITION']);old=[base]+[base+data(t['POSITION']) for t in p['targets']]
 layers=[];normals=[];uv=np.zeros((len(base),2))
 for k,I in enumerate(old):
  v=I.copy();N=np.zeros(v.shape);near=I[161].copy();distance=ANCHOR-near if k==3 else np.zeros(3);fold=([0,.04,.16,.29][k])
  for group,(va,vb) in enumerate([(-1,-.93),(-.93,.93),(.93,1)]):
   grid=np.arange(115*group,115*(group+1)).reshape(5,23)
   for j in range(5):
    for i in range(23):
     s=grid[j,i];u=i/22;w=va+(vb-va)*j/4;crest=np.sin(np.pi*u);mid=I[161+i];row=I[s]-mid
     v[s]=mid+distance*(1-u)**1.55+row*(.60-.19*fold)
     # Keep the inside selvedge outside the torso as the fabric passes the forearm.
     v[s,2]-=.23*crest*(1.12-.45*u)
     v[s,1]+=crest*(.019*np.sin(11*u+3.1*w)+.013*np.sin(19*u-2.8*w)-.07*(1+.7*fold))
     uv[s]=[5*u,.66*(w+1)]
   gq=v[grid];di=np.gradient(gq,axis=1);dj=np.gradient(gq,axis=0);nn=np.cross(dj,di);N[grid]=nn/np.maximum(np.linalg.norm(nn,axis=2,keepdims=True),1e-10)
  grid=np.arange(345,407).reshape(2,31)
  if k==3:
   # Crosses the *top* of the handle at +1.5mm. Its sewn tail joins the
   # corner of the cover; the wrap falls on both sides rather than hovering.
   for j in range(2):
    for i in range(31):
     t=i/30;th=2*np.pi*t+np.pi;v[grid[j,i]]=[.045+.010*(1-np.cos(th))/2+.009*(2*j-1),.83475+.02175*np.cos(th),-(3.63+.015*(1-np.cos(th))/2+.044*np.sin(th))]
  for j in range(2):
   for i in range(31):uv[grid[j,i]]=[i/30, j]
  qq=v[grid];nn=np.cross(np.gradient(qq,axis=0),np.gradient(qq,axis=1));N[grid]=nn/np.maximum(np.linalg.norm(nn,axis=2,keepdims=True),1e-10)
  layers.append(v);normals.append(N)
 overwrite(p['attributes']['POSITION'],layers[0]);normalbase=attr(normals[0],'VEC3');uv0=attr(uv,'VEC2')
 for q in pr:q['attributes'].update(NORMAL=normalbase,TEXCOORD_0=uv0)
 for k,t in enumerate(p['targets'],1):
  overwrite(t['POSITION'],layers[k]-layers[0]);dn=attr(normals[k]-normals[0],'VEC3')
  for q in pr:q['targets'][k-1]['NORMAL']=dn
 ix=len(g.setdefault('images',[]));g['images'].append(dict(name='e06_original_folded_work_canvas',mimeType='image/jpeg',bufferView=view(fabric())));ti=len(g.setdefault('textures',[]));g['textures'].append(dict(source=ix));mat=next(x for x in g['materials'] if x.get('name')=='wait_canvas')['pbrMetallicRoughness'];mat.update(baseColorFactor=[1,1,1,1],baseColorTexture=dict(index=ti),roughnessFactor=.94,metallicFactor=0)
 bd=next(x for x in g['materials'] if x.get('name')=='wait_binding')['pbrMetallicRoughness'];bd.update(baseColorFactor=[.17,.155,.095,1],roughnessFactor=.9,metallicFactor=0)
 m['extras']['restedOnCap']=True;g['buffers'][0]['byteLength']=len(b);q=json.dumps(g,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode();q+=b' '*(-len(q)%4);path.write_bytes(struct.pack('<5I',0x46546c67,2,28+len(q)+len(b),len(q),0x4e4f534a)+q+struct.pack('<2I',len(b),0x004e4942)+b);return True
def clip(path):
 c=json.loads(path.read_bytes());p=c['props']['relief_wet_sling'];h=c['actors']['anton']['hands']['l'];k=h['keys']
 if k[-1][1]<.1:return False
 # Offset follows the same final morph weight as the physical loop. Withdraw
 # only once the weight is transferred; preserve the published alternate cart shift.
 ts=p['morph']['settle'];start=22 if c['duration']==38 else 0
 for row in k:
  t=row[0];w=np.interp(t,[a[0]for a in ts],[a[1]for a in ts]);row[1]=round(row[1]-.20343*w,6);row[2]=round(row[2]+.118*w,6);row[3]=round(row[3]-.135*w,6)
  if 7.3<t-start<11.2:row[4]=round(max(row[4],max(0,min(1,(11.2-t+start)/1.4))),6)
 path.write_text(json.dumps(c,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n');return True
def create(root):
 return (sum(prop(root/V/(n+'.glb'))for n in MODELS),sum(clip(root/V/'clips'/(n+'.json'))for n in TRACKS))
if __name__=='__main__':print(create(Path(__file__).resolve().parents[2]))
