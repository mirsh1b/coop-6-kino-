"""Asset-only comparison to the exact original checked-out actor sources."""
from pathlib import Path
import argparse,json
import numpy as np
from glb_material_io import Glb
from real_wardrobe import arr, BADGE

def file(root,k):return root/(k+'.glb')
def glb(root,k):return Glb(file(root,k).read_bytes())
def named(g,key):
 _,o=next((i,n) for i,n in enumerate(g.doc['nodes']) if n.get('name')==key)
 return o,g.doc['meshes'][o['mesh']]['primitives']

def verify(source,output):
 a=glb(source,'actor01');b=glb(output,'actor01')
 assert a.doc['skins']==b.doc['skins']
 for k in BADGE:
  before,_=named(a,'Kit_'+k+'_'+BADGE[k][0])
  node,p=named(b,'Kit_'+k+'_Sewn_back_panel');mat,=p
  assert node['skin']==before['skin'],k
  live=arr(b,mat['attributes']['WEIGHTS_0']);bones=arr(b,mat['attributes']['JOINTS_0'])
  assert np.max(abs(live.sum(1)-1))<5e-6 and np.max(bones)<len(a.doc['skins'][before['skin']]['joints'])
  n=arr(b,mat['attributes']['NORMAL']);assert np.max(abs(np.linalg.norm(n,axis=1)-1))<1e-5
  idx=arr(b,mat['indices']);verts=arr(b,mat['attributes']['POSITION'])
  assert len(idx)%3==0 and 30<=len(idx)//3<=320
  assert np.max(verts[:,2])<-.007
 front,old=named(a,'Kit_patrol_Pass_window');after,new=named(b,'Kit_patrol_Pass_window')
 assert front==after
 for key in ('POSITION','NORMAL','WEIGHTS_0','JOINTS_0'):
  assert np.array_equal(arr(a,old[0]['attributes'][key]),arr(b,new[0]['attributes'][key]))
 assert np.array_equal(arr(a,old[0]['indices']),arr(b,new[0]['indices']))
 before=glb(source,'actor09');now=glb(output,'actor09')
 nb,(skin0,)=named(before,'actor09_face');nn,(skin,cloth)=named(now,'actor09_face')
 assert nb==nn and before.doc['skins']==now.doc['skins']
 for key in ('POSITION','NORMAL','JOINTS_0','WEIGHTS_0'):
  bg=arr(before,skin0['attributes'][key]);assert np.array_equal(bg,arr(now,skin['attributes'][key]))
  assert np.array_equal(bg,arr(now,cloth['attributes'][key]))
 assert skin0['targets']==skin['targets']==cloth['targets']
 # Some Blender sparse morph accessors have no base bufferView. The exact
 # original binary prefix, bufferViews and accessor metadata prove these
 # sparse indices and their value buffers are carried through unchanged.
 assert now.raw[:len(before.raw)]==before.raw
 assert now.doc['bufferViews'][:len(before.doc['bufferViews'])]==before.doc['bufferViews']
 assert now.doc['accessors'][:len(before.doc['accessors'])]==before.doc['accessors']
 f0=arr(before,skin0['indices']).reshape(-1,3)
 f1=arr(now,skin['indices']).reshape(-1,3);f2=arr(now,cloth['indices']).reshape(-1,3)
 assert len(f2)==1452 and len(f1)+len(f2)==len(f0)
 assert set(map(tuple,np.concatenate([f1,f2])))==set(map(tuple,f0))
 assert set(map(tuple,f1)).isdisjoint(map(tuple,f2))
 m=now.doc['materials'][cloth['material']]
 assert m['alphaMode']=='OPAQUE' and m['pbrMetallicRoughness']['baseColorTexture'] and 'normalTexture' in m
 if file(output,'actor02').exists():assert file(source,'actor02').read_bytes()==file(output,'actor02').read_bytes()
 return dict(protagonistThreeFittedBackPanels=True,protagonistFrontOriginalGeometry=True,
             civilianTrianglesRematerialized=len(f2),civilianVerticesAndMorphsUnchanged=True,
             wholeOriginalSkinIndexSetUnchanged=True)

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
 print(json.dumps(verify(a.source,a.output)))
