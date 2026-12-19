import json,pathlib,sys,tempfile,unittest
here=pathlib.Path(__file__).parent;sys.path.insert(0,str(here))
from live_decisions import request
class IndependentUIReviewers(unittest.TestCase):
 def test_does_not_invent_an_answer_and_ignores_the_other_seat(self):
  with tempfile.TemporaryDirectory() as loc:
   d=pathlib.Path(loc);q={'key':'C01','prompt':'Ваше решение?','options':[{'id':'A','label':'Вариант А'}],'foreign':'not emitted'}
   self.assertIsNone(request(d,'denis',2,q));self.assertFalse((d/'vera').exists());self.assertNotIn('foreign',next((d/'denis').glob('*.question.json')).read_text())
   (d/'denis/2-C01.answer.json').write_text(json.dumps({'key':'C01','sceneRev':2,'option':'A'}))
   self.assertEqual(request(d,'denis',2,q),'A');self.assertIsNone(request(d,'vera',2,q))
 def test_no_out_of_scope_answer(self):
  with tempfile.TemporaryDirectory() as loc:
   d=pathlib.Path(loc);q={'key':'C02','prompt':'?','options':[{'id':'B','label':'Б'}]};self.assertIsNone(request(d,'vera',7,q))
   (d/'vera/7-C02.answer.json').write_text(json.dumps({'key':'C02','sceneRev':7,'option':'A'}))
   with self.assertRaises(ValueError):request(d,'vera',7,q)
