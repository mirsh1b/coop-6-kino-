"""Check previously deposited media really reach both authorized retail projections."""
from pathlib import Path
import unittest,sys
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from server.campaign import Campaign
from server.rules import initial_world
class Recovered(unittest.TestCase):
 def test_both_perspectives_of_each_existing_entrance(self):
  c=Campaign.from_disk(ROOT)
  for who,indices,tag in [('denis',(1,2),'r1'),('asya',(3,4),'r2')]:
   w=initial_world();w['flags']['elder.with']=who
   for seat,idx in zip(('denis','vera'),indices):
    p=c.project('E04.S04',seat,w,{},lambda x:x);sh=next(q for q in p['shots'] if q['atMs']==0);self.assertEqual(sh['id'],f'E04.S04.P{idx:02}');self.assertEqual(sh['durationMs'],19000)
    clip=sh['visual']['clipUrl'];self.assertIn(f'p{idx:02}_{tag}',clip);self.assertTrue((ROOT/clip.lstrip('/')).is_file())
 def test_cabin_if_issued(self):
  c=Campaign.from_disk(ROOT);world=initial_world()
  if 'E04.S04.P07' not in c.visual:return
  for ep,t,n in [('E04.S04',37000,7),('E04.S05',0,1)]:
   for sat,inc in [('denis',0),('vera',1)]:
    p=c.project(ep,sat,world,{},lambda x:x);q=next(q for q in p['shots'] if q['atMs']==t);clip=q['visual']['clipUrl'];self.assertIn(f'p{n+inc:02}.json',clip);self.assertTrue((ROOT/clip.lstrip('/')).is_file())
