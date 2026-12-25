import unittest
from frame_clock_skew import compare

def trace(*rows):return {'samples': list(rows), 'overflow': 0}
class FrameSkew(unittest.TestCase):
 def test_same_revision_phases_and_sample_alignment(self):
  left=trace([1000,2,100,1,0],[1049,2,125,1,0],[1098,2,162,2,0],[1149,2,200,3,0],[1200,3,0,1,0])
  right=trace([1000,2,83,1,0],[1048,2,108,1,0],[1097,2,101,1,1],[1148,2,200,3,0],[1200,2,200,1,0])
  s=compare(left,right); self.assertEqual(s['coverage']['gridTicks'],5)
  self.assertEqual(s['storyCursorSkew']['active']['p95Ms'],17); self.assertEqual(s['storyCursorSkew']['active']['pairs'],2)
  self.assertEqual(s['storyCursorSkew']['heldOrRecovering']['maxMs'],61); self.assertEqual(s['storyCursorSkew']['ballot']['maxMs'],0)
  self.assertEqual(s['coverage']['differentRevision'],1); self.assertEqual(s['coverage']['pairsWithOldDraw'],1)
  self.assertEqual(s['localSampleOffset']['maxMs'],1); self.assertEqual(s['sampleAgeAtGrid']['maxMs'],3)
 def test_covered_missing_and_old_samples_never_fake_perfect_sync(self):
  a=trace([1000,2,200,0,0],[1300,2,500,0,0]);b=trace([1000,2,200,1,0],[1300,2,500,1,0]);r=compare(a,b)
  self.assertEqual(r['storyCursorSkew']['active'],{'pairs':0});self.assertEqual(r['coverage']['missingFreshSample'],4)
  self.assertEqual(r['coverage']['maxUnmatchedGridMs'],200);self.assertEqual(r['coverage']['notBothVisible'],3)
  self.assertEqual(compare(trace(),b)['coverage']['gridTicks'],0)
