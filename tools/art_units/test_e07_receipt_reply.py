"""Exact legal histories, distinct existing R1/R2 tickets and fixed exit."""
import json,sys,unittest
from pathlib import Path
OWN=Path(__file__).resolve().parents[2]
SRC=Path(sys.argv.pop(1)).resolve() if len(sys.argv)>1 and not sys.argv[1].startswith('-') else OWN
sys.path[:0]=[str(SRC),str(SRC/'tools/qa')]
from checkpoint_preflight import _prefix
from server.campaign import Campaign
class Routes(unittest.TestCase):
 def test_two_existing_field_performances(self):
  c=Campaign.from_disk(SRC);shots=json.loads((OWN/'art/units/E07.json').read_bytes())['shots']
  c.visual=dict(c.visual)
  for n in (3,4):
   k=f'E07.S04.P{n:02}';c.visual[k]=shots[k]
  for recipe,mode,ns in [('a','R1',(1,2)),('c','R2',(3,4)),('k4b','R2',(3,4))]:
   w,_,_=_prefix(c,json.loads((SRC/f'story/tests/routes/{recipe}.json').read_bytes()),'E07.S04')
   self.assertEqual(w['flags']['timur.heard'],mode=='R1')
   for role,n in zip(('denis','vera'),ns):
    view=c.project('E07.S04',role,w,{},lambda p:p)
    rows=[r for r in view['shots'] if r['cameraId']==role]
    self.assertEqual([r['id'] for r in rows],[f'E07.S04.P{i:02}' for i in [n,5+(role=='vera'),7+(role=='vera')]])
    self.assertEqual(sum(r['durationMs'] for r in rows),view['durationMs'])
    self.assertEqual(rows[0]['visual']['clipUrl'],f'assets/visual/clips/e07_receipt_p{n:02}.json')
    self.assertNotIn('performances',rows[0]['visual']);self.assertNotIn('when',rows[0]['visual'])
    foreign=4 if n==3 else 3 if n==4 else 2 if n==1 else 1
    self.assertNotIn(f'e07_receipt_p{foreign:02}.json',str(view))
if __name__=='__main__':unittest.main()
