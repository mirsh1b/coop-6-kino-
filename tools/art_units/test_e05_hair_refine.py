"""Verifies exactly the scope we promise: head/rig untouched, tapered fibers remain attached."""
import argparse,json
from pathlib import Path
import numpy as np
from e05_hair_refine import ROOT,glb,primitive,array,rays
def test(old,new,i):
 p,b=glb(old);q,after=glb(new)
 assert q['skins']==p['skins'] and q['nodes']==p['nodes'] and after[:len(b)]==b
 assert q['images']==p['images'] and q['textures']==p['textures']
 node,before=primitive(p,f'actor{i}_hair');_,changed=primitive(q,f'actor{i}_hair')
 assert q['meshes'][:node['mesh']]==p['meshes'][:node['mesh']]
 assert q['meshes'][node['mesh']+1:]==p['meshes'][node['mesh']+1:]
 assert all(before['attributes'][k]==changed['attributes'][k] for k in before['attributes'] if k!='POSITION')
 x0=array(p,b,before['attributes']['POSITION']);x1=array(q,after,changed['attributes']['POSITION'])
 diff=np.linalg.norm(x0-x1,axis=1)
 assert len(diff)==len(x0) and max(diff)<(.019 if i==21 else .011) and max(diff)>.0045
 _,face=primitive(q,f'actor{i}_face')
 pos=array(q,after,face['attributes']['POSITION']);idx=array(q,after,face['indices']).reshape(-1,3)
 headY=pos[:,1].max();tris=pos[idx];tri=tris[tris[:,:,1].min(axis=1)>headY-.234];base=np.array([0,headY-.092,.056 if i==21 else .059])
 beforegap=rays(x0,base,tri);aftergap=rays(x1,base,tri)
 assert (aftergap[beforegap>.002]>.0013).all()
 x,y,z=x0.T
 if i==21: temple=((abs(x)>.041)&(z>-.018)&(y>headY-.157))|((z>.046)&(y>headY-.119))
 else:temple=(abs(x)>.047)&(z>.005)&(y>headY-.111)&(beforegap>-.008)
 a=int(np.sum(temple&(beforegap<-.0005)));b0=int(np.sum(temple&(aftergap<-.0005)))
 assert b0<=max(1,a//3)
 assert np.max(np.linalg.norm(x0[beforegap>.004]-x1[beforegap>.004],axis=1))<.0074
 ext=q['meshes'][node['mesh']]['primitives'][1];attr=ext['attributes']
 fibers=array(q,after,attr['POSITION']);weights=array(q,after,attr['WEIGHTS_0']);joints=array(q,after,attr['JOINTS_0'])
 assert len(fibers)%10==0 and len(fibers)>=160 and (joints<len(p['skins'][0]['joints'])).all()
 assert np.isclose(weights.sum(axis=1),1,atol=.0002).all() and (weights>=0).all()
 strip=np.linalg.norm(fibers[::2]-fibers[1::2],axis=1).reshape(-1,5)
 assert (strip[:,-1]<strip[:,0]*.5).all()
 gaps=rays(fibers,base,tri)
 assert gaps.min()>.0008
 m=q['materials'][changed['material']];pm=p['materials'][before['material']]
 assert m['pbrMetallicRoughness']['baseColorTexture']==pm['pbrMetallicRoughness']['baseColorTexture']
 assert m['pbrMetallicRoughness']['roughnessFactor']>=.885
 assert m['extensions']['KHR_materials_specular']['specularFactor']<=.23
 return {'actor':i,'strands':len(fibers)//10,'shifted':int(np.sum(diff>.0002)),'maximumSilhouetteShiftMm':round(1000*float(max(diff)),3),
  'templeIntersectingBefore':a,'templeIntersectingAfter':b0,'clearanceScalpMm':round(1000*min(gaps),3),'preservedJoints':len(q['skins'][0]['joints']),
  'faceRigClothOriginalBufferBytes':len(b),'binaryExact':True}
if __name__=='__main__':
 arg=argparse.ArgumentParser();arg.add_argument('--root',type=Path,default=ROOT);arg.add_argument('--before',type=Path,required=True);q=arg.parse_args()
 print(json.dumps([test(q.before/f'actor{i}.glb',q.root/'assets/visual'/f'actor{i}.glb',i) for i in (21,22)]))
