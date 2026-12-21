import json,unittest
from pathlib import Path
from server.campaign import Campaign
from server.rules import initial_world
from tests.integration.test_e10_family_witness import advance
ROOT=Path(__file__).resolve().parents[2]
class FirstRooms(unittest.TestCase):
 def test_material_identity_and_strict_family_scope(self):
  c=Campaign.from_disk(ROOT)
  for recipe,kin in [('b','nina'),('c','anton'),('k1b','anton'),('k3b','nina')]:
   w=advance(c,ROOT/f'story/tests/routes/{recipe}.json')
   for off,r in enumerate(('denis','vera'),3):
    p=c.project('E10.S04',r,json.loads(json.dumps(w)),{},lambda p:p)['shots'];v=p[1]['visual'];self.assertEqual((p[1]['id'],p[1]['durationMs']),(f'E10.S04.P{off:02}',18000));self.assertEqual(v['cast'],[]);self.assertEqual(v['modelUrl'],f'assets/visual/e10_family_{kin}.glb');self.assertEqual(v['clipUrl'],f'assets/visual/clips/e10_family_{kin}_{off:02}.json');self.assertTrue((ROOT/v['modelUrl']).is_file());self.assertNotIn('portraits',v)
    stale=json.loads(json.dumps(w));stale['flags']['family']='anton' if kin=='nina'else'nina';self.assertNotIn('visual',c.project('E10.S04',r,stale,{},lambda p:p)['shots'][1]);self.assertNotIn('home_bridge',str(v))
 def test_real_both_decline_sees_only_own_family(self):
  c=Campaign.from_disk(ROOT);w=initial_world();w['visited']=['E10.S03','E10.S04'];w['flags'].update({'E10.C03.denis':'D3','E10.C03.vera':'V4','family':'home','caller':'staff'})
  for r in ('denis','vera'):
   v=c.project('E10.S04',r,w,{},lambda p:p)['shots'][1]['visual'];self.assertEqual(v['modelUrl'],'assets/visual/e10_family_home.glb');self.assertEqual(v['cast'],[]);self.assertNotIn('e10_home_bridge',str(v))
if __name__=='__main__':unittest.main()
