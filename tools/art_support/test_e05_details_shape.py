"""Both effects are material and shape changes on real, single objects in the exported High asset."""
import json,struct,math,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class ExportedShape(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.b=(ROOT/'assets/visual/e05_reading.glb').read_bytes();n=struct.unpack_from('<I',cls.b,12)[0];cls.d=json.loads(cls.b[20:20+n]);cls.base=28+n
 def vec(self,i):
  a=self.d['accessors'][i];v=self.d['bufferViews'][a['bufferView']];o=self.base+v.get('byteOffset',0)+a.get('byteOffset',0);self.assertEqual(a['componentType'],5126)
  return [struct.unpack_from('<3f',self.b,o+j*v.get('byteStride',12)) for j in range(a['count'])]
 def mesh(self,name):
  i=[n['mesh'] for n in self.d['nodes'] if n['name']==name];self.assertEqual(len(i),1);return self.d['meshes'][i[0]]
 def test_millimetre_dent_on_one_and_the_same_copper_object(self):
  p=self.mesh('thimble')['primitives'][0];v=self.vec(p['attributes']['POSITION']);point=lambda th:min(v,key=lambda q: abs(q[1]-.0122)*1000+abs(math.atan2(math.sin(math.atan2(-q[2],q[0])-th),math.cos(math.atan2(-q[2],q[0])-th)))*1.6)
  # Compare two opposite walls at precisely the same band, rather than a naturally tapered top.
  front=point(-.63);back=point(math.pi-.63);self.assertLess(abs(front[1]-back[1]),.0006)
  self.assertGreater(math.hypot(back[0],back[2])-math.hypot(front[0],front[2]),.0015)
 def test_open_collar_hem_and_two_sleeves_continuously_unfold(self):
  m=self.mesh('wool_coat');self.assertEqual(m['extras']['targetNames'],['worn']);self.assertEqual(m['weights'],[0]);self.assertEqual(len(m['primitives']),2)
  pts=[]
  for p in m['primitives']:
   base=self.vec(p['attributes']['POSITION']);delta=self.vec(p['targets'][0]['POSITION']);self.assertEqual(len(base),len(delta));self.assertIn('NORMAL',p['targets'][0])
   pts.extend((v,[x+y for x,y in zip(v,d)]) for v,d in zip(base,delta))
  self.assertGreater(len(pts),3000);self.assertGreater(sum(math.dist(u,v)>.09 for u,v in pts),500)
  self.assertLess(min(v[1] for u,v in pts),-.63);self.assertGreater(max(v[1] for u,v in pts),.07)
  for s in (-1,1):self.assertTrue(any(v[0]*s>.245 and v[1]<-.34 and v[2]>.065 for u,v in pts))
