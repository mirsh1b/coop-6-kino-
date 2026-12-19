import csv,importlib.util,pathlib,sys,tempfile,unittest
P=pathlib.Path(__file__).resolve().parents[2];s=importlib.util.spec_from_file_location('witness',P/'tools/qa/route_witnesses.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
class WitnessLedger(unittest.TestCase):
 def test_does_not_duplicate_or_inherit_a_review(self):
  with tempfile.TemporaryDirectory() as loc:
   out=pathlib.Path(loc)/'SCENES.tsv';out.write_text('\t'.join(m.COLS)+'\n')
   sample={('E01.S01','vera','abc'):('a',0,1)}
   self.assertEqual(m.append_scene_rows(out,'a'*40,sample),1)
   self.assertEqual(m.append_scene_rows(out,'a'*40,sample),0)
   self.assertEqual(m.append_scene_rows(out,'b'*40,sample),1)
   with out.open() as f:rows=list(csv.DictReader(f,delimiter='\t'))
   self.assertEqual({r['status'] for r in rows},{'не проверено'});self.assertEqual({r['reviewer'] for r in rows},{'—'})
