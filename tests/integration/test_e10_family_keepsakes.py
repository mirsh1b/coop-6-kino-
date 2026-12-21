import unittest,json
from pathlib import Path
from server.campaign import Campaign
from server.rules import initial_world
from tests.integration.test_e10_family_witness import advance
ROOT=Path(__file__).resolve().parents[2]
class Keepsakes(unittest.TestCase):
 def test_no_sibling_or_foreign_home(self):
  c=Campaign.from_disk(ROOT);recipes=[('d','vera'),('h1','denis'),('h2','denis'),('h3','denis'),('k4b','timur'),(None,'asya')]
  for name,k in recipes:
   if name:w=advance(c,ROOT/f'story/tests/routes/{name}.json')
   else:
    w=initial_world();w['visited']=['E10.S03','E10.S04'];w['status']['asya']='dead';w['flags'].update({'E10.C03.denis':'D1','E10.C03.vera':'V3','family':'asya','caller':'denis'})
   for off,r in enumerate(('denis','vera'),3):
    p=c.project('E10.S04',r,json.loads(json.dumps(w)),{},lambda p:p)['shots'];v=p[1]['visual'];self.assertEqual((p[1]['id'],p[1]['durationMs']),(f'E10.S04.P{off:02}',18000));self.assertEqual(v['cast'],[]);self.assertEqual(v['modelUrl'],f'assets/visual/e10_family_{k}.glb');self.assertEqual(v['clipUrl'],f'assets/visual/clips/e10_family_{k}_{off:02}.json');self.assertTrue((ROOT/v['modelUrl']).is_file());self.assertNotIn('portraits',v)
    stale=json.loads(json.dumps(w));stale['flags']['family']='unknown';self.assertNotIn('visual',c.project('E10.S04',r,stale,{},lambda p:p)['shots'][1]);self.assertNotIn('home_bridge',str(v))
if __name__=='__main__':unittest.main()
