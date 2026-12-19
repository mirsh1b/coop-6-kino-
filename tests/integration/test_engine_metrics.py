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
