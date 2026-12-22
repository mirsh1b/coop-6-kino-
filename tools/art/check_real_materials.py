"""Prove texture, rig and fitting invariants for the V11 authored pilot.

Usage: check_real_materials.py ORIGINAL_VISUAL_DIR DERIVATIVE_VISUAL_DIR
where ORIGINAL_VISUAL_DIR uses the fitted V10 actor01/actor09 exact bytes.
This verifies inputs and texture budgets, not artistic acceptance or A/V.
"""
from pathlib import Path
import argparse,json,math
import numpy as np
from glb_material_io import Glb
from real_hair import refit
from real_materials import ACTORS,pass_one,profile
from real_wardrobe import arr


def buffer(g,i):
 v=g.doc['bufferViews'][i];start=v.get('byteOffset',0)
 return g.raw[start:start+v['byteLength']]


def referenced_views(acc):
 out=[]
 if 'bufferView' in acc:out.append(acc['bufferView'])
 if 'sparse' in acc:
  out.extend(acc['sparse'][part]['bufferView'] for part in ('indices','values'))
 return out


def verify_one(asset,before,after):
 a=Glb(before);b=Glb(after);ga,gb=a.doc,b.doc
 for field in ('scene','scenes','nodes','skins','meshes','animations','samplers','extensionsUsed'):
  assert ga.get(field)==gb.get(field),(asset,field)
 assert len(ga['accessors'])==len(gb['accessors']) and len(ga['materials'])==len(gb['materials'])
 allowed={}
 if asset=='actor08':
  hair=next(n for n in ga['nodes'] if n['name']=='actor08_hair')
  prim,=ga['meshes'][hair['mesh']]['primitives']
  allowed={prim['attributes'][k]:k for k in ('POSITION','NORMAL')}
  assert len(allowed)==2
 for i,(x,y) in enumerate(zip(ga['accessors'],gb['accessors'])):
  tag=allowed.get(i)
  xx={k:v for k,v in x.items() if not (tag=='POSITION' and k in ('min','max'))}
  yy={k:v for k,v in y.items() if not (tag=='POSITION' and k in ('min','max'))}
  assert xx==yy,(asset,i)
  if tag:
   assert 'sparse' not in x
   p=arr(a,i);q=arr(b,i);active=np.any(p!=q,1)
   assert active.any()
   if tag=='POSITION':
    assert np.array_equal(p[:,:2],q[:,:2])
    assert np.max(p[active,1])<1.279 and np.min(q[:,2]-p[:,2])>-.072
   else:assert np.max(np.abs(np.linalg.norm(q[active],axis=1)-1))<2e-6
  else:
   for v in referenced_views(x):assert buffer(a,v)==buffer(b,v),(asset,i,v)
 touched=blends=added=estimate=0
 for x,y in zip(ga['materials'],gb['materials']):
  p,q=[v.get('pbrMetallicRoughness',{}) for v in (x,y)]
  is_authored=(y.get('extras') or {}).get('p52RealMaterial')==1
  if not is_authored:
   assert x==y
   for material in (x,p):
    for tag in (k for k in material if k.endswith('Texture')):
     t=material[tag]['index'];sa=ga['textures'][t]['source'];sb=gb['textures'][t]['source']
     assert sa==sb and ga['images'][sa]==gb['images'][sb]
     v=ga['images'][sa]['bufferView'];assert buffer(a,v)==buffer(b,v)
   continue
  touched+=1
  ia,ib=a.source_for(p['baseColorTexture']['index']),b.source_for(q['baseColorTexture']['index'])
  assert ia.size==ib.size
  k=profile(y['name'],asset.split('_e08_')[0])
  assert k is not None
  if k in ('brow','hair'):
   aa,ab=[np.asarray(z.getchannel('A')) for z in (ia,ib)]
   assert x['alphaMode']=='BLEND' and y['alphaMode']=='MASK' and y['alphaCutoff']==.31
   assert np.all(ab[aa==0]==0) and np.all(ab>=aa)
   if 'braid' in y['name']:assert np.all(ab>=80) and np.all(aa>=80) # original texture is opaque
   else:assert (ab>=80).sum()>(aa>=80).sum()
   blends+=1
  elif k in ('skin','cloth'):
   for slot,p0,p1,maxside in (('normalTexture',x,y,512),('metallicRoughnessTexture',p,q,256)):
    if slot in p0:
     t=p0[slot]['index'];sa=ga['textures'][t]['source'];v=ga['images'][sa]['bufferView']
     assert p1[slot]==p0[slot] and buffer(a,v)==buffer(b,v)
     continue
    assert slot in p1
    img=b.source_for(p1[slot]['index']);lo,hi=img.size
    assert 8<=lo<=maxside and 8<=hi<=maxside
    image=np.asarray(img)
    if slot=='normalTexture':assert np.min(image[:,:,2])>230 and np.std(image[:,:,:2])>.25
    else:assert np.max(image[:,:,2])==0 and np.std(image[:,:,1])>.6
    # Bound extra RGBA8 residency at complete mip chains, not a local FPS claim.
    estimate+=math.ceil(4*lo*hi*4/3);added+=1
 assert touched>=5 and blends==2 and added==len(gb['images'])-len(ga['images'])
 return dict(asset=asset,authoredMaterials=touched,retainedSoftEdgeMasks=blends,
             addedMaps=added,extraRGBA8MipEstimate=estimate,
             byteGrowth=len(after)-len(before),unchangedAccessors=len(ga['accessors'])-len(allowed))


def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('output',type=Path)
 p.add_argument('--rebuild',type=Path);u=p.parse_args();rows=[]
 if u.rebuild:u.rebuild.mkdir(parents=True,exist_ok=True)
 for asset in ACTORS:
  name=asset+'.glb';a=(u.source/name).read_bytes();b=(u.output/name).read_bytes()
  row=verify_one(asset,a,b)
  if u.rebuild:
   target=u.rebuild/name
   if asset=='actor08':
    raw=target.with_suffix('.maps.glb');pass_one(asset,a,raw)
    row['braid']=refit(raw.read_bytes(),target)
   else:pass_one(asset,a,target)
   assert target.read_bytes()==b,asset
  rows.append(row)
 assert sum(v['extraRGBA8MipEstimate'] for v in rows)<40_000_000
 print(json.dumps(rows,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
