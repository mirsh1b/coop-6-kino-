"""Verify publishing of the ordinary six E10 views only, with distinct paperwork."""
from pathlib import Path
import json
import sys
import unittest
from server.campaign import Campaign
from server.rules import initial_world
from tools.qa.checkpoint_preflight import _prefix
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'story/tests'))
from route_oracle import play
ROUTE=json.loads((ROOT/'story/tests/routes/a.json').read_text())
class ContestArrival(unittest.TestCase):
 def test_ordinary_entry_scene_and_split_permissions(self):
  camp=Campaign.from_disk(ROOT)
  reached=[]
  def view(s,w):
   if s['id']!='E10.S01':return
   reached.append(s['id']);w0=initial_world();w0.update(flags=w.flag.copy(),status=w.status.copy(),actors=w.actor.copy())
   for r,seq in [('denis',[1,3,7]),('vera',[2,4,8])]:
    with self.subTest(role=r):
     packet=camp.project(s['id'],r,w0,{},lambda p:p)
     self.assertEqual([x['id'] for x in packet['shots']],[f'E10.S01.P{i:02}' for i in seq])
     self.assertEqual([x['atMs'] for x in packet['shots']],[0,10000,26000])
     v=[x['visual'] for x in packet['shots']]
     self.assertTrue(all(x['dressing']['modelUrl'].startswith(f'assets/visual/e10_intake_{r[0]}_') for x in v))
     self.assertTrue(all(x['modelUrl']=='assets/visual/e10_competition_hall.glb' for x in v))
     self.assertTrue(all(a['uniformTier']=='elite' for x in v for a in x['cast'] if a['role'] in ('denis','vera')))
     for stage in v:
      roles=[actor['role'] for actor in stage['cast']]
      self.assertEqual(len(roles),len(set(roles)))
      self.assertEqual(roles.count('reserve_lead'),1)
  play(ROUTE,snapshot=view)
  self.assertEqual(reached,['E10.S01'])
 def test_no_reserve_actor_without_verified_original(self):
  camp=Campaign.from_disk(ROOT)
  recipe=json.loads((ROOT/'story/tests/routes/k5b.json').read_text())
  cases=[('empty',initial_world(),{'denis':(1,5,9),'vera':(2,6,10)})]
  for extended in (False,True):
   state,_,_=_prefix(camp,recipe,'E10.S01',extended_cut=extended)
   self.assertIsNot(state['flags'].get('reserve.verified'),True)
   cases.append((f'k5b-extended-{extended}',state,{'denis':(1,5,7),'vera':(2,6,8)}))
  for case,world,plans in cases:
   for role,seq in plans.items():
    with self.subTest(case=case,role=role):
     grants=set()
     def grant(path):
      grants.add(path)
      return path
     shots=camp.project('E10.S01',role,world,{},grant)['shots']
     self.assertEqual([x['id'] for x in shots],[f'E10.S01.P{i:02}' for i in seq])
     self.assertEqual([(x['atMs'],x['durationMs']) for x in shots],[(0,10000),(10000,16000),(26000,12000)])
     clips=set()
     for shot,i in zip(shots,seq):
      stage=shot['visual']
      self.assertEqual(stage['modelUrl'],'assets/visual/e10_competition_hall.glb')
      cast=[actor['role'] for actor in stage['cast']]
      self.assertEqual(len(cast),len(set(cast)))
      self.assertNotIn('reserve_lead',cast)
      stem='e10_waiting' if i in (5,6,9,10) else 'e10_s01'
      clips.add(f'assets/visual/clips/{stem}_p{i:02}.json')
      self.assertEqual(stage['clipUrl'],f'assets/visual/clips/{stem}_p{i:02}.json')
     self.assertEqual({p for p in grants if p.startswith('assets/visual/clips/')},clips)
if __name__=='__main__':unittest.main()
