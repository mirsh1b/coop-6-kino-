"""Structural tests, not frame-rate acceptance."""
import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from test_meshes import unpack,ROOT
def triangles(j):return sum(j['accessors'][p['indices']]['count']//3 for m in j['meshes'] for p in m['primitives'])
class LOD(unittest.TestCase):
 def test_actor_facial_bindings_and_retained_ranges(self):
  for key in (f'actor{i:02}' for i in range(1,14)):
   hi,lo=(unpack(d/(key+'.glb')) for d in (ROOT,ROOT/'lod'))
   self.assertLess(triangles(lo),.79*triangles(hi));self.assertEqual(len(lo['skins'][0]['joints']),len(hi['skins'][0]['joints']))
   self.assertEqual(len(lo['images']),len(hi['images']));body=next(m for m in lo['meshes'] if 'jawOpen' in m.get('extras',{}).get('targetNames',[]));self.assertEqual(len(body['extras']['targetNames']),8 if key in ('actor01','actor02') else 5)
   for nm in ('_face','_hair','_eyes','_eyebrows'):
    def ni(j):
     n=next(n for n in j['nodes'] if n['name'].endswith(nm));return sum(j['accessors'][p['indices']]['count'] for p in j['meshes'][n['mesh']]['primitives'])
    self.assertEqual(ni(hi),ni(lo))
   for p in body['primitives']:
    q=lo['accessors'][p['attributes']['POSITION']]['count'];self.assertGreater(q,300)
    self.assertTrue(all(lo['accessors'][t['POSITION']]['count']==q for t in p['targets']))
 def test_locations_keep_pivots_and_bake_only_static(self):
  for key,names in [('set01',{'sheet','door'}),('set02',{'pool_cover','rail','bluecopy','reel','reelhandle','reelfill'}),('set03',{'pool_cover','rail','brace','coupler','wedge','rag','phone','cart','cartwheel_0','replacement'}),('set04',{'leftdoor','rightdoor','flask','foilcloth','logbook'}),('set05',{'prize','pair','chair','flask','board','gate','delivery'}),('set06',{'leftentry','rightentry','chair','trolley','truck','ticket','fallen','intercom_screen','receipt_bag','ribbon'})]:
   hi,lo=(unpack(d/(key+'.glb')) for d in (ROOT,ROOT/'lod'));low={n['name']:n for n in lo['nodes']};high={n['name']:n for n in hi['nodes']}
   if key=='set04':self.assertIn('mesh',low['set_clear_glass'])
   self.assertIn('mesh',low['location_surface']);self.assertTrue(all('mesh'in low[t] and low[t].get('translation')==high[t].get('translation') for t in names))
   self.assertLess(sum(len(m['primitives']) for m in lo['meshes']),sum(len(m['primitives']) for m in hi['meshes']))
if __name__=='__main__':unittest.main()
