"""Non-destructive proof against the checked 10 baseline."""
import argparse,json
from pathlib import Path
import numpy as np
from e05_hair_refine import ROOT,glb,primitive,array
def test(before,after,i):
 x,old=glb(before);y,new=glb(after)
 assert all(x[k]==y[k] for k in ('nodes','skins','materials','images','textures'))
 assert new[:len(old)]==old
 no,a=primitive(x,f'actor{i}_hair');_,b=primitive(y,f'actor{i}_hair')
 m=no['mesh']
 assert x['meshes'][:m]==y['meshes'][:m] and x['meshes'][m+1:]==y['meshes'][m+1:]
 assert x['meshes'][m]['primitives'][1:]==y['meshes'][m]['primitives'][1:]
 assert a['material']==b['material']
 p=array(x,old,a['attributes']['POSITION']);q=array(y,new,b['attributes']['POSITION'])
 for k in ('TEXCOORD_0','NORMAL','JOINTS_0','WEIGHTS_0'):
  assert np.array_equal(array(x,old,a['attributes'][k]),array(y,new,b['attributes'][k])[:len(p)])
 r=np.linalg.norm(p-q[:len(p)],axis=1);assert 0<np.max(r)<(.0053 if i==21 else .0045)
 assert int((r>.00002).sum()) < 50
 return {'actor':i,'originalVerticesPreserved':len(p)-int((r>.00002).sum()),'movedOriginalVertices':int((r>.00002).sum()),'addedVertices':len(q)-len(p),'textureRigSkinClothesAndMaterialsExact':True}
if __name__=='__main__':
 arg=argparse.ArgumentParser();arg.add_argument('--root',type=Path,default=ROOT);arg.add_argument('--before',type=Path,required=True);q=arg.parse_args()
 print(json.dumps([test(q.before/f'actor{i}.glb',q.root/'assets/visual'/f'actor{i}.glb',i) for i in [21,22]]))
