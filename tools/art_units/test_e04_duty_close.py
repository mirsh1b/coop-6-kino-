import json,unittest
from pathlib import Path
from server.campaign import Campaign
from server.rules import initial_world
ROOT=Path(__file__).resolve().parents[2]
class DutyClose(unittest.TestCase):
 def setUp(self):self.c=Campaign.from_disk(ROOT)
 def run_to_scene(self,recipe):
  c=self.c;w=initial_world();route=json.loads((ROOT/'story/tests/routes'/(recipe+'.json')).read_bytes());sid=c.start;seen=set();clock=0
  while sid and sid!='E04.S05':
   self.assertNotIn(sid,seen);seen.add(sid);w['visited'].append(sid);s=c.scenes[sid];decision=s.get('decision');old=dict(w['actors']);pair=route[decision['key']] if decision else {};clock+=s['durationMs'];target=c.transition(sid,w,pair)
   if decision:w['history'][decision['key']]={'scene':sid,'answers':dict(pair),'actors':old,'next':target,'atMs':clock}
   sid=target
  self.assertEqual(sid,'E04.S05');return w
 def test_both_distinct_duty_roles_without_extra_time_or_grants(self):
  for recipe in ['a','b','c']:
   w=self.run_to_scene(recipe)
   for r,p,foreign in [('denis',5,6),('vera',6,5)]:
    requested=[];grant=lambda p:requested.append(p)or p
    x=self.c.project('E04.S05',r,w,{},grant);z=x['shots'][-1];v=z['visual']
    self.assertEqual(sum(q['durationMs'] for q in x['shots']),37000);self.assertEqual((z['id'],z['atMs'],z['durationMs']),(f'E04.S05.P{p:02}',29000,8000))
    self.assertIn(f'assets/visual/clips/e04_e04_s05_p{p:02}.json',requested);self.assertNotIn(f'assets/visual/clips/e04_e04_s05_p{foreign:02}.json',requested)
    self.assertEqual(v['modelUrl'],'assets/visual/e04_duty.glb');self.assertNotIn('dressing',v);self.assertNotIn('portraits',v);self.assertNotIn('cardUrl',v)
    self.assertEqual([q['lineId'] for q in x['cues'] if q['atMs']>=29000],['E04.L043']);self.assertEqual([a['uniformTier'] for a in v['cast']],['trainee','trainee'])
if __name__=='__main__':unittest.main()
