"""Verifies the projection capabilities; no other role or previous route's frame is granted."""
import unittest
from pathlib import Path
from server.campaign import Campaign
from server.rules import initial_world
ROOT=Path(__file__).resolve().parents[2]
class E07Training(unittest.TestCase):
 def test_authored_archive_never_uses_another_route_or_role(self):
  c=Campaign.from_disk(ROOT)
  for variant in "ABCD":
   w=initial_world()
   w['visited']=['E01.S01',f'E01.S02{variant}','E07.S01']
   w['flags']['opening.publicClip']=variant
   for role,ref in (('denis','E01.S01.P06'),('vera','E01.S01.P07')):
    with self.subTest(role=role,variant=variant):
     room='E07.S01.P15' if role=='denis' else 'E07.S01.P16'
     accessed=[]
     def grant(p):accessed.append(p);return '/media/'+str(len(accessed))
     q=c.project('E07.S01',role,w,{},grant)['shots']
     e=c.project(f'E01.S02{variant}',role,w,{},lambda p:'/media/'+p.replace('/','_'))['shots']
     self.assertEqual([x['id'] for x in q[:2]],['E01.S01.P05',ref])
     self.assertEqual([x['id'] for x in q[:2]],[x['id'] for x in e])
     self.assertEqual([x['variant'] for x in q[:3]],[variant]*3)
     self.assertEqual([x['atMs'] for x in q[:3]],[0,10600,13600])
     p={x['id']:x for x in q}
     self.assertIn(room,p)
     self.assertIn('visual',p[room])
     files=[f for f in accessed if 'e07_archive_' in f]
     self.assertEqual(files,[f'assets/visual/portraits/e07_archive_{variant.lower()}_{role[0]}.webp']*2)
     plate=q[2]['visual']; self.assertEqual(plate['portraits'][0]['node'],'lesson_screen')
     self.assertEqual(q[2]['id'],f"E07.S01.P{30+'ABCD'.index(variant)}")
     self.assertNotEqual(q[1]['visual']['cast'][0]['uniformTier'],plate['cast'][0]['uniformTier'])
     self.assertEqual(plate['cast'][0]['uniformTier'],p[room]['visual']['cast'][0]['uniformTier'])
 def test_unvisited_wrong_or_future_story_never_grants_plate(self):
  c=Campaign.from_disk(ROOT)
  for variant in 'ABCD':
   for past in ([],['E01.S02'+('B' if variant=='A' else 'A')], ['E07.S01','E01.S02'+variant]):
    for seat in ('denis','vera'):
     world=initial_world();world['flags']['opening.publicClip']=variant;world['visited']=past
     closure=[]
     c.project('E07.S01',seat,world,{},lambda p:closure.append(p) or '/ticket')
     self.assertFalse(any('e07_archive_' in p for p in closure))
if __name__=='__main__':unittest.main()
