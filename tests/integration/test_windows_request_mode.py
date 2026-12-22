import unittest,sys
from pathlib import Path
D=Path(__file__).parent;sys.path.insert(0,str(D))
from windows_request_mode import mode
class Dispatch(unittest.TestCase):
 def test_both_paired_request_versions_and_legacy_smoke(self):
  self.assertEqual(mode('pair-diagnostic-v1 first'),'paired');self.assertEqual(mode('pair-diagnostic-v2 U-0047 | request'),'paired');self.assertEqual(mode('pair-diagnostic-v2\n'),'paired');self.assertEqual(mode('smoke standalone'),'smoke')
 def test_small_viewport_is_a_named_diagnostic_only(self):
  self.assertEqual(mode('smoke-viewport-r8-10 | controlled retest'),'smoke-viewport')
  self.assertEqual(mode('smoke-r7-qa09 | old request'),'smoke')
  with self.assertRaises(ValueError):mode('smoke-viewport-r8-11')
 def test_shared_edge_is_named_diagnostic_only(self):
  self.assertEqual(mode('smoke-contexts-r9-11 | reduced duplicate renderer service'),'smoke-contexts')
  with self.assertRaises(ValueError):mode('smoke-contexts-r9-12')
  script=(D/'windows-smoke.ps1').read_text();self.assertIn("if ($mode -eq 'smoke-contexts')",script);self.assertEqual(script.count("'--isolated-contexts'"),1)
 def test_named_warp_smoke_keeps_independent_processes_and_original_real_decision(self):
  self.assertEqual(mode('smoke-warp-r10 | QA-only'), 'smoke-warp')
  with self.assertRaises(ValueError):mode('smoke-warp-r11')
  ps=(D/'windows-smoke.ps1').read_text()
  self.assertIn('extracted_routes.py $game $Revision',ps)
  self.assertIn('throw "Windows clean pair $pass failed"',ps)
  self.assertIn("'--use-angle=d3d11-warp'",(D/'duo.py').read_text())
 def test_unknown_pair_marker_does_not_run_the_unrelated_harness(self):
  for f in ('','pair-diagnostic-v3','pair-diagnostic-v2oops','pair-diagnostic','pair-diagnostic-v03'):
   with self.assertRaises(ValueError):mode(f)
 def test_windows_job_uses_the_same_tested_selector(self):
  s=(D/'windows-smoke.ps1').read_text();self.assertIn('tests/integration/windows_request_mode.py qa/windows.request',s);self.assertIn("if ($mode -eq 'paired')",s);self.assertNotIn("-like 'pair-diagnostic",s)
  self.assertIn("if ($mode -eq 'smoke-viewport')",s);self.assertIn("'--width','960','--height','540'",s)
if __name__=='__main__':unittest.main()
