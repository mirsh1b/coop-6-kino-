import unittest,json
from pathlib import Path
from server.campaign import Campaign
from tests.integration.test_e10_family_witness import advance
ROOT=Path(__file__).resolve().parents[2]
class Duty(unittest.TestCase):
 def test_valid_authorized_room_at_both_ends(self):
  c=Campaign.from_disk(ROOT)
  for name in ('b','c','d','k1b','k3b','k4b'):
   w=advance(c,ROOT/f'story/tests/routes/{name}.json');self.assertEqual(w['flags']['caller'],'denis')
   for r in ('denis','vera'):
    q=c.project('E10.S04',r,json.loads(json.dumps(w)),{},lambda p:p)['shots'];self.assertEqual(len(q),3);self.assertEqual(sum(p['durationMs']for p in q),44500)
    for p in (q[0],q[-1]):
     v=p['visual'];self.assertIn('e10_call_room_field_denis_denis_',v['clipUrl']);self.assertTrue(v['dressing']['modelUrl'].endswith('e10_call_duty_neutral.glb'));self.assertNotIn('home',str(v));self.assertNotIn('portraits',v);cast=[a['role']for a in v['cast']];self.assertEqual(len(cast),len(set(cast)));self.assertIn('denis',cast)
     if name=='d':self.assertNotIn('vera',cast);self.assertIn('lida',cast);self.assertNotIn('support_lida',cast)
    self.assertTrue(all('visual'in p for p in q))
if __name__=='__main__':unittest.main()
