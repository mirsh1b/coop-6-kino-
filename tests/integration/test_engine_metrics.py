"""Technical diagnostics should reveal what stalled, never a user's story or address."""
import importlib.util
import pathlib
import unittest
P=pathlib.Path(__file__).with_name('duo.py')
spec=importlib.util.spec_from_file_location('paired_gate',P)
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
class EngineSummary(unittest.TestCase):
 def test_only_technical_fields(self):
  raw={'geometry':{'stageBuffer':'816x459','stageTriangles':'65235','secret':'unrelated'},
       'windows':[{'fps':13.4,'text':'hidden','width':816,'nested':{'opaque':True}}]}
  out=module.engine_report(raw);self.assertEqual(out['geometry'],{'stageBuffer':'816x459','stageTriangles':'65235'})
  self.assertEqual(out['renderWindows'],[{'fps':13.4,'width':816}])
 def test_bounded_and_no_samples_is_not_a_pass(self):
  self.assertEqual(module.engine_report({'windows':[]}),{'geometry':{},'renderWindows':[]})
  self.assertEqual(len(module.engine_report({'windows':[{'n':i} for i in range(310)]})['renderWindows']),300)
 def test_opening_intervals_survive_new_document_and_exclude_reload_gap(self):
  all_frames,phases=module.frame_segments([17,20,211],[18,19]);self.assertEqual(all_frames['samples'],5);self.assertEqual(all_frames['maxMs'],211)
  self.assertEqual(phases['opening']['samples'],3);self.assertEqual(phases['outcome']['samples'],2)
  self.assertEqual(module.frame_segments([],[]),({'samples':0},{'opening':{'samples':0},'outcome':{'samples':0}}))
  self.assertNotIn('outcome',module.frame_segments(None,[22])[1])
 def test_frame_claim_log_does_not_store_urls_or_other_query_fields(self):
  self.assertEqual(module.frame_receipt('http://127.0.0.1/api/state?rev=17&playedMs=1200&recover=1&seen=private'),{'rev':17,'playedMs':1200,'recover':True,'fresh':False})
  self.assertIsNone(module.frame_receipt('http://127.0.0.1/media/private'))
  self.assertEqual(module.frame_receipt('/api/state?rev=1x&playedMs=123456789012345')['playedMs'],None)
 def test_endbarrier_snapshot_is_bounded_and_no_hidden_content(self):
  out=module.boundary_snapshot({'phase':'playing','sceneRev':2,'endBarrier':True,'self':{'recovery':{'ready':True,'other':'hidden'},'nick':'hidden'},'scene':{'text':'secret'},'pauseReasons':['drift','secret']})
  self.assertEqual(out['recovery'],{'ready':True});self.assertTrue(out['endBarrier']);self.assertEqual(out['reasons'],['drift']);self.assertNotIn('secret',str(out))
