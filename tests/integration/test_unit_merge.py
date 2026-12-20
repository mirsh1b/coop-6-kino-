from pathlib import Path
import tempfile,json,sys,unittest
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'tools/art_units'))
from merge_unit import combine,write
class Merge(unittest.TestCase):
 def base(self,k='E07.S05.P10',v='transport'):return {'schema':1,'shots':{k:{'clip':v}}}
 def test_published_independent_rows_survive_and_repeat_is_idempotent(self):
  with tempfile.TemporaryDirectory() as t:
   a,b=self.base(),self.base('E07.S04.P01','archive');write(t,'E07',a,a['shots']);merged=write(t,'E07',b,b['shots'])
   self.assertEqual(len(merged['shots']),2);self.assertEqual(write(t,'E07',a,a['shots']),merged)
   p=Path(t)/'art/units/E07.json';before=p.read_bytes()
   with self.assertRaises(ValueError):write(t,'E07',self.base(v='wrong'),a['shots'])
   self.assertEqual(p.read_bytes(),before)
   newer=write(t,'E07',self.base(v='improved'),a['shots'],True);self.assertEqual(newer['shots']['E07.S04.P01'],b['shots']['E07.S04.P01'])
 def test_wrong_chapter_schema_or_extra_row_fails(self):
  a,b=self.base(),self.base('E07.S04.P01','archive')
  for bad in [self.base('E06.S05.P10'),self.base('E07.S05.P10/extra'),{**b,'schema':True}, {**b,'extra':0}]:
   with self.assertRaises(ValueError):combine(a,bad,'E07',bad.get('shots',{}))
  with self.assertRaises(ValueError):combine(a,b,'E07',set())
if __name__=='__main__':unittest.main()
