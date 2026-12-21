"""Earn legal E08 states through the authored route; no private data on the other seat."""
import json,sys,unittest
from pathlib import Path
from server.campaign import Campaign
from server.rules import initial_world
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'story/tests'))
from route_oracle import play
def route_at(campaign,recipe,c01,c02):
 r=json.loads((ROOT/f'story/tests/routes/{recipe}.json').read_text())
 r['E08.C01']=dict(zip(('denis','vera'),c01));r['E08.C02']=dict(zip(('denis','vera'),c02))
 class Reached(Exception):pass
 out={}
 def snapshot(s,w):
  if s['id']!='E08.S03':return
  state=initial_world();state.update(flags=w.flag.copy(),status=w.status.copy(),actors=w.actor.copy())
  for role in ('denis','vera'):
   grants=[]
   def grant(p):grants.append(p);return p
   d=campaign.project(s['id'],role,state,{},grant);cut=next(x for x in d['shots'] if x['id'].startswith('E08.T01.'))
   out[role]=(cut,[p for p in grants if '/clips/' in p])
  raise Reached()
 try:play(r,snapshot=snapshot)
 except Reached:pass
 assert len(out)==2;return out
class MiddleWound(unittest.TestCase):
 def test_each_of_four_role_pairs_owns_only_the_reached_shot(self):
  c=Campaign.from_disk(ROOT)
  for dn,dk in [('D1','m'),('D2','k')]:
   for vn,vk in [('V1','r'),('V2','v')]:
    with self.subTest(dn=dn,vn=vn):
     states=route_at(c,'k3b',(dn,vn),('D3','V1'))
     for role,k in zip(('denis','vera'),(dk,vk)):
      cut,grants=states[role];path='assets/visual/clips/e08_t01_'+k+'_2w.json'
      self.assertEqual((cut['id'],cut['variant'],cut['durationMs']),('E08.T01.'+k.upper(),'Nwound_Tpre',45000))
      self.assertEqual(grants,[path]);self.assertEqual(cut['visual']['clipUrl'],path)
      self.assertTrue((ROOT/path).is_file())

class MiddleLoss(unittest.TestCase):
 def test_different_reached_state_each_lens_allows_only_its_take_window(self):
  c=Campaign.from_disk(ROOT)
  for dn,dk in [('D1','m'),('D2','k')]:
   for vn,vk in [('V1','r'),('V2','v')]:
    with self.subTest(dn=dn,vn=vn):
     states=route_at(c,'k3b',(dn,vn),('D3','V2'))
     for role,k in zip(('denis','vera'),(dk,vk)):
      cut,grants=states[role];path='assets/visual/clips/e08_t01_'+k+'_2l.json'
      self.assertEqual((cut['id'],cut['variant'],cut['durationMs']),('E08.T01.'+k.upper(),'Nloss_Tpre',45000))
      self.assertEqual(grants,[path]);clip=json.loads((ROOT/path).read_bytes())
      self.assertIn('take_graphite',clip['props']);self.assertEqual((clip['camera'][0][0],clip['camera'][-1][0]),(45,90))
      self.assertIn('freezeAt',clip['actors']['nina']);self.assertNotIn('freezeAt',clip['actors']['timur'])

if __name__=='__main__':unittest.main()
