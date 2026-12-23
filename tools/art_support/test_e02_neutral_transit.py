"""The third scene independently receives no digit geometry. Compare real bytes."""
from pathlib import Path
import hashlib,json,sys,unittest,struct
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT),str(ROOT/'tools/art_support')]
from e02_street_surround import unpack
from server.campaign import Campaign
from tools.qa.checkpoint_preflight import _prefix
from tools.release.candidate import published_visual_media
N='assets/visual/e02_s03_neutral_yard.glb';O='assets/visual/set06.glb'
def payload(d,b,i):
 a=d['bufferViews'][i];o=a['byteOffset'];return b[o:o+a['byteLength']]
def geom(d,b,p):
 out={}
 for k,i in [('indices',p['indices']),*list(p['attributes'].items())]:
  a=d['accessors'][i];out[k]=({k:q for k,q in a.items() if k!='bufferView'},hashlib.sha256(payload(d,b,a['bufferView'])).digest())
 return out
class NeutralTransit(unittest.TestCase):
 def test_no_hidden_digit_vertices_or_leftover_binary_and_rest_is_identical(self):
  old,ob=unpack(ROOT/O);new,nb=unpack(ROOT/N);self.assertEqual(new['nodes'],old['nodes']);self.assertEqual(old['materials'],new['materials']);self.assertEqual(len(old['accessors'])-len(new['accessors']),11);self.assertEqual(len(old['bufferViews'])-len(new['bufferViews']),11)
  for a,b in zip(old['images'],new['images'],strict=True):self.assertEqual(payload(old,ob,a['bufferView']),payload(new,nb,b['bufferView']))
  t=next(n for n in old['nodes'] if n['name']=='truck')['mesh'];stripped=0
  for i,(l,r) in enumerate(zip(old['meshes'],new['meshes'],strict=True)):
   keep=[]
   for p in l['primitives']:
    if i==t and old['materials'][p['material']]['name'] in ('mint','amber','screen'):
     a=old['accessors'][p['attributes']['POSITION']];self.assertNotIn(payload(old,ob,a['bufferView']),nb);stripped+=a['count'];continue
    if i==t and old['materials'][p['material']]['name']=='darkmetal':
     # Only the existing chassis may remain in this material. Its 108 triangles,
     # normals and mapping are the unmodified leading disconnected component.
     z=next(q for q in r['primitives'] if q['material']==p['material']);oldgeom=geom(old,ob,p);newgeom=geom(new,nb,z)
     for key,aidx in [('indices',p['indices']),*list(p['attributes'].items())]:
      a=old['accessors'][aidx];src=payload(old,ob,a['bufferView']);q=z[key] if key=='indices' else z['attributes'][key];b=new['accessors'][q];dst=payload(new,nb,b['bufferView']);self.assertEqual(len(dst)*3,len(src));self.assertEqual(dst,src[:len(dst)])
      if key=='POSITION':self.assertNotIn(src[len(dst):],nb);self.assertTrue(all(.455<x[1]<.675 for x in struct.iter_unpack('<3f',dst)));stripped+=432
     keep.append((p['material'],newgeom));continue
    keep.append((p['material'],geom(old,ob,p)))
   self.assertEqual(keep,[(p['material'],geom(new,nb,p)) for p in r['primitives']])
  self.assertEqual(stripped,1020)
 def test_both_seats_even_on_all_routes_receive_only_transit_yard(self):
  c=Campaign.from_disk(ROOT);expected={f'E02.S0{s}.P0{k}' for s in (1,2,3,4) for k in range(1,7)}|{f'E02.S04{v}.P0{k}' for v in ('K','R') for k in (1,2)}|{f'E02.S05.P0{k}' for k in (1,2,3,4)}
  self.assertEqual({k for k,v in c.visual.items() if v.get('model')==N},expected);self.assertFalse(any(c.visual[k].get('model')==O or c.visual[k].get('lite') for k in expected))
  for recipe in ('a','b','c','d'):
   world,*_=_prefix(c,json.loads((ROOT/f'story/tests/routes/{recipe}.json').read_bytes()),'E02.S03',extended_cut=False)
   for seat,ids in [('denis',(1,3,5)),('vera',(2,4,6))]:
    seen=[]
    def grant(p):seen.append(p);return p
    shots=c.project('E02.S03',seat,world,{},grant)['shots'];self.assertEqual([s['id'] for s in shots],[f'E02.S03.P0{k}' for k in ids]);self.assertEqual([s['visual']['modelUrl'] for s in shots],[N]*3);self.assertNotIn(O,seen)
  eps=[json.loads(p.read_bytes()) for p in (ROOT/'story/episodes').glob('E*.json')];self.assertIn(N,published_visual_media({'shots':c.visual},eps)[0])
if __name__=='__main__':unittest.main()
