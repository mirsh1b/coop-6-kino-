import sys,pathlib,unittest,math,json
P=pathlib.Path(__file__).resolve().parents[2];sys.path[:0]=[str(P/'tools/art_units'),str(P/'tools/qa')]
from e04_reels import produce,at
from e04_third import indoors,plate
from stage_contract import graph,gltf,physical
class Hinge(unittest.TestCase):
 def test_handle_precedes_safe_entrance_and_latch(self):
  a,p=indoors();door=p['e04_pharmacy_door']['transform']
  self.assertEqual(at(door,31.2)[5],0);self.assertEqual(at(door,32.8)[5],74);self.assertEqual(at(door,35.8)[5],74);self.assertEqual(at(door,37.2)[5],0)
  for t in (31.2,31.6,32.12,32.8,35.8,36.32,36.77,37.05):
   rad=math.radians(at(door,t)[5]);ideal=(-4.64+.87*math.cos(rad)+.06*math.sin(rad),3.54+.87*math.sin(rad)-.06*math.cos(rad),1)
   self.assertLess(math.dist(ideal,at(a['denis']['hands']['r']['keys'],t)[:3]),.005)
  for r in a.values():self.assertGreater(at(r['root'],35.8)[1],3.54)
 def test_umbrella_and_living_owner(self):
  a,p=indoors();self.assertEqual(at(p['e04_umbrella']['morph']['fold'],29)[0],0);self.assertEqual(at(p['e04_umbrella']['morph']['fold'],34.7)[0],1)
  self.assertEqual(at(p['e04_empty_chair']['transform'],52)[:6],[0]*6)
  self.assertEqual(at(p['e04_indoor_chair']['transform'],40.98)[5],6)
  self.assertEqual(p['e04_pencil']['held']['actor'],'older')
 def test_actual_set_and_minimal_grants(self):
  chapter,reels=produce(P)
  for fp,c in reels.items():
   if 's03' not in fp:continue
   if 'p03.' in fp or 'p05.' in fp:self.assertNotIn('e04_vest_radio',c['props']);self.assertNotIn('vera',c['actors'])
   if not (P/'assets/visual/e04_road.glb').is_file():continue
   for rel in ['assets/visual/e04_road.glb','assets/visual/lod/e04_road.glb']:
    has,_=graph(gltf(P/rel))
    for prop,row in c['props'].items():
     n,m=has(prop);self.assertEqual(n,1,(fp,rel,prop));self.assertTrue(set(row.get('morph',{}))<=m,(rel,prop,m))
