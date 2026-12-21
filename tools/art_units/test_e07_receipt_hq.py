"""Both dispatch histories are obtained with native, legal choices; no injected wounds."""
from pathlib import Path
import sys,json,unittest
OWN=Path(__file__).resolve().parents[2];SRC=Path(sys.argv.pop(1)).resolve() if len(sys.argv)>1 and not sys.argv[1].startswith('-') else OWN
sys.path[:0]=[str(SRC),str(SRC/'tools/qa')]
from server.campaign import Campaign
from checkpoint_preflight import _prefix
from merge_unit import check
def load(p):return json.loads(p.read_bytes())
class HQ(unittest.TestCase):
 def test_saved_routes(self):
  c=Campaign.from_disk(SRC);c.visual=dict(c.visual);c.visual.update(load(OWN/'art/units/E07.json')['shots'])
  for recipe,first in [('d',3),('h1',1)]:
   for wounded,other,owner in [('denis','vera','timur'),('vera','denis','asya')]:
    choices=load(SRC/f'story/tests/routes/{recipe}.json')
    if wounded=='vera':choices['E06.C03']={'denis':'D3','vera':'V2'}
    w,steps,_=_prefix(c,choices,'E07.S04');self.assertGreater(steps,20);self.assertEqual(w['status'][wounded],'wounded');self.assertEqual(w['status'][other],'healthy')
    v=c.project('E07.S04',wounded,w,{},lambda p:p)
    rows=[r for r in v['shots'] if r['cameraId']=='hq-'+owner]
    for r,n in zip(rows,[first+(wounded=='vera'),5+(wounded=='vera')]):
     self.assertEqual(r['id'],f'E07.S04.P{n:02}.HQ');vis=r['visual'];self.assertEqual(vis['clipUrl'],f'assets/visual/clips/e07_receipt_hq{n:02}.json');self.assertIn(owner,[a['role'] for a in vis['cast']]);self.assertNotIn(wounded,[a['role'] for a in vis['cast']]);self.assertNotIn(other,[a['role'] for a in vis['cast']])
    self.assertEqual(sum(r['durationMs'] for r in rows[:2]),39000);self.assertNotIn('e07_receipt_hq',str(c.project('E07.S04',other,w,{},lambda p:p)))
 def test_explicit_key_scope(self):
  check(load(OWN/'art/units/E07.json'),'E07')
  for fake in ['E07.S01.P01.HQ','E07.S04.P01.HQ.HQ','E08.S04.P01.HQ']:
   with self.assertRaises(ValueError):check({'schema':1,'shots':{fake:{'set':'x'}}},'E07')
if __name__=='__main__':unittest.main()
