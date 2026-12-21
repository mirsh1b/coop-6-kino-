import json,unittest
from pathlib import Path
from server.campaign import Campaign
from server.rules import initial_world
ROOT=Path(__file__).resolve().parents[2]
class HoldReturn(unittest.TestCase):
 def setUp(self):self.c=Campaign.from_disk(ROOT)
 def run_to_scene(self,recipe):
  c=self.c;w=initial_world();route=json.loads((ROOT/'story/tests/routes'/(recipe+'.json')).read_bytes());sid=c.start;seen=set();clock=0
  while sid and sid!='E02.S05':
   self.assertNotIn(sid,seen);seen.add(sid);w['visited'].append(sid);s=c.scenes[sid];decision=s.get('decision');old=dict(w['actors']);pair=route[decision['key']] if decision else {};clock+=s['durationMs'];target=c.transition(sid,w,pair)
   if decision:w['history'][decision['key']]={'scene':sid,'answers':dict(pair),'actors':old,'next':target,'atMs':clock}
   sid=target
  self.assertEqual(sid,'E02.S05');return w
 def test_exact_saved_route_and_role_guards(self):
  for recipe in ['a','k2b']:
   w=self.run_to_scene(recipe);held=recipe=='k2b';self.assertIs(w['flags']['pap.release'],not held)
   for i,r in enumerate(['denis','vera']):
    issued=[];x=self.c.project('E02.S05',r,w,{},lambda p:issued.append(p)or p)
    first,common=x['shots'];got=i+(3 if held else 1);other=(got+1 if i==0 else got-1)
    self.assertEqual((first['id'],first['durationMs'],first['variant']),(f'E02.S05.P0{got}',19000,'R2' if held else 'R1'))
    self.assertEqual((common['id'],common['atMs'],common['durationMs']),(f'E02.S05.P0{i+5}',19000,8000))
    self.assertIn(f'assets/visual/clips/ce02s05p0{got}.json',issued);self.assertNotIn(f'assets/visual/clips/ce02s05p0{other}.json',issued)
    self.assertEqual(first['visual']['dressing']['modelUrl'],f'assets/visual/e02_s05_yard_{r[0]}.glb')
    self.assertFalse(any(c in first['visual'] for c in ('portraits','cardUrl')))
    self.assertEqual([q['lineId'] for q in x['cues'] if q['atMs']==3800],['E02.L042' if held else 'E02.L041'])
if __name__=='__main__':unittest.main()
