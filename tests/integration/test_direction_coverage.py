import sys,pathlib,unittest
here=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(here/'tools/qa'))
from direction_coverage import numeric_change,find_unbound
class ActionIsNotAFile(unittest.TestCase):
 def test_return_to_start_is_still_motion(self):
  self.assertGreater(numeric_change([[[0,0],[.5,1.3],[1,0]]],0,1),1)
 def test_static_claim_and_unsourced_actor_are_not_disguised(self):
  a={'worker':{'root':[[0,0,0,0],[2,0,0,0]]}};p={'cart':{'transform':[[0,0,0,0,0,0,0,1]]}};b={'actor':'porterA','object':'trolley','verb':'roll'}
  r=find_unbound(b,a,p,.5,2,{'actors':{'porterA':'worker'},'props':{'trolley':'cart'}})
  self.assertIn('describedMovementHasNearStaticKeys',r);self.assertIn('handTrackNotBound:worker',r);self.assertTrue(any(x.startswith('actorOrPropAliasUnresolved') for x in find_unbound(b,a,p,.5,2,{})))
 def test_no_forced_motion_for_a_quiet_response(self):
  self.assertNotIn('describedMovementHasNearStaticKeys',find_unbound({'actor':'hero','object':'','verb':'listen'},{'hero':{'root':[[0,0,0,0]]}},{},0,3,{}))
