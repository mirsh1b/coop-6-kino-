"""Final deformed webbing really touches the spare rubber. Check both versions
of the platform and both observing grants, using shipped indexed GLB data."""
import json,struct,unittest
from pathlib import Path
import numpy as np
from e06_sling_rest import MODELS,TRACKS
ROOT=Path(__file__).resolve().parents[2];V=ROOT/'assets/visual'
def model(n):
 b=(V/(n+'.glb')).read_bytes();off=struct.unpack_from('<I',b,12)[0];g=json.loads(b[20:20+off])
 def points(ix):
  a=g['accessors'][ix];bv=g['bufferViews'][a['bufferView']];return np.frombuffer(b,dtype='<f4',count=a['count']*3,offset=28+off+bv.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,3)
 return g,points
class CanvasSupport(unittest.TestCase):
 def test_all_physical_mounts(self):
  for name in MODELS:
   with self.subTest(name=name):
    g,get=model(name);p=next(m for m in g['meshes'] if m['name']=='relief_wet_sling')['primitives'];P=p[0];v=get(P['attributes']['POSITION'])+get(P['targets'][2]['POSITION']);gcart=next(m for m in g['meshes'] if m['name']=='shelter_folded_platform');rubber=next(x for x in gcart['primitives'] if g['materials'][x['material']]['name']=='rubber');q=get(rubber['attributes']['POSITION']);left=q[q[:,0]<0]+[.44,0,-4]
    # Ring crown is really above, not behind or inside the rubber face.
    crown=v[[360,391]];lo,hi=left.min(0),left.max(0);self.assertTrue(np.all(crown[:,0]>=lo[0]) and np.all(crown[:,0]<=hi[0]));self.assertTrue(np.all(crown[:,2]>=lo[2]) and np.all(crown[:,2]<=hi[2]));self.assertTrue(np.all((crown[:,1]-hi[1]>.0001)&(crown[:,1]-hi[1]<.003)));self.assertLess(np.linalg.norm(v[161]-(v[345]+v[376])/2),.0025)
    self.assertTrue(all('NORMAL' in x['attributes'] and all('NORMAL' in t for t in x['targets']) for x in p));self.assertTrue(any(x.get('name')=='e06_original_folded_work_canvas'for x in g['images']))
 def test_release_after_load_transfer(self):
  for name in TRACKS:
   c=json.loads((V/'clips'/(name+'.json')).read_bytes());p=c['props']['relief_wet_sling'];h=c['actors']['anton']['hands']['l']['keys'];t=np.array(h)[:,0];strength=np.array(h)[:,-1];shift=22 if c['duration']==38 else 0
   self.assertGreater(np.interp(9.8+shift,t,strength),.98);self.assertEqual(strength[-1],0);self.assertLess(h[-1][1],.07);self.assertAlmostEqual(p['morph']['settle'][-1][1],1.)
if __name__=='__main__':unittest.main()
