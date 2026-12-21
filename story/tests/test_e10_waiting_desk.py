import json,unittest,sys
from pathlib import Path
from copy import deepcopy
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from server.campaign import Campaign
from server.media import MediaAccess
class Desk(unittest.TestCase):
 def test_both_independent_conditions_and_no_other_ticket(self):
  c=Campaign.from_disk(R)
  from server.rules import initial_world
  w=initial_world(); w['visited'].append('E10.S01')
  for verified in (False,True):
   for released in (False,True):
    v=deepcopy(w);v['flags']['reserve.verified']=verified;v['flags']['pap.release']=released
    for i,role in enumerate(('denis','vera')):
     med=MediaAccess(R/'assets');med.begin(role,('E10.S01',role));p=c.project('E10.S01',role,v,{},lambda x:med.issue(role,x));seq=[x for x in p['shots']if x['kind']=='stage'];self.assertEqual([x['id'] for x in seq],[f'E10.S01.P{k+i:02}'for k in (1,3 if verified else 5,7 if released else 9)])
     for q in seq:
      x=q['visual'];t=x['clipUrl'].split('/')[-1];self.assertTrue(med.resolve(role,t).is_file());self.assertIsNone(med.resolve(('vera','denis')[i],t))
     if not verified:
      self.assertNotIn('reserve_lead',[r['role'] for r in seq[1]['visual']['cast']]);f=seq[1]['visual']['dressing']['modelUrl'].split('/')[-1];self.assertNotIn(b'contest_receipt_d',med.resolve(role,f).read_bytes())
 def test_reachable_prior_decisions(self):
  from server.rules import initial_world
  c=Campaign.from_disk(R);visited=set()
  for f in (R/'story/tests/routes').glob('*.json'):
   recipe=json.loads(f.read_text());w=initial_world();sid=c.start;clock=0
   while sid!='E10.S01':
    w['visited'].append(sid);sc=c.scenes[sid];decision=sc.get('decision');ans={};old=dict(w['actors'])
    if decision:
     ans=recipe[decision['key']];first='vera' if decision.get('order')=='veraFirst' else 'denis'
     for seat in ('denis','vera'):
      pending={first:ans[first]} if decision.get('order','parallel')!='parallel' and seat!=first else {}
      self.assertIn(ans[seat],{o['id'] for o in c.options(sid,seat,w,pending,lambda q:q)['options']})
    clock+=sc['durationMs'];n=c.transition(sid,w,ans)
    if decision:w['history'][decision['key']]={'scene':sid,'answers':ans,'actors':old,'next':n,'atMs':clock}
    sid=n;self.assertTrue(sid)
   for i,seat in enumerate(('denis','vera')):
    p=c.project(sid,seat,w,{},lambda q:q)
    for sh in p['shots']:
     if sh['id'].split('P')[-1] in ('05','06','09','10'):
      self.assertTrue(sh['visual']['clipUrl'].endswith('e10_waiting_p'+sh['id'][-2:]+'.json'));visited.add(sh['id'][-2:])
  self.assertEqual(visited,{'05','06','09','10'})
 def test_table_instead_of_new_fax_and_unchanged_common_pose(self):
  rd=lambda n:json.loads((R/'assets/visual/clips'/n).read_text())
  for i in [0,1]:
   first=rd(f'e10_waiting_p{5+i:02}.json');out=rd(f'e10_waiting_p{9+i:02}.json');orig=rd(f'e10_s01_p{7+i:02}.json')
   self.assertEqual(first['camera'][-1],out['camera'][0]);self.assertEqual(out['camera'][-1],orig['camera'][-1])
   for r in first['actors']:
    self.assertEqual(first['actors'][r]['root'][-1],out['actors'][r]['root'][0]);self.assertEqual(out['actors'][r]['root'][-1],orig['actors'][r]['root'][-1])
   leaf=out['props']['contest_public_leaf']['transform'];self.assertTrue(all(.902<z[3]<=.965 for z in leaf));self.assertEqual(leaf[-1],orig['props']['contest_public_leaf']['transform'][-1]);self.assertNotEqual(leaf[0],orig['props']['contest_public_leaf']['transform'][0])
if __name__=='__main__':unittest.main()
