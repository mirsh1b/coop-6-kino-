import importlib.util,pathlib,tempfile,unittest
P=pathlib.Path(__file__).resolve().parents[2];s=importlib.util.spec_from_file_location('release_readiness',P/'tools/release/readiness.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
class FinalGate(unittest.TestCase):
 def test_absence_is_not_approval(self):
  with tempfile.TemporaryDirectory() as loc:
   d=pathlib.Path(loc);(d/'SCENES.tsv').write_text('scene\tvariant\tview\tbuild\tstatus\treviewer\n');(d/'ISSUES.tsv').write_text('issue\tstate\nV1\tоткрыт\n')
   r=m.check(d,'a'*40)
   self.assertFalse(r['readyForFinalUReview']);self.assertFalse(r['archiveCreated']);self.assertIn('open_or_partly_retested_issues',r['blockingChecks']);self.assertIn('missing_actual_listening_both_mixes',r['blockingChecks'])
 def test_unsigned_gate_or_old_file_cannot_attest(self):
  with tempfile.TemporaryDirectory() as loc:
   d=pathlib.Path(loc);(d/'SCENES.tsv').write_text('scene\tvariant\tview\tbuild\tstatus\treviewer\n');(d/'ISSUES.tsv').write_text('issue\tstate\n')
   review={'checks':{'actual_motion_both_views':{'result':'pass','reviewer':'M2','evidence':[{'file':'missing.mkv','sha256':'a'*64}]}}}
   r=m.check(d,'b'*40,review,evidence=d);self.assertIn('unverified_evidence_actual_motion_both_views',r['blockingChecks']);self.assertIn('review_candidate_mismatch',r['blockingChecks'])
 def test_numeric_only_warning_cannot_block_a_release(self):
  with tempfile.TemporaryDirectory() as loc:
   d=pathlib.Path(loc);(d/'SCENES.tsv').write_text('scene\tvariant\tview\tbuild\tstatus\treviewer\n')
   (d/'ISSUES.tsv').write_text('issue\tstate\treleaseGate\nN001\tнаблюдение\tdiagnostic\n');r=m.check(d,'a'*40)
   self.assertEqual(r['blockingIssueCount'],0);self.assertNotIn('open_or_partly_retested_issues',r['blockingChecks']);self.assertFalse(r['readyForFinalUReview'])
