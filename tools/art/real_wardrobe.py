"""One practical civilian underlayer and generic protagonist service cloth.

No camera/animator/rank logic or partner asset edits. Actor09's anatomical waist
island is reassigned only; actor01's stitched fabric plaque inherits the exact
tailored garment and joint interpolation. No badge, agency, gear, or identity is
copied from outside the fictional project.
"""
from pathlib import Path
import argparse, io, json, math, sys
from copy import deepcopy
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from glb_material_io import Glb, packet, smooth

KINDS={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}
DIMS={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}

def arr(g,i):
 a=g.doc['accessors'][i];v=g.doc['bufferViews'][a['bufferView']]
 ty=np.dtype(KINDS[a['componentType']]);d=DIMS[a['type']]
 assert v.get('byteStride',ty.itemsize*d)==ty.itemsize*d
 return np.ndarray((a['count'],d),dtype=ty,buffer=g.raw,offset=v.get('byteOffset',0)+a.get('byteOffset',0)).copy()

def add(g,a,component,typ,target):
 b=np.asarray(a,dtype=KINDS[component]).reshape(-1,DIMS[typ])
 assert b.size and np.all(np.isfinite(b));payload=b.tobytes()
 g.raw.extend(b'\0'*(-len(g.raw)%4));off=len(g.raw);g.raw.extend(payload)
 j=g.doc;v=len(j['bufferViews']);j['bufferViews'].append(dict(buffer=0,byteOffset=off,byteLength=len(payload),target=target))
 info=dict(bufferView=v,componentType=component,count=len(b),type=typ)
 if typ=='VEC3' and component==5126:
  info.update(min=b.min(0).tolist(),max=b.max(0).tolist())
 n=len(j['accessors']);j['accessors'].append(info);return n

def append_material(g,title,data,rough=.84):
 t,mime=packet(data,quality=91) if isinstance(data,np.ndarray) else data
 tx=g.texture(t,mime,title)
 m=dict(name=title,alphaMode='OPAQUE',
        pbrMetallicRoughness=dict(baseColorTexture={'index':tx},metallicFactor=0,roughnessFactor=rough))
 idx=len(g.doc['materials']);g.doc['materials'].append(m)
 return idx,m

def underlayer(g):
 d=g.doc;node=next(x for x in d['nodes'] if x.get('name')=='actor09_face');mesh=d['meshes'][node['mesh']]
 old,=mesh['primitives'];p=arr(g,old['attributes']['POSITION']);inds=arr(g,old['indices']).reshape(-1,3)
 weld,inv=np.unique(np.rint(p*100000).astype('i'),axis=0,return_inverse=True)
 links=inv[inds];v=np.concatenate([links[:,0],links[:,1],links[:,0]])
 w=np.concatenate([links[:,1],links[:,2],links[:,2]])
 k,labs=connected_components(coo_matrix((np.ones(v.size),(v,w)),shape=(len(weld),len(weld))),directed=False)
 trips=labs[links[:,0]];belly=None
 for i in np.unique(trips):
  mark=trips==i;xyz=p[inds[mark]].reshape(-1,3)
  lo=xyz.min(0);hi=xyz.max(0)
  if (lo[1]>.86 and hi[1]<1.27 and lo[0]>-.18 and hi[0]<.18 and np.sum(mark)>900):
   assert belly is None
   belly=mark
 assert belly is not None and int(np.sum(belly))==1452,'not the original fitted waist'
 xyz=p[inds[belly]].reshape(-1,3)
 # Material shading follows fitted UV patch, retaining any original joint
 # transformations. No shared vertex moves and no anatomical holes are cut.
 uv=np.stack([.5+p[:,0]/.367+p[:,2]*.115,
              np.clip(1-(p[:,1]-.868)/.395,0,1)],axis=-1)
 m=512
 v,u=np.meshgrid(np.linspace(0,1,m,endpoint=False),np.linspace(0,1,m,endpoint=False),indexing='ij')
 rng=np.random.default_rng(952);grain=rng.normal(0,.0055,(m,m))
 weave=.006*np.sin(np.pi*2*u*87)+.008*np.sin(np.pi*2*(v*103+u*2))
 rib=.008*np.sin(2*np.pi*u*13.4)*(1-smooth(v,.69,.97))
 edge=.015*(np.exp(-((u-.12)/.013)**2)+np.exp(-((u-.89)/.014)**2))-.018*np.exp(-((v-.93)/.035)**2)
 albedo=np.array([.141,.205,.211])[None,None,:]+(weave+grain+edge+rib)[:,:,None]
 i,mat=append_material(g,'Woven teal underlayer | fitted opaque knit',albedo,.88)
 sx,sy=np.gradient(weave+grain*.16)
 n=np.stack([-.95*sy,.95*sx,np.ones_like(sx)],axis=-1);n/=np.linalg.norm(n,axis=-1,keepdims=True)
 tex,mime=packet(n*.5+.5,quality=95)
 mat['normalTexture']={'index':g.texture(tex,mime,'Woven teal underlayer | knit relief'),'scale':.56}
 new=deepcopy(old)
 new['indices']=add(g,inds[belly],5123,'SCALAR',34963)
 new['attributes']['TEXCOORD_0']=add(g,uv,5126,'VEC2',34962)
 new['material']=i
 old['indices']=add(g,inds[~belly],5123,'SCALAR',34963)
 mesh['primitives'].append(new)
 return {'authoredWaistTriangles':int(belly.sum()),'unchangedSkinTriangles':int((~belly).sum()),
         'verticesMoved':0,'oldFootAndHandWeightsUnchanged':True}

BADGE={
 'trainee':('Shirt',1.205,.239,.073,('#263641','#bcc2bb')),
 'patrol':('Jacket',1.198,.248,.076,('#1c303e','#c3cabc')),
 'elite':('Shell',1.153,.248,.073,('#222e32','#bbc6bf')),
}

def stitch_image(colors):
 h,w=192,576;im=Image.new('RGB',(w,h),colors[0]);d=ImageDraw.Draw(im);rng=np.random.default_rng(5201)
 ar=np.asarray(im,dtype='f')/255
 y,x=np.meshgrid(np.arange(h),np.arange(w),indexing='ij')
 fibres=np.sin(np.pi*.52*x+y*.113)*.010+np.sin(np.pi*.49*y)*.012+rng.normal(0,.0036,(h,w))
 im=Image.fromarray(np.uint8(np.rint(np.clip(ar+fibres[:,:,None],0,1)*255)),'RGB')
 d=ImageDraw.Draw(im);d.rounded_rectangle((7,7,w-7,h-7),radius=15,outline='#59646b',width=4)
 for xx in range(25,w-25,10):
  for yy in (19,h-19):d.line((xx,yy,xx+4,yy),fill='#747f80',width=2)
 for yy in range(27,h-25,9):
  for xx in (18,w-19):d.line((xx,yy,xx,yy+4),fill='#747f80',width=2)
 font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf',94)
 d.text((w/2,h/2+2),'ПАТРУЛЬ',font=font,anchor='mm',fill=colors[1])
 f=io.BytesIO();im.save(f,'JPEG',quality=92,optimize=True,subsampling=0)
 return f.getvalue(),'image/jpeg'

def lerp(a,b,t):
 x,y,j=a;u,v,k=b
 return x+(u-x)*t,y+(v-y)*t,{n:(1-t)*j.get(n,0.)+t*k.get(n,0.) for n in j.keys()|k.keys()}

def clip(poly,plane):
 outro=[]
 for a,b in zip(poly[-1:]+poly[:-1],poly):
  u=plane(a);v=plane(b)
  if (u>=0)!=(v>=0):outro.append(lerp(a,b,u/(u-v)))
  if v>=0:outro.append(b)
 return outro

def fit_back_patch(g,tier):
 j=g.doc;which,cy,w,h,palette=BADGE[tier];name=f'Kit_{tier}_{which}'
 idx,node=next((i,n) for i,n in enumerate(j['nodes']) if n.get('name')==name)
 mesh=j['meshes'][node['mesh']]
 pos=[];norm=[];uv=[];joints=[];weight=[];ix=[]
 for p in mesh['primitives']:
  attr=p['attributes']
  P,N,J,W=[arr(g,attr[q]) for q in ('POSITION','NORMAL','JOINTS_0','WEIGHTS_0')]
  oc=arr(g,p['indices']).reshape(-1,3)
  lo=cy-h/2;hi=cy+h/2;left=-w/2;right=w/2
  for f in oc:
   pp=P[f]
   if pp[:,0].max()<left or pp[:,0].min()>right or pp[:,1].max()<lo or pp[:,1].min()>hi:continue
   if pp[:,2].min()>-.01 or N[f,2].min()>-.42:continue
   po=[(P[i].astype('d'),N[i].astype('d'),{int(k):float(q) for k,q in zip(J[i],W[i]) if q>1e-5}) for i in f]
   for plane in (lambda q:q[0][0]-left,lambda q:right-q[0][0],lambda q:q[0][1]-lo,lambda q:hi-q[0][1],lambda q:-q[0][2]-.01,lambda q:-q[1][2]-.42):
    po=clip(po,plane)
    if len(po)<3:break
   if len(po)<3:continue
   if np.linalg.norm(np.cross(po[1][0]-po[0][0],po[2][0]-po[0][0]))<1e-9:continue
   k=len(pos)
   for a,n,ws in po:
    n=n/max(1e-9,np.linalg.norm(n));u=1-(a[0]-left)/w;v=1-(a[1]-lo)/h
    lift=.0027+.0015*(np.exp(-((u-.03)/.035)**2)+np.exp(-((u-.97)/.035)**2))
    t=sorted(ws.items(),key=lambda x:-x[1])[:4];den=sum(z for _,z in t)
    assert den>.99
    pos.append(a+lift*n);norm.append(n);uv.append((u,v))
    joints.append([k for k,_ in t]+[0]*(4-len(t)));weight.append([q/den for _,q in t]+[0.]*(4-len(t)))
   for i in range(1,len(po)-1):
    if np.linalg.norm(np.cross(pos[k+i]-pos[k],pos[k+i+1]-pos[k]))>1e-10:ix.extend([k,k+i,k+i+1])
 assert 20<len(ix)//3<680,(tier,len(ix)//3)
 mat,_=append_material(g,f'Woven service back tab | {tier}',stitch_image(palette),.89)
 attrs={'POSITION':add(g,pos,5126,'VEC3',34962),'NORMAL':add(g,norm,5126,'VEC3',34962),
        'TEXCOORD_0':add(g,uv,5126,'VEC2',34962),'JOINTS_0':add(g,joints,5123,'VEC4',34962),
        'WEIGHTS_0':add(g,weight,5126,'VEC4',34962)}
 m=len(j['meshes']);j['meshes'].append(dict(name=f'Sewn fictional service panel {tier}',primitives=[dict(attributes=attrs,indices=add(g,ix,5123,'SCALAR',34963),material=mat)]))
 n=len(j['nodes']);j['nodes'].append({**node,'name':f'Kit_{tier}_Sewn_back_panel','mesh':m})
 owner=next((q for q in j['nodes'] if idx in q.get('children',[])),None)
 (owner['children'] if owner is not None else j['scenes'][j['scene']]['nodes']).append(n)
 return {'tier':tier,'triangles':len(ix)//3,'vertices':len(pos),'sameSkin':node['skin'],'ultimateLiftMm':round(1000*(.0027+.0015),1)}

def chest_tab(g):
 # Use the existing fitted pass-window face. The rectangle stays exactly on
 # the approved pocket and adds no obstruction or draw. This is a fictional
 # sewn service tab, not a seal or a real-world police identifier.
 j=g.doc;node=next(n for n in j['nodes'] if n['name']=='Kit_patrol_Pass_window')
 p,=j['meshes'][node['mesh']]['primitives']
 pos=arr(g,p['attributes']['POSITION']);lo=pos.min(0);hi=pos.max(0)
 uv=np.stack([(pos[:,0]-lo[0])/(hi[0]-lo[0]),1-(pos[:,1]-lo[1])/(hi[1]-lo[1])],axis=-1)
 w,h=384,320;im=Image.new('RGB',(w,h),'#263a46');d=ImageDraw.Draw(im)
 d.rounded_rectangle((14,14,w-14,h-14),radius=18,outline='#738589',width=7)
 for xx in range(28,w-29,13):
  for yy in (29,h-29):d.line((xx,yy,xx+5,yy),fill='#8b9997',width=2)
 t='/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'
 d.text((w/2,112),'ПАТРУЛЬ',anchor='mm',font=ImageFont.truetype(t,55),fill='#c5cbbd')
 d.line((78,170,w-78,170),fill='#75878a',width=4)
 d.text((w/2,226),'52',anchor='mm',font=ImageFont.truetype(t,71),fill='#a8b8b8')
 buf=io.BytesIO();im.save(buf,'JPEG',quality=93,subsampling=0,optimize=True)
 m,_=append_material(g,'Woven service chest tab | patrol',(buf.getvalue(),'image/jpeg'),.87)
 p['material']=m;p['attributes']['TEXCOORD_0']=add(g,uv,5126,'VEC2',34962)
 return {'safeExistingNode':node['name'],'tracksAndGeometryUnchanged':True}

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('kind',choices=('underlayer','service'))
 p.add_argument('source',type=Path);p.add_argument('target',type=Path);a=p.parse_args()
 g=Glb(a.source.read_bytes())
 if a.kind=='underlayer':d=underlayer(g)
 else:d={'back':[fit_back_patch(g,k) for k in BADGE],'front':chest_tab(g)}
 a.target.write_bytes(g.finish());print(json.dumps(d,ensure_ascii=False))
if __name__=='__main__':main()
