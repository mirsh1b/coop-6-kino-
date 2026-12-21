"""Conservative hair-only grooming of fictional E05 adults 21/22.
Kept original assets and CC0 colour/alpha. Requires NumPy and Pillow to rebuild.
Body, eye, face, skin, rig, clothes and their binary buffer ranges remain byte-exact.
"""
from pathlib import Path
from io import BytesIO
import argparse,struct,json,math,random
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]
NCOMP={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
DTYPES={5121:'<u1',5123:'<u2',5125:'<u4',5126:'<f4'}
def glb(path):
 raw=path.read_bytes();n=struct.unpack_from('<I',raw,12)[0]
 assert raw[:4]==b'glTF' and raw[16:20]==b'JSON'
 return json.loads(raw[20:20+n]),bytearray(raw[28+n:])
def primitive(doc,stem):
 node=next(p for p in doc['nodes'] if p.get('name')==stem)
 return node,doc['meshes'][node['mesh']]['primitives'][0]
def array(doc,raw,key):
 a=doc['accessors'][key];v=doc['bufferViews'][a['bufferView']]
 assert not v.get('byteStride') and not a.get('sparse')
 return np.frombuffer(raw,dtype=DTYPES[a['componentType']],count=a['count']*NCOMP[a['type']],offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],-1).copy()
def append(g,b,data,fmt,comp,kind,bounds=False):
 while len(b)%4:b.append(0)
 text=np.ascontiguousarray(data,dtype=DTYPES[comp]).tobytes();offset=len(b);b.extend(text)
 v=len(g['bufferViews']);g['bufferViews'].append(dict(buffer=0,byteOffset=offset,byteLength=len(text),target=kind))
 i=len(g['accessors']);a=dict(bufferView=v,componentType=comp,count=len(data),type=fmt)
 if bounds:
  a.update(min=[float(x) for x in np.min(data,axis=0)],max=[float(x) for x in np.max(data,axis=0)])
 g['accessors'].append(a)
 return i
def norm(a):
 return a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-12)
def rays(points,origin,skintri):
 # Outermost intersection with this head, not an estimated sphere. Geometric safety fence.
 tri=skintri-origin;e1=tri[:,1]-tri[:,0];e2=tri[:,2]-tri[:,0];s=-tri[:,0];q=np.cross(s,e1)
 dist=np.linalg.norm(points-origin,axis=1);dirs=norm(points-origin);result=[]
 for i in range(0,len(dirs),30):
  d=dirs[i:i+30,None,:];p=np.cross(d,e2[None,:,:]);cross=(p*e1).sum(axis=-1)
  inv=np.divide(1,cross,out=np.zeros_like(cross),where=np.abs(cross)>1e-11)
  u=np.einsum('ijk,jk->ij',p,s)*inv;v=(d*q).sum(axis=-1)*inv;t=np.einsum('ij,ij->i',e2,q)[None,:]*inv
  good=(np.abs(cross)>1e-11)&(u>=-1e-6)&(v>=-1e-6)&(u+v<=1.000001)&(t>0)
  result.extend(np.where(good,t,0).max(axis=1))
 return dist-np.array(result)
def colorlin(s):
 return np.where(s<=.04045,s/12.92,((s+.055)/1.055)**2.4)
def faded_temple(doc,raw,face,headY,base,hairtri):
 # A shallow physical follicle surface under Lev's sparse temple cards. Its colour fades
 # all the way to his original sampled skin pigment, avoiding a black painted helmet edge.
 A=face['attributes'];pos=array(doc,raw,A['POSITION']);nor=array(doc,raw,A['NORMAL'])
 u=array(doc,raw,A['TEXCOORD_0']);j=array(doc,raw,A['JOINTS_0']);w=array(doc,raw,A['WEIGHTS_0'])
 faceidx=array(doc,raw,face['indices']).reshape(-1,3)
 x,y,z=pos.T
 def soft(a):
  t=np.clip(a,0,1);return t*t*(3-2*t)
 fore=soft((z-.104)/.035)
 within=(y>headY-.177)&(z<.151)
 radial=np.zeros(len(pos),dtype=float)
 radial[within]=rays(pos[within],base,hairtri)
 covered=soft((-radial-.0003)/.0054)
 # No eyebrow or cheek colour edits: below the original hair envelope the layer does not exist.
 density=soft((y-headY+.160-.035*fore)/.050)*covered
 density*=.97-.16*(x>0)
 chosen=faceidx[(density[faceidx].max(axis=1)>.069)&(y[faceidx].min(axis=1)>headY-.183)&(z[faceidx].max(axis=1)<.150)]
 if not len(chosen):return None
 keys,indices=np.unique(chosen,return_inverse=True)
 p0=pos[keys];n=nor[keys];strength=density[keys]
 offset=.00091+.00044*strength
 P=p0+norm(p0-base)*offset[:,None]
 im=doc['images'][doc['textures'][doc['materials'][face['material']]['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]
 bv=doc['bufferViews'][im['bufferView']];o=bv.get('byteOffset',0)
 texture=np.asarray(Image.open(BytesIO(raw[o:o+bv['byteLength']])).convert('RGB'));hh,ww=texture.shape[:2]
 rgb=colorlin(texture[np.clip((u[keys,1]*hh).astype(int),0,hh-1),np.clip((u[keys,0]*ww).astype(int),0,ww-1)]/255)
 noise=.87+.075*np.sin(np.dot(p0,[627,408,231]))+.055*np.sin(np.dot(p0,[1123,1569,-1467]))
 dark=np.array([.041,.029,.021]);alpha=np.clip(strength*1.52,0,1)
 B=(1-(.92*strength*noise)[:,None])*rgb+(.92*strength*noise)[:,None]*dark
 C=np.concatenate((B,alpha[:,None]),axis=1)
 mid=len(doc['materials'])
 doc['materials'].append({'name':'actor21_hair_stubble','alphaMode':'MASK','alphaCutoff':.078,'doubleSided':False,
    'pbrMetallicRoughness':{'baseColorFactor':[1,1,1,1],'roughnessFactor':.92,'metallicFactor':0},
    'extensions':{'KHR_materials_specular':{'specularFactor':.19}}})
 attrs={'POSITION':append(doc,raw,P,'VEC3',5126,34962,True),'NORMAL':append(doc,raw,n,'VEC3',5126,34962),
     'COLOR_0':append(doc,raw,C,'VEC4',5126,34962),
     'JOINTS_0':append(doc,raw,j[keys],'VEC4',doc['accessors'][A['JOINTS_0']]['componentType'],34962),
     'WEIGHTS_0':append(doc,raw,w[keys],'VEC4',5126,34962)}
 return {'attributes':attrs,'indices':append(doc,raw,indices.reshape(-1),'SCALAR',5123,34963),'material':mid}
def comb(doc,raw,i):
 name=f'actor{i}';node,h=primitive(doc,name+'_hair');_,face=primitive(doc,name+'_face');A=h['attributes']
 pos=array(doc,raw,A['POSITION']);nor=array(doc,raw,A['NORMAL']);uv=array(doc,raw,A['TEXCOORD_0'])
 facepos=array(doc,raw,face['attributes']['POSITION']);fidx=array(doc,raw,face['indices']).reshape(-1,3)
 headY=facepos[:,1].max();headFace=facepos[fidx]
 skull=headFace[headFace[:,:,1].min(axis=1)>headY-.234];base=np.array([0,headY-.092,.056 if i==21 else .059])
 gp=rays(pos,base,skull);move=np.zeros(len(pos),dtype=float)
 # Easing is intentionally asymmetric: strand crest and temple return don't have one straight cap edge.
 x,y,z=pos.T;blend=np.clip((y-headY+.103)/.103,0,1)
 crest=.49+.51*(.5+.5*np.sin(x*(89 if i==21 else 115)+z*33))
 limit=np.maximum(0,(gp-.0015)*.51)
 move=np.minimum(limit,(.001+.0058*blend)*crest)*(gp>0)
 side=np.clip((np.abs(x)-.038)/.037,0,1)*np.clip((z-.018)/.085,0,1)
 move=np.minimum(limit,move+side*.0021*(.77+.23*np.sin(52*z+23*x)))
 carved=pos-norm(pos-base)*move[:,None]
 ng=rays(carved,base,skull);mask=(gp>.002)&(ng<.00137)
 carved[mask]=pos[mask];ng[mask]=gp[mask]
 assert np.min(ng[gp>.002])>=.0013
 # Read actual card texels. The flyaways take roots only from existing opaque conditioned fibers.
 m=doc['materials'][h['material']];pbr=m['pbrMetallicRoughness'];factor=np.asarray(pbr.get('baseColorFactor',[1,1,1,1]))[:3]
 im=doc['images'][doc['textures'][pbr['baseColorTexture']['index']]['source']];bv=doc['bufferViews'][im['bufferView']]
 byte=bv.get('byteOffset',0);img=np.array(Image.open(BytesIO(raw[byte:byte+bv['byteLength']])).convert('RGBA'))
 hh,ww=img.shape[:2];tex=img[np.clip((uv[:,1]*hh).astype(int),0,hh-1),np.clip((uv[:,0]*ww).astype(int),0,ww-1)]
 if i==21:
  # Source Lev's left-temple cards cut through more than a centimetre of actual skin.
  # Lift the exposed temple and frontal edge to the underlying head surface; rear root anchors stay embedded.
  temple=((abs(x)>.041)&(z>-.018)&(y>headY-.157))|((z>.046)&(y>headY-.119))
  scale=np.clip((y-headY+.169)/.020,0,1)*np.clip((z+.027)/.029,0,1)
  raise_by=np.where(temple,np.maximum(0,.00185-ng)*scale,0)
 else:
  # Zoya's internals include long tucked panels: preserve deep anchoring, only free the visible edge.
  temple=(abs(x)>.047)&(z>.005)&(y>headY-.111)&(gp>-.008)
  scale=np.clip((y-headY+.132)/.023,0,1)
  raise_by=np.where(temple,np.maximum(0,.00145-ng)*scale,0)
 visible_before=int(np.sum(temple&(tex[:,3]>130)&(gp<0)))
 carved+=norm(carved-base)*raise_by[:,None];ng=rays(carved,base,skull)
 visible_after=int(np.sum(temple&(tex[:,3]>130)&(ng<0)))
 assert visible_after<=max(1,visible_before//3),(i,visible_before,visible_after)
 # Two rows of abbreviated frontal/temple fibers, following the original short crop or tucked bob.
 roots=[];rg=random.Random(920+i)
 elig=np.where((tex[:,3]>170)&(ng>.0022)&(ng<.023)&(y>headY-.124)&(z>.018))[0]
 assert len(elig)>25,(i,len(elig))
 for side0,side1 in [(-.081,-.026),(-.024,.023),(.025,.081)]:
  group=[j for j in elig if side0<=x[j]<=side1]
  assert group
  # Alternate standoff: no line of identically-spaced ribbon roots.
  rg.shuffle(group)
  best=sorted(group,key=lambda j:float((1.1*(y[j]-headY) if abs(x[j])>.026 else .35*(y[j]-headY))-.8*z[j]+rg.uniform(-.041,.041)))
  for j in best:
   if not any(np.linalg.norm(carved[j]-carved[k])<.0074 for k in roots):roots.append(j)
   if sum(side0<=x[k]<=side1 for k in roots)>=15:break
 P=[];N=[];C=[];J=[];W=[];idx=[];gaps=[]
 js=array(doc,raw,A['JOINTS_0']);ws=array(doc,raw,A['WEIGHTS_0'])
 for j in roots:
  origin=carved[j].astype(float);orient=norm(origin-base)
  isSide=abs(origin[0])>.043;hand=-1 if origin[0]<0 else 1
  blendDirection=norm(np.array([hand if isSide else (.36 if i==21 else -.64),-1,.51 if i==21 else .44]))
  tangent=norm(blendDirection-orient*np.dot(orient,blendDirection));twist=norm(np.cross(tangent,orient))
  reach=rg.uniform(.005,.014 if i==21 else .018)
  curl=rg.uniform(-.0038,.0038)
  radians=.0060 if i==22 else .0045
  rows=[]
  for t in (0,.25,.52,.78,1):
   p=origin+tangent*(reach*t)+orient*(radians*t+.0010*t*t)+twist*(curl*t*t-.0008*t)
   width=rg.uniform(.00046,.00107)*(1-t*.88)+.000063
   rows.extend([p-twist*width*.5,p+twist*width*.5])
  gm=rays(np.asarray(rows),base,skull)
  if gm.min()<.0008:continue
  start=len(P);P.extend(rows);gaps.append(float(gm.min()))
  col=np.clip(colorlin(tex[j,:3]/255)*factor*rg.uniform(.83,1.31),.015,.37)
  for t in range(5):
   for s in (-1,1):
    N.append(norm(orient+twist*s*.11));C.append([*np.clip(col*(.81+.26*t/4+s*.061),0,.74),1])
    J.append(js[j]);W.append(ws[j])
   if t:
    k=start+2*t;idx+= [k-2,k-1,k,k,k-1,k+1]
 assert len(gaps)>=16,(i,len(roots),len(gaps))
 h['attributes']['POSITION']=append(doc,raw,carved,'VEC3',5126,34962,True)
 m['name']=f'actor{i}_hair_cards'
 pbr['roughnessFactor']=.889 if i==21 else .902;pbr['metallicFactor']=0
 m.setdefault('extensions',{})['KHR_materials_specular']={'specularFactor':.210 if i==21 else .23}
 mat=len(doc['materials'])
 doc['materials'].append({'name':f'actor{i}_hair_fiber',
  'doubleSided':True,'pbrMetallicRoughness':{'baseColorFactor':[1,1,1,1],'roughnessFactor':.91,'metallicFactor':0},
  'extensions':{'KHR_materials_specular':{'specularFactor':.16}}})
 at={'POSITION':append(doc,raw,P,'VEC3',5126,34962,True),'NORMAL':append(doc,raw,N,'VEC3',5126,34962),
     'COLOR_0':append(doc,raw,C,'VEC4',5126,34962),
     'JOINTS_0':append(doc,raw,J,'VEC4',doc['accessors'][A['JOINTS_0']]['componentType'],34962),
     'WEIGHTS_0':append(doc,raw,W,'VEC4',5126,34962)}
 doc['meshes'][node['mesh']]['primitives'].append({'attributes':at,'indices':append(doc,raw,idx,'SCALAR',5123,34963),'material':mat})
 if i==21:
  layer=faded_temple(doc,raw,face,headY,base,carved[array(doc,raw,h['indices']).reshape(-1,3)])
  assert layer
  doc['meshes'][node['mesh']]['primitives'].append(layer)
 return {'actor':i,'hairOriginalVertices':len(pos),'shiftedHairVertices':int(np.sum(move>.0002)),
  'fieldMaxMm':round(1000*float(np.max(np.linalg.norm(pos-carved,axis=1))),3),'templeInsideBefore':visible_before,'templeInsideAfter':visible_after,
  'fixedShellCoverageMinMm':round(1000*float(np.min(ng[gp>.002])),3),'taperedStrands':len(gaps),
  'hairAddedTriangles':len(idx)//3,'closestAddedFiberToScalpMm':round(1000*min(gaps),3),
  'beforeSpecular':.56,'afterSpecular':m['extensions']['KHR_materials_specular']['specularFactor']}
def refine(source,dest,i):
 doc,raw=glb(source);answer=comb(doc,raw,i)
 while len(raw)%4:raw.append(0)
 doc['buffers'][0]['byteLength']=len(raw)
 j=json.dumps(doc,separators=(',',':'),allow_nan=False).encode();j+=b' '*((-len(j))%4)
 dest.write_bytes(struct.pack('<III',0x46546c67,2,len(raw)+len(j)+28)+struct.pack('<II',len(j),0x4e4f534a)+j+struct.pack('<II',len(raw),0x004e4942)+raw)
 return answer
if __name__=='__main__':
 arg=argparse.ArgumentParser();arg.add_argument('--root',type=Path,default=ROOT);arg.add_argument('--before',type=Path,required=True);q=arg.parse_args()
 print(json.dumps([refine(q.before/f'actor{i}.glb',q.root/'assets/visual'/f'actor{i}.glb',i) for i in (21,22)]))
