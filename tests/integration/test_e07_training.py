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
     files=[f for f in accessed if 'e07_archive_a_' in f]
     self.assertEqual(files,[f'assets/visual/portraits/e07_archive_a_{role[0]}.webp']*2 if variant=='A' else [])
     if variant=='A':
      self.assertEqual(p['E07.S01.P30']['visual']['portraits'][0]['node'],'lesson_screen')
     else:self.assertNotIn('visual',q[2])
if __name__=='__main__':unittest.main()
