import importlib.util,json,pathlib,sys,tempfile,unittest
here=pathlib.Path(__file__).parent;sys.path.insert(0,str(here))
from film import pick,read_plan
class RoutePlan(unittest.TestCase):
 def test_selects_only_visible_choices(self):
  opts=[{'id':'D1'},{'id':'D2'}]
  self.assertEqual(pick(opts,'D1'),0);self.assertEqual(pick(opts,last=True),1)
  with self.assertRaises(ValueError):pick(opts,'unavailable')
 def test_no_hidden_or_injected_parameters(self):
  with tempfile.TemporaryDirectory() as d:
   f=pathlib.Path(d)/'plan.json'
   good={'E01.C01':{'denis':'D1','vera':'V2'}};f.write_text(json.dumps(good));self.assertEqual(read_plan(f),good)
   good['E01.C01']['advanceClock']=90;f.write_text(json.dumps(good))
   with self.assertRaises(ValueError):read_plan(f)
