import copy, json, unittest, importlib.util
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('candidate',ROOT/'tools/release/candidate.py');c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c)
class CallMedia(unittest.TestCase):
 def test_registered_shots_in_portable_host_and_no_draft(self):
  tab=json.loads((ROOT/'art/units/E10.json').read_text())['shots'];refs,_=c.published_visual_media({'shots':tab},[]);count=0
  for sid,base in tab.items():
   for row in base.get('callTakes',{}).values():
    for path in [row['clip'],row['model'],*([row['dressing']['model']] if 'dressing' in row else []),*[x['model'] for x in row['cast']]]:
     self.assertIn(path,refs);self.assertTrue((ROOT/path).is_file());count+=1
  self.assertGreaterEqual(count,12)
 def test_unknown_nested_file_is_not_collected(self):
  src=json.loads((ROOT/'art/units/E10.json').read_text())['shots']['E10.S04.P03'];base=copy.deepcopy(src);tag=next(iter(base['callTakes']));base['callTakes'][tag]['clip']='assets/visual/portrait_draft.webp'
  with self.assertRaises(ValueError):c.published_visual_media({'shots':{'E10.S04.P03':base}},[])
