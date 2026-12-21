"""Verify publishing of the ordinary six E10 views only, with distinct paperwork."""
from pathlib import Path
import json
import sys
import unittest
from server.campaign import Campaign
from server.rules import initial_world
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
     self.assertTrue(all(any(a['role']=='reserve_lead' for a in x['cast']) for x in v))
  play(ROUTE,snapshot=view)
  self.assertEqual(reached,['E10.S01'])
 def test_no_reserve_actor_without_verified_original(self):
  camp=Campaign.from_disk(ROOT);w=initial_world()
  for role in ('denis','vera'):
   packet=camp.project('E10.S01',role,w,{},lambda p:p)
   mounted=[x['visual'] for x in packet['shots'] if x.get('visual')]
   self.assertEqual(len(mounted),1)
   self.assertFalse(any(a['role']=='reserve_lead' for a in mounted[0]['cast']))
if __name__=='__main__':unittest.main()
