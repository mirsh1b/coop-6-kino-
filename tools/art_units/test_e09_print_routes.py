"""Actual authorization/rank checks for E09.S01 ordinary and skipped live cuts."""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from server.campaign import Campaign
from server.rules import initial_world
from unittest import TestCase,main
class PrintRoutes(TestCase):
 def test_both_ranks_and_no_live_voice_after_confirmed_death(self):
  a=Campaign.from_disk(ROOT)
  for health in ('healthy','wounded','dead'):
   for seat in ('denis','vera'):
    with self.subTest(health=health,seat=seat):
     w=initial_world();w['status']['timur']=health;w['visited']=['E08.T01'];w['flags'].update({'take.denis':'denis','take.vera':'vera','pap.release':True,'pap.defender':'vera'})
     p=a.project('E09.S01',seat,w,{},lambda x:x);own='denis' if seat=='denis' else 'vera';ids=[s['id'] for s in p['shots'] if s.get('visual',{}).get('role')==own]
     self.assertEqual('E09.S01.P07' in ids if seat=='denis' else 'E09.S01.P08' in ids,health!='dead')
     self.assertEqual(any(c.get('lineId')=='E09.L157' and not c.get('archive') for c in p['cues']),health!='dead')
     self.assertEqual(any(c.get('lineId')=='E09.L003' for c in p['cues']),seat=='vera')
     ds=[s['visual'] for s in p['shots'] if 'e09_follow_' in s.get('visual',{}).get('dressing',{}).get('modelUrl','')]
     self.assertEqual(len(ds),3)
     z='E09.S01.P09' if seat=='denis' else 'E09.S01.P10'
     self.assertEqual(z in ids,health=='dead')
     if health=='dead':
      returning=next(sh for sh in p['shots'] if sh['id']==z)
      self.assertEqual((returning['atMs'],returning['durationMs']), (15000,5000))
      self.assertEqual(returning['visual']['clipUrl'],f'assets/visual/clips/e09_after_record_{seat}.json')
      self.assertNotIn('timur',{actor['role'] for actor in returning['visual']['cast']})
     for v in ds:
      self.assertEqual(v['dressing']['modelUrl'],f'assets/visual/e09_follow_{seat}.glb')
      cast={x['role']:x['uniformTier'] for x in v['cast'] if x['role'] in ('denis','vera')}
      self.assertEqual(cast,{'denis':'elite','vera':'elite'})
if __name__=='__main__':main()
