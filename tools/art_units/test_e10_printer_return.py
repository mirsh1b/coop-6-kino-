import json,unittest
from pathlib import Path
from server.campaign import Campaign
from server.rules import initial_world
ROOT=Path(__file__).resolve().parents[2]
class PrinterReturn(unittest.TestCase):
 def setUp(self):self.c=Campaign.from_disk(ROOT)
 def run_to_printer(self,recipe):
  c=self.c;w=initial_world();route=json.loads((ROOT/'story/tests/routes'/(recipe+'.json')).read_bytes());sid=c.start;seen=set();clock=0
  while sid and sid!='E10.S07':
   self.assertNotIn(sid,seen);seen.add(sid);w['visited'].append(sid);s=c.scenes[sid];decision=s.get('decision');old=dict(w['actors']);pair=route[decision['key']] if decision else {};clock+=s['durationMs'];target=c.transition(sid,w,pair)
   if decision:w['history'][decision['key']]={'scene':sid,'answers':dict(pair),'actors':old,'next':target,'atMs':clock}
   sid=target
  self.assertEqual(sid,'E10.S07');return w
 def test_routing(self):
  specific='assets/visual/e10_return_printer_ink.glb'
  for recipe in ['a','b','c','d','h1','h2','h3']:
   w=self.run_to_printer(recipe)
   for r in ['denis','vera']:
    grants=[];grant=lambda p:grants.append(p)or p
    x=self.c.project('E10.S07',r,w,{},grant);shots=x['shots'];self.assertEqual(len(shots),1)
    if shots[0]['id']=='E10.PR.MA':
     self.assertIn(specific,grants);self.assertEqual(w['flags']['ending'],'A');self.assertTrue(w['flags']['bond.mutual']);self.assertEqual([a['uniformTier'] for a in shots[0]['visual']['cast']],['elite','elite']);self.assertEqual([s['atMs'] for s in x['cues']],[320,1400,7400]);self.assertEqual(shots[0]['durationMs'],20000);self.assertEqual(shots[0]['visual']['modelUrl'],'assets/visual/set01.glb')
    else:self.assertNotIn(specific,grants);self.assertNotIn('assets/visual/clips/e10_final_printer_ma.json',grants)
    if recipe=='a':self.assertEqual(shots[0]['id'],'E10.PR.MA')
 def test_one_shared_observable_leaf(self):
  w=self.run_to_printer('a');data=[]
  for r in ['denis','vera']:
   v=self.c.project('E10.S07',r,w,{},lambda p:p)['shots'][0]['visual'];data.append((v['modelUrl'],v['dressing'],v['clipUrl']));self.assertNotIn('portraits',v);self.assertNotIn('cardUrl',v)
  self.assertEqual(*data)
if __name__=='__main__':unittest.main()
