"""Reversed posts: real route, same people, private docket and measured opening."""
import itertools
import json
from math import dist
from pathlib import Path
import sys
import unittest
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path[:0]=[str(HERE),str(ROOT),str(ROOT/'tools/qa')]
from e04_reels import at
from checkpoint_preflight import _prefix
from server.campaign import Campaign

def read(p):return json.loads(p.read_bytes())
def adjacent(a,b):return max(abs(i-j)for i,j in zip(a,b))<1e-5

class ReversedAccounts(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.c=Campaign.from_disk(ROOT);cls.art=read(ROOT/'art/units/E09.json')['shots']
  cls.w,_,_=_prefix(cls.c,read(ROOT/'story/tests/routes/d.json'),'E09.S02V')
 def test_actual_route_public_and_private_shots(self):
  for role,n in [('denis',1),('vera',2)]:
   view=self.c.project('E09.S02V',role,self.w,{},lambda p:p)
   sh=view['shots'][0];v=sh['visual']
   self.assertEqual(sh['id'],f'E09.S02V.P{n:02}')
   self.assertEqual(v['clipUrl'],f'assets/visual/clips/e09_accounts_iv_{n:02}.json')
   self.assertEqual(v['variant'],'IV');self.assertEqual(sh['durationMs'],15000)
   self.assertEqual(len(v.get('portraits',[])),1 if role=='denis' else 0)
   self.assertEqual(len({x['modelUrl'] for x in v['cast'] if x['role'] in ('denis','vera')}),2)
 def test_occupied_old_seat_reaches_own_first_lens_without_a_teleport(self):
  for previous,new in [('E09.S01.P05','E09.S02V.P01'),('E09.S01.P06','E09.S02V.P02')]:
   a=read(ROOT/self.art[previous]['clip']);b=read(ROOT/self.art[new]['clip'])
   self.assertTrue(adjacent(a['camera'][-1][1:],b['camera'][0][1:]))
   for role in ('denis','vera'):
    self.assertTrue(adjacent(a['actors'][role]['root'][-1][1:],b['actors'][role]['root'][0][1:]))
    for side in ('l','r'):
     self.assertTrue(adjacent(a['actors'][role]['feet'][side][-1][1:],b['actors'][role]['feet'][side][0][1:]))
   # End-to-end spacing from the actual authored body roots; not a mesh collision or a viewer sign-off.
   for i in range(451):
    pts={name:at(actor['root'],i/30)[:2]for name,actor in b['actors'].items()}
    for x,y in itertools.combinations(pts,2):
     if x in ('denis','vera') or y in ('denis','vera'):
      self.assertGreater(dist(pts[x],pts[y]),.60,(i,x,y))
 def test_middle_stays_in_its_own_lens_and_keeps_the_station_continuous(self):
  for role,a,b in [('denis',1,3),('vera',2,4)]:
   view=self.c.project('E09.S02V',role,self.w,{},lambda p:p)
   shot=view['shots'][1]
   self.assertEqual((shot['atMs'],shot['durationMs'],shot['visual']['clipUrl']),
                    (15000,17000,f'assets/visual/clips/e09_accounts_iv_{b:02}.json'))
   before,after=(read(ROOT/self.art[f'E09.S02V.P{n:02}']['clip']) for n in (a,b))
   self.assertTrue(adjacent(before['camera'][-1][1:],after['camera'][0][1:]))
   for name,act in before['actors'].items():
    nxt=after['actors'][name]
    self.assertTrue(adjacent(act['root'][-1][1:],nxt['root'][0][1:]))
    for side in ('l','r'):
     self.assertTrue(adjacent(act['feet'][side][-1][1:],nxt['feet'][side][0][1:]))
   for name,prop in before['props'].items():
    if 'transform' in prop:self.assertTrue(adjacent(prop['transform'][-1][1:],after['props'][name]['transform'][0][1:]))
   self.assertEqual(bool(shot['visual'].get('portraits')),role=='denis')
 def test_exit_resolves_both_real_seats_into_the_following_scene(self):
  for role,nums in [('denis',(3,5,3)),('vera',(4,6,4))]:
   mid,exit_,next_=nums
   view=self.c.project('E09.S02V',role,self.w,{},lambda p:p)
   self.assertEqual(sum(sh['durationMs'] for sh in view['shots']),47000)
   self.assertEqual([sh['visual']['clipUrl'] for sh in view['shots']],
                    [f'assets/visual/clips/e09_accounts_iv_{n:02}.json' for n in (mid-2,mid,exit_)])
   shot=view['shots'][-1]
   self.assertEqual((shot['atMs'],shot['durationMs']),(32000,15000))
   self.assertEqual(bool(shot['visual'].get('portraits')),role=='denis')
   files=[read(ROOT/self.art[key]['clip']) for key in
          (f'E09.S02V.P{mid:02}',f'E09.S02V.P{exit_:02}',f'E09.S03.P{next_:02}')]
   for last,first in zip(files,files[1:]):
    self.assertTrue(adjacent(last['camera'][-1][1:],first['camera'][0][1:]))
    for who,a in last['actors'].items():
     b=first['actors'][who]
     self.assertTrue(adjacent(a['root'][-1][1:],b['root'][0][1:]),who)
     for side in ('l','r'):
      self.assertTrue(adjacent(a['feet'][side][-1][1:],b['feet'][side][0][1:]),(who,side))
    for name,p in last['props'].items():
     if 'transform' in p and name in first['props']:
      self.assertTrue(adjacent(p['transform'][-1][1:],first['props'][name]['transform'][0][1:]),name)
 def test_wounded_voice_keeps_seat_without_spawning_body(self):
  import copy
  w=copy.deepcopy(self.w);w['status']['denis']='wounded';w['status']['asya']='dead'
  for role in ('denis','vera'):
   q=self.c.project('E09.S02V',role,w,{},lambda p:p)
   actors={a['role'] for a in q['shots'][0]['visual']['cast']}
   self.assertTrue({'denis','asya'}.isdisjoint(actors))
   self.assertTrue({'vera','archivist'}.issubset(actors))
   self.assertEqual(q['id'],'E09.S02V')
if __name__=='__main__':unittest.main()
