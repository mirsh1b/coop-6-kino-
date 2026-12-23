"""The E09.S02-only stock/mineral-floor finish. Read the actual binary, not a manifest."""
from io import BytesIO
import unittest
import numpy as np
from PIL import Image
from test_e09_shift_bay import glb,bounds,SHELL,OUT,PREFIX
def data(g,b,id):
 a=g['accessors'][id];v=g['bufferViews'][a['bufferView']];w={'VEC3':3,'SCALAR':1}[a['type']]
 return np.frombuffer(b,dtype={5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']],count=a['count']*w,offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape((-1,w))
def package_sets(g,b):
 mesh=next(m for m in g['meshes'] if m['name']=='p52_return_perimeter')
 old=[];other=[]
 for p in mesh['primitives']:
  if g['materials'][p['material']]['name'] not in ('p52_kraft','p52_wrap'):continue
  pos=data(g,b,p['attributes']['POSITION']);inds=data(g,b,p['indices']).ravel().reshape(-1,3)
  for tri in inds:
   coords=pos[tri]
   if coords[:,0].min()>6.25:old.append(tuple(map(int,tri)))
   else:other.append(coords.tobytes())
 return old,other
class Finish(unittest.TestCase):
 def setUp(self):self.g,self.b=glb(OUT)
 def test_remove_only_intersecting_stock_region(self):
  old,bb=glb(SHELL);stock,remainder=package_sets(old,bb);none,identical=package_sets(self.g,self.b)
  self.assertEqual(len(stock),42*12) # 21 blocks + 21 paper strips, incl. nine original duplicate pairs
  self.assertEqual(none,[]);self.assertEqual(identical,remainder)
 def test_retained_floor_shape_and_encoded_surface(self):
  src,bb=glb(SHELL);g,b=self.g,self.b
  def pr(doc):
   return next(p for m in doc['meshes'] if m['name']=='press_hall' for p in m['primitives'] if doc['materials'][p['material']]['name']=='tile')
  p0=pr(src);p1=pr(g);self.assertEqual(p0,p1)
  self.assertTrue(np.array_equal(data(src,bb,p0['attributes']['POSITION']),data(g,b,p1['attributes']['POSITION'])))
  mat=g['materials'][p1['material']];pbr=mat['pbrMetallicRoughness']
  def image(ref):
   im=g['images'][g['textures'][ref['index']]['source']];v=g['bufferViews'][im['bufferView']]
   o=v['byteOffset'];return np.array(Image.open(BytesIO(b[o:o+v['byteLength']])).convert('RGB')).astype('f')
  al=image(pbr['baseColorTexture']);nm=image(mat['normalTexture']);rm=image(pbr['metallicRoughnessTexture']);self.assertEqual(al.shape,(768,768,3))
  self.assertTrue(3<np.std(al[:,:,0])<25);self.assertGreater(np.std(nm[:,:,0]),3);self.assertGreater(nm[:,:,2].mean(),245)
  self.assertGreater(np.std(rm[:,:,1]),4);self.assertLess(rm[:,:,2].mean(),3)
 def test_new_stock_stays_inside_physical_racks(self):
  g,b=self.g,self.b;m=next(m for m in g['meshes'] if m['name']==PREFIX+'shelf_stock')
  pos=np.vstack([data(g,b,p['attributes']['POSITION']) for p in m['primitives']]);self.assertGreater(len(pos),10000)
  # No inventory in the aisle or an actor's space. Foremost screws are 9mm
  # past the 335mm-deep shelf lip; all volumetric stock is over its support.
  self.assertGreaterEqual(pos[:,0].min(),6.515);self.assertLessEqual(pos[:,0].max(),7.21)
  near=np.min(np.abs((-pos[:,2,None])-np.array([[-4.30,-.65,3.94]])),axis=1);self.assertLess(near.max(),.85)
  self.assertGreater(pos[:,1].min(),.10);self.assertLess(pos[:,1].max(),2.17)
  names={g['materials'][p['material']]['name'].removeprefix(PREFIX+'stock_') for p in m['primitives']};self.assertTrue({'paper','boardedge','dark','metal','kraft','label'}.issubset(names))
if __name__=='__main__':unittest.main()
