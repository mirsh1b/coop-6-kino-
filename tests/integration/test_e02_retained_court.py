"""A public background never replaces/aliases either private foreground."""
import json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from server.campaign import Campaign
from server.court_surround import CITY,city_for
from tools.qa.checkpoint_preflight import _prefix
from tools.release.candidate import published_visual_media,include

class RetainedCourt(unittest.TestCase):
 def test_both_seats_keep_original_private_dressing_and_only_share_the_public_town(self):
  c=Campaign.from_disk(ROOT)
  for recipe in ('a','d'):
   for extended in (False,True):
    w,*_=_prefix(c,json.loads((ROOT/f'story/tests/routes/{recipe}.json').read_bytes()),'E02.S02',extended_cut=extended)
    for role,seat,ids in [('denis','d',[1,3,5]),('vera','v',[2,4,6])]:
     shots=c.project('E02.S02',role,w,{},lambda p:p)['shots']
     self.assertEqual([s['id'] for s in shots],[f'E02.S02.P0{i}' for i in ids])
     reference=shots[0]['visual']['dressing']['modelUrl'];self.assertEqual(reference,CITY)
     self.assertNotIn('surround',shots[0]['visual'])
     for x in shots[1:]:
      v=x['visual'];self.assertEqual(v['surround']['modelUrl'],reference)
      self.assertEqual(v['dressing']['modelUrl'],f'assets/visual/e02_street_{seat}.glb')
      self.assertEqual(v['clipUrl'],c.visual[x['id']]['clip'])
  eps=[json.loads(p.read_bytes()) for p in (ROOT/'story/episodes').glob('E*.json')]
  self.assertIn(CITY,published_visual_media({'shots':c.visual},eps)[0]);self.assertTrue(include('server/court_surround.py'))
 def test_unrelated_or_crossed_dressings_do_not_trigger_city(self):
  for shot,model in [('E02.S02.P03','v'),('E02.S02.P04','d'),('E02.S03.P03','d')]:
   self.assertIsNone(city_for(shot,{'model':'assets/visual/set06.glb','dressing':{'model':f'assets/visual/e02_street_{model}.glb'}}))
if __name__=='__main__':unittest.main()
