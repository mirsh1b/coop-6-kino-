"""Existing award and testimony are independent. Retain neutral views on incomplete saves."""
import itertools,json,pathlib,sys,unittest
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from server.campaign import Campaign
from server.rules import initial_world
class AwardProjection(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.camp=Campaign.from_disk(ROOT)
 def opens(self,w,seat):
  p=self.camp.project('E03.S03',seat,w,{},lambda p:p)
  found=[s for s in p['shots'] if s['atMs']==0]
  self.assertEqual(len(found),1);self.assertEqual(found[0]['durationMs'],21000)
  return found[0]
 def test_four_live_pairs_are_independent_and_survive_serialization(self):
  d_by,v_by={},{}
  for d,v in itertools.product(('D1','D2'),('V1','V2')):
   w=initial_world();self.assertEqual(self.camp.transition('E03.S02',w,{'denis':d,'vera':v}),'E03.S03');w=json.loads(json.dumps(w))
   den=self.opens(w,'denis');ver=self.opens(w,'vera')
   self.assertEqual(den['id'],'E03.S03.P07' if d=='D1' else 'E03.S03.P09');self.assertEqual(ver['id'],'E03.S03.P08' if v=='V1' else 'E03.S03.P10')
   self.assertEqual(den,d_by.setdefault(d,den));self.assertEqual(ver,v_by.setdefault(v,ver))
   self.assertIn('sleeve_d.glb',den['visual']['dressing']['modelUrl']);self.assertNotIn('sleeve_d.glb',ver['visual']['dressing']['modelUrl']);
 def test_neutral_fallback_never_guesses_or_changes_saved_facts(self):
  w=initial_world();before=json.dumps(w,sort_keys=True)
  self.assertEqual(self.opens(w,'denis')['id'],'E03.S03.P01');self.assertEqual(self.opens(w,'vera')['id'],'E03.S03.P02');self.assertEqual(json.dumps(w,sort_keys=True),before)
  w['flags']['trophy.real']=False;self.assertEqual(self.opens(w,'vera')['id'],'E03.S03.P02')
