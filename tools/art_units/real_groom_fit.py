"""Anatomically conform existing authored brows and refine Timur's short crop.

All models are original local licensed production geometry; no identity, age,
pose, eye, hair colour or costume substitution. The existing E08 corrective
fringe remains the basis for the take-specific copy. New wisps use the original
opaque card pixels and exactly their root skin weights. An ordinary hardware
High camera can review before/after; this tool does not launch a renderer.
"""
from pathlib import Path
import argparse,json,random,sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'art'))
from glb_material_io import Glb,smooth
from real_hair import put
from real_wardrobe import arr
from e05_hair_refine import append, norm, rays, colorlin

ASSETS=('actor07','actor07_e08_take','actor09','actor15')
SCOPED=('actor07_e08_take','actor09','actor15')


def named(g,k):
 i,n=next((i,n) for i,n in enumerate(g.doc['nodes']) if n.get('name')==k)
 p,=g.doc['meshes'][n['mesh']]['primitives'][:1]
 return i,n,p


def map_pixels(g,p):
 m=g.doc['materials'][p['material']]
 base=m['pbrMetallicRoughness']['baseColorTexture']['index']
 return np.asarray(g.source_for(base).convert('RGBA'))


def pixel(im,uv):
 h,w=im.shape[:2];u=np.clip(np.floor(uv[:,0]*w),0,w-1).astype(int);v=np.clip(np.floor(uv[:,1]*h),0,h-1).astype(int)
 return im[v,u]


def datum(g,f):
 a=f['attributes'];vert=arr(g,a['POSITION']);tri=arr(g,f['indices']).reshape(-1,3)
 top=float(vert[:,1].max());origin=np.array([0,top-.092,.053]);skull=vert[tri];keep=(skull[:,:,1].min(1)>top-.225)
 return vert,tri,keep,top,origin


def delta(g,i):
 a=g.doc['accessors'][i];out=np.zeros((a['count'],3),dtype='f') if 'bufferView' not in a else arr(g,i)
 if 'sparse' in a:
  s=a['sparse']
  def get(part,dtype,count):
   x=s[part];v=g.doc['bufferViews'][x['bufferView']];off=x.get('byteOffset',0)+v.get('byteOffset',0)
   return np.frombuffer(g.raw,dtype=dtype,offset=off,count=count)
  index=get('indices',{5121:'<u1',5123:'<u2',5125:'<u4'}[s['indices']['componentType']],s['count'])
  out[index]=get('values','<f4',s['count']*3).reshape(-1,3)
 return out


def eyebrow(g,face,p):
 f,fi,valid,top,origin=datum(g,face)
 a=p['attributes'];pos=arr(g,a['POSITION']);uv=arr(g,a['TEXCOORD_0'])
 im=map_pixels(g,p);mask=pixel(im,uv)[:,3]>=80
 # Keep the no-texture flat card from z-fighting with curved skin. Use the
 # original sparse brow deformation with its ordinary game envelope rather
 # than designing only against rigid neutral rest. Ray clearance can be
 # lower in-between, so native actual mid-shot remains the artistic gate.
 skull=f[fi][valid];d=[]
 browMorph=face['targets'][4]['POSITION'];d0=delta(g,browMorph)
 for strength in [0,.024,.154]:d.append(rays(pos,origin,(f+d0*strength)[fi][valid]))
 before=np.min(d,axis=0);m=np.clip(.00057-before,0,.00191);off=norm(pos-origin)*m[:,None]
 after=[];new=pos+off
 for strength in [0,.024,.154]:after.append(rays(new,origin,(f+d0*strength)[fi][valid]))
 safe=np.min(after,axis=0)
 assert np.min(safe)>-.00010 and not np.any(mask&(safe<.00028))
 assert np.max(m)<.00192 and np.count_nonzero(m) and (mask&(before<0)).sum()>0
 # Interior triangle texels are a stronger check than manifold vertices that
 # often sit around the blank edges. These samples represent existing opaque
 # brow colour only; no face widening or custom eye morph.
 idx=arr(g,p['indices']).reshape(-1,3)
 bary=np.array([(i/7,j/7,1-(i+j)/7) for i in range(1,7) for j in range(1,7-i+1) if i+j<7])
 sample=lambda v:np.einsum('xs,fsd->fxd',bary,v[idx]).reshape(-1,v.shape[1])
 uvwide=sample(uv);sw=pixel(im,uvwide)[:,3]>=80
 old_area=sample(pos)[sw];new_area=sample(new)[sw]
 d_area=[];n_area=[]
 for strength in [0,.024,.154]:
  actual=(f+d0*strength)[fi][valid];d_area.append(rays(old_area,origin,actual));n_area.append(rays(new_area,origin,actual))
 old_area_hit=(np.min(d_area,axis=0)<0).sum();new_area_hit=(np.min(n_area,axis=0)<0).sum()
 assert new_area_hit<=max(1,old_area_hit//3),(old_area_hit,new_area_hit)
 acc=g.doc['accessors'][a['POSITION']];acc['min']=new.min(0).tolist();acc['max']=new.max(0).tolist()
 put(g,a['POSITION'],new)
 return dict(probes=len(pos),opaqueProbeCount=int(mask.sum()),afterClearanceMm=round(1000*float(safe.min()),3),
   intersections=[int((before<0).sum()),int((safe<0).sum())],
   opaqueIntersections=[int((mask&(before<0)).sum()),int((mask&(safe<0)).sum())],
   maxMovementMm=round(1000*float(m.max()),3),opaqueTriangleSamples=int(sw.sum()),
   opaqueTriangleIntersections=[int(old_area_hit),int(new_area_hit)],boundBrowMorphStrengths=[0,.024,.154])


def normals(old,new,nor,ind):
 # Transfer per-vertex shading as a change of actual surface tangent, not a
 # flat recomputed helmet normal. Weld only positions to preserve UV seams.
 _,weld=np.unique(np.rint(old*10**6).astype(int),axis=0,return_inverse=True)
 def mesh_norm(v):
  packed=np.zeros((weld.max()+1,3),dtype=float);t=v[ind]
  area=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
  for i in range(3):np.add.at(packed,weld[ind[:,i]],area)
  return norm(packed)[weld]
 n0,n1=mesh_norm(old),mesh_norm(new);axis=np.cross(n0,n1);cos=np.sum(n0*n1,axis=1)
 k1=np.cross(axis,nor);k2=np.cross(axis,k1);good=(cos>.5)&(np.linalg.norm(axis,axis=1)>.0001)
 n=nor.copy();n[good]=norm(nor[good]+k1[good]+k2[good]/(1+cos[good,None]))
 return n


def short_crop(g,actor,face):
 f,fi,valid,top,origin=datum(g,face);skull=f[fi][valid]
 iid,node,p=named(g,actor+'_hair');d=g.doc; a=p['attributes'];pos=arr(g,a['POSITION']);uv=arr(g,a['TEXCOORD_0']);ind=arr(g,p['indices']).reshape(-1,3)
 x,y,z=pos.T;n=arr(g,a['NORMAL']);gap=rays(pos,origin,skull)
 cap=smooth(y,top-.150,top-.037) * (.66+.34*smooth(z,.006,.116))
 amber=0.82+.18*np.sin((x+.036)*47.3+z*38)
 flatten=(.0023+.0053*cap)*cap*amber
 # Pull the bulging comb closer to the scalp above visible eyebrows, no
 # movement down into the eyes. The previously authored outside and inside
 # roots remain safe, and the original hairline cannot become a hole.
 move=np.minimum(flatten,np.maximum(0,(gap-.0018)*.50))
 new=pos-norm(pos-origin)*move[:,None];clear=rays(new,origin,skull)
 residual=(gap>.0022)&(clear<.00138);new[residual]=pos[residual];clear[residual]=gap[residual]
 assert np.min(clear[gap>.0022])>.00135
 old_norm=arr(g,a['NORMAL']);fresh_norm=normals(pos,new,old_norm,ind)
 ac=d['accessors'][a['POSITION']];ac['min']=new.min(0).tolist();ac['max']=new.max(0).tolist();put(g,a['POSITION'],new);put(g,a['NORMAL'],fresh_norm)
 tx=pixel(map_pixels(g,p),uv)
 m=d['materials'][p['material']];solar=np.array(m['pbrMetallicRoughness'].get('baseColorFactor',(1.,1.,1.,1.)))[:3]
 m.setdefault('extensions',{})['KHR_materials_specular']={'specularFactor':.242}
 # Purposeful compact fiber rows along sweep and temples, not random frizz.
 # They may not point towards or intersect the original exposed eyebrows.
 field=np.where((tx[:,3]>=152)&(clear>.0032)&(clear<.019)&(y>top-.106)&(z>.018))[0]
 rng=random.Random(921071);chosen=[]
 for lo,hi in ((-.077,-.029),(-.029,.026),(.026,.078)):
  eligible=[j for j in field if lo<x[j]<=hi]
  assert eligible
  eligible.sort(key=lambda i: .47*(pos[i,1]-top)-.41*pos[i,2]+rng.uniform(-.041,.041))
  stems=[]
  for ii in eligible:
   if any(np.linalg.norm(new[ii]-new[j])<.0085 for j in chosen):continue
   chosen.append(ii);stems.append(ii)
   if len(stems)>=17:break
 P=[];N=[];COL=[];J=[];W=[];I=[];rows=[]
 joint=arr(g,a['JOINTS_0']);weight=arr(g,a['WEIGHTS_0'])
 for i in chosen:
  start=new[i].astype(float);outside=norm(start-origin)
  direction=norm(np.array([-.87,-.25,.25]) if abs(start[0])<.049 else np.array([-.44,-.73,.19]))
  tangent=norm(direction-outside*np.dot(direction,outside));binormal=norm(np.cross(tangent,outside))
  length=rng.uniform(.0058,.0141);stand=rng.uniform(.0015,.0048);curl=rng.uniform(-.0021,.0021)
  width=rng.uniform(.00079,.00160);verts=[]
  for k,t in enumerate((0,.24,.50,.76,1.)):
   p0=start+tangent*(length*t)+outside*(stand*t+.0005*t*t)+binormal*(curl*t*t)
   thick=(width*(1-.89*t)+.00013)*.5
   verts.extend([p0-binormal*thick,p0+binormal*thick])
  va=np.asarray(verts);c=rays(va,origin,skull)
  if c.min()<.0019 or va[:,1].min()<top-.093:continue
  rows.append(c.min());k0=len(P);P.extend(verts)
  color=np.clip(colorlin(tx[i,:3]/255)*solar*rng.uniform(.92,1.26),.010,.22)
  for k,t in enumerate((0,.24,.50,.76,1.)):
   for s in (-1,1):
    N.append(norm(outside+binormal*s*.14));COL.append([*np.clip(color*(.88+.20*t+s*.053),0.,1.),1.])
    J.append(joint[i]);W.append(weight[i]);
   if k:
    q=k0+2*k;I.extend((q-2,q-1,q,q,q-1,q+1))
 assert 12<=len(rows)<=51
 materials=d['materials'];material=len(materials)
 materials.append(dict(name=actor+'_feathered_tips',doubleSided=True,pbrMetallicRoughness=dict(baseColorFactor=[1,1,1,1],roughnessFactor=.92,metallicFactor=0.),extensions={'KHR_materials_specular':{'specularFactor':.182}}))
 attr={'POSITION':append(d,g.raw,P,'VEC3',5126,34962,True),'NORMAL':append(d,g.raw,N,'VEC3',5126,34962),
       'COLOR_0':append(d,g.raw,COL,'VEC4',5126,34962),
       'JOINTS_0':append(d,g.raw,J,'VEC4',d['accessors'][a['JOINTS_0']]['componentType'],34962),
       'WEIGHTS_0':append(d,g.raw,W,'VEC4',5126,34962)}
 ii=append(d,g.raw,I,'SCALAR',5123,34963)
 branches=[n['children'] for n in d['nodes'] if iid in n.get('children',[])]+[s['nodes'] for s in d['scenes'] if iid in s['nodes']]
 assert len(branches)==1 and 'children' not in node
 newNode={k:v for k,v in node.items() if k not in ('mesh','name')};newNode.update(mesh=len(d['meshes']),name=actor+'_hair_tips');branches[0].append(len(d['nodes']));d['nodes'].append(newNode)
 d['meshes'].append(dict(name=actor+'_hair_tips',primitives=[dict(material=material,attributes=attr,indices=ii)]))
 return dict(movingCrownVertices=int((move>.00016).sum()),shortCropMaxMm=round(float(np.max(np.linalg.norm(new-pos,axis=1))*1000),3),
    safeScalpClearanceMm=round(float(np.min(clear[gap>.0022])*1000),3),groomRibbons=len(rows),addedTriangles=len(I)//3,
    closestNewStrandFromScalpMm=round(float(min(rows)*1000),3),originalEyeJacobiansTouched=False)


def fit(key,s,t,*,hair=False):
 g=Glb(s.read_bytes());actor=key.split('_')[0]
 _,_,head=named(g,actor+'_face');_,_,brow=named(g,actor+'_eyebrows')
 if any(n['name']==actor+'_hair_tips' for n in g.doc['nodes']):raise ValueError('use original contiguous pass, not another groom build')
 report={'asset':key,'brow':eyebrow(g,head,brow)}
 if hair and actor=='actor07':report['hair']=short_crop(g,actor,head)
 t.write_bytes(g.finish());report['growth']=t.stat().st_size-s.stat().st_size
 return report


if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,required=True,help='directory of input visual GLBs, pinned stock or exact V11');p.add_argument('--output',type=Path,required=True)
 p.add_argument('--asset',action='append',choices=ASSETS);p.add_argument('--hair',action='store_true',help='optional separate short-crop fiber pass for Timur');u=p.parse_args();u.output.mkdir(parents=True,exist_ok=True)
 rows=[]
 for key in u.asset or SCOPED:
  f=key+'.glb';rows.append(fit(key,u.root/f,u.output/f,hair=u.hair))
 print(json.dumps(rows,ensure_ascii=False,indent=2))
