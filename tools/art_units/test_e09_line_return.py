"""One real normal story and four genuine loss recipes: do not grant dead actors or recordings."""
from pathlib import Path
import json,unittest
from server.campaign import Campaign
from server.rules import initial_world,value_at
ROOT=Path(__file__).resolve().parents[2]
class ReturnLine(unittest.TestCase):
 def setUp(self):self.c=Campaign.from_disk(ROOT)
 def run_to_line(self,recipe):
  c=self.c;w=initial_world();route=json.loads((ROOT/'story/tests/routes'/(recipe+'.json')).read_bytes());sid=c.start;seen=set();clock=0
  while sid and sid!='E09.S06':
   self.assertNotIn(sid,seen);seen.add(sid);w['visited'].append(sid);s=c.scenes[sid];decision=s.get('decision');old=dict(w['actors']);pair=route[decision['key']] if decision else {};clock+=s['durationMs'];target=c.transition(sid,w,pair)
   if decision:w['history'][decision['key']]={'scene':sid,'answers':dict(pair),'actors':old,'next':target,'atMs':clock}
   sid=target
  self.assertEqual(sid,'E09.S06');return w
 def test_normal(self):
  w=self.run_to_line('a')
  for role,nums in [('denis',[1,19]),('vera',[2,20])]:
   x=self.c.project('E09.S06',role,w,{},lambda p:p);self.assertEqual(sum(q['durationMs'] for q in x['shots']),32000);self.assertEqual([q['visual']['clipUrl'] for q in x['shots']],[f'assets/visual/clips/ce09s06p{n:02}.json' for n in nums]);self.assertEqual([z['node'] for q in x['shots'] for z in q['visual'].get('portraits',[])],['last_post_image'] if role=='vera' else []);self.assertEqual([q['speaker'] for q in x['cues']],['asya','older','g02'])
 def test_loss_routes(self):
  for recipe in ['d','h1','h2','h3']:
   w=self.run_to_line(recipe)
   dead={r for r,status in w['status'].items() if status=='dead'};self.assertTrue(dead)
   for role in ['denis','vera']:
    x=self.c.project('E09.S06',role,w,{},lambda p:p);self.assertFalse(any(q.get('speaker') in dead and not q.get('archive') for q in x['cues']));self.assertFalse(any(a['role'] in dead for q in x['shots'] for a in q.get('visual',{}).get('cast',[])))
    if 'denis' in dead or 'vera' in dead:self.assertFalse(any(q.get('visual',{}).get('portraits',[]) for q in x['shots']))
    if recipe=='h2':
     self.assertIn('denis',dead);self.assertNotEqual(w['actors']['denis'],'denis');self.assertIn(x['shots'][0].get('visual',{}).get('clipUrl'),['assets/visual/clips/ce09s06p01.json','assets/visual/clips/ce09s06p02.json'])
if __name__=='__main__':unittest.main()
