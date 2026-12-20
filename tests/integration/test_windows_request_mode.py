import unittest,sys
from pathlib import Path
D=Path(__file__).parent;sys.path.insert(0,str(D))
from windows_request_mode import mode
class Dispatch(unittest.TestCase):
 def test_both_paired_request_versions_and_legacy_smoke(self):
  self.assertEqual(mode('pair-diagnostic-v1 first'),'paired');self.assertEqual(mode('pair-diagnostic-v2 U-0047 | request'),'paired');self.assertEqual(mode('pair-diagnostic-v2\n'),'paired');self.assertEqual(mode('smoke standalone'),'smoke')
 def test_unknown_pair_marker_does_not_run_the_unrelated_harness(self):
  for f in ('','pair-diagnostic-v3','pair-diagnostic-v2oops','pair-diagnostic','pair-diagnostic-v03'):
   with self.assertRaises(ValueError):mode(f)
 def test_windows_job_uses_the_same_tested_selector(self):
  s=(D/'windows-smoke.ps1').read_text();self.assertIn('tests/integration/windows_request_mode.py qa/windows.request',s);self.assertIn("if ($mode -eq 'paired')",s);self.assertNotIn("-like 'pair-diagnostic",s)
if __name__=='__main__':unittest.main()
