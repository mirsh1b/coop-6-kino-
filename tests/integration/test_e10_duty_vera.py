import unittest,json
from pathlib import Path
from server.campaign import Campaign
from tests.integration.test_e10_family_witness import advance
ROOT=Path(__file__).resolve().parents[2]
class OtherSeat(unittest.TestCase):
 def test_only_live_volunteer_holds_handset(self):
  c=Campaign.from_disk(ROOT)
  for name,sub in [('h1','timur'),('h2','asya'),('h3','lida')]:
   w=advance(c,ROOT/f'story/tests/routes/{name}.json');self.assertEqual(w['flags']['caller'],'vera')
   for r in ('denis','vera'):
    q=c.project('E10.S04',r,json.loads(json.dumps(w)),{},lambda p:p)['shots'];self.assertEqual(len(q),3);self.assertEqual(sum(p['durationMs']for p in q),44500)
    for p in (q[0],q[-1]):
     v=p['visual'];self.assertIn('e10_call_room_field_vera_vera_',v['clipUrl']);self.assertTrue(v['dressing']['modelUrl'].endswith('e10_call_duty_neutral.glb'));self.assertNotIn('portraits',v);cast=[a['role']for a in v['cast']];self.assertEqual(len(cast),len(set(cast)));self.assertIn('vera',cast);self.assertIn(sub,cast);self.assertNotIn('denis',cast);self.assertNotIn('support_'+sub,cast)
    self.assertTrue(all('visual'in p for p in q));self.assertIn('family_denis',q[1]['visual']['modelUrl'])
if __name__=='__main__':unittest.main()
