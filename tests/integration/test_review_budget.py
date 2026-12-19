import sys,pathlib,unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[2]/'tools/qa'));from review_budget import ScreenTime
class CoverageTime(unittest.TestCase):
 def test_actual_edges_can_require_more_than_larger_side(self):
  x=ScreenTime()
  for i,(l,r) in enumerate([(1,1),(2,1),(3,2),(3,3),(3,3)]):
   for s,n in [('denis',l),('vera',r)]:x.observe(str(i),'S',s,{'durationMs':20,'shot':n})
  o=x.report();self.assertEqual(o['theoreticalSeatPairMinimumCinemaMs'],60);self.assertEqual(o['minimumCinemaMsUsingOnlyWitnessedPairings'],80);self.assertEqual(o['uniqueNormalizedSceneSeatPresentations'],6)
 def test_incomplete_pair_is_not_time_evidence(self):
  x=ScreenTime();x.observe('a','S','denis',{'durationMs':15000})
  with self.assertRaises(ValueError):x.report()
