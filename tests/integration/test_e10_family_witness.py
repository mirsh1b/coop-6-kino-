"""Selection proofs for a consistent real story world; no table or family metadata is projected."""
import json,unittest
from pathlib import Path
from server.campaign import Campaign
from server.family_call import witnessed,choose
from server.rules import initial_world,StoryError
ROOT=Path(__file__).resolve().parents[2]
def advance(c,rf):
 w=initial_world();d=json.loads(rf.read_bytes());s=c.start
 while s and s!='E10.S04':
  w['visited'].append(s);q=c.scenes[s].get('decision');old=w['actors'].copy();p=d[q['key']]if q else{};n=c.transition(s,w,p)
  if q:w['history'][q['key']]={'scene':s,'answers':p.copy(),'actors':old,'next':n}
  s=n
 assert s=='E10.S04';w['visited'].append(s);return w
class Witness(unittest.TestCase):
 def test_all_real_recipe_worlds_and_stale_answers(self):
  c=Campaign.from_disk(ROOT)
  for f in (ROOT/'story/tests/routes').glob('*.json'):
   w=advance(c,f);facts=witnessed(w);self.assertIsNotNone(facts,f.name);self.assertEqual(facts[:2],(w['flags']['family'],w['flags']['caller']));self.assertEqual(facts,witnessed(json.loads(json.dumps(w))));self.assertTrue(witnessed({**w,'history':{}}));self.assertIsNone(witnessed({**w,'visited':['E10.S04','E10.S03']}))
   for k,v in [('family','unexpected'),('caller','unselected'),('E10.C03.vera','V9')]:self.assertIsNone(witnessed({**w,'flags':{**w['flags'],k:v}}))
   x=json.loads(json.dumps(w));x['history']['E10.C03']['answers']['vera']='incorrect';self.assertIsNone(witnessed(x))
 def test_no_default_without_named_take(self):
  c=Campaign.from_disk(ROOT);w=advance(c,ROOT/'story/tests/routes/b.json');self.assertEqual(witnessed(w)[:2],('nina','denis'));base={'familyCallCut':'home_denis','callTakes':{}};self.assertIsNone(choose(base,'E10.S04.P03',w));self.assertIsNone(choose(base,'E10.S04.P01',w))
 def test_consistent_decline_remains_staff(self):
  w=initial_world();w['visited']=['E10.S03','E10.S04'];w['flags'].update({'E10.C03.denis':'D3','E10.C03.vera':'V4','family':'home','caller':'staff'});self.assertEqual(witnessed(w)[:2],('home','staff'));w['flags']['caller']='denis';self.assertIsNone(witnessed(w));
if __name__=='__main__':unittest.main()
