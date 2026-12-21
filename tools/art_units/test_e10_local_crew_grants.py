"""Local-only production projections survive JSON save/load and omit unavailable leads."""
import json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from server.campaign import Campaign
from server.rules import initial_world
class LocalCrew(unittest.TestCase):
 def test_two_seats_and_existing_saves(self):
  c=Campaign.from_disk(ROOT)
  for local,reserve in [(True,False),(False,False),(False,True)]:
   for archive in ('cell','lens','correction'):
    for unavailable,state in [('denis','wounded'),('vera','dead'),('denis','healthy')]:
     for seat in ('denis','vera'):
      w=initial_world();w['status'][unavailable]=state;w['flags'].update({'zolo.clip':archive,'final.local':local,'reserve.verified':reserve,'final.reinforced':reserve});before=json.dumps(w,sort_keys=True)
      def grant(l):return l
      def shot(w):return next(q for q in c.project('E10.S02',seat,w,{},grant)['shots'] if q['atMs']==0)
      a=shot(w);self.assertEqual(a,shot(json.loads(before)));self.assertEqual(json.dumps(w,sort_keys=True),before)
      visual=a.get('visual',{});self.assertEqual(visual.get('clipUrl','').endswith('crew_'+seat[0]+'.json'),local)
      if local:
       self.assertEqual(a['durationMs'],14000);roles=[p['role'] for p in visual['cast']];self.assertIn('marina',roles);self.assertIn('gleb',roles);self.assertNotIn('reserve_lead',roles)
       if state!='healthy':self.assertNotIn(unavailable,roles)
if __name__=='__main__':unittest.main()
