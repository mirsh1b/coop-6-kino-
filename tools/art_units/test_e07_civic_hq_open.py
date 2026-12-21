"""Both branches and both substitutions via legal saves, never injected statuses."""
from pathlib import Path
import sys,json,unittest
OWN=Path(__file__).resolve().parents[2];SRC=Path(sys.argv.pop(1)).resolve() if len(sys.argv)>1 and not sys.argv[1].startswith('-') else OWN
sys.path[:0]=[str(SRC),str(SRC/'tools/qa')]
from server.campaign import Campaign
from checkpoint_preflight import _prefix
def load(p):return json.loads(p.read_bytes())
class Branches(unittest.TestCase):
 def test_both_remote_roles(self):
  c=Campaign.from_disk(SRC);c.visual={**c.visual,**load(OWN/'art/units/E07.json')['shots']}
  for mode in ['R1','R2']:
   for remote,other,n in [('denis','vera',1),('vera','denis',2)]:
    choices=load(SRC/'story/tests/routes/h1.json');choices['E06.C03']={'denis':('D2' if remote=='denis' else 'D3'),'vera':'V2'}
    choices['E07.C01']={'denis':'D1' if mode=='R1' else 'D2','vera':'V1'}
    w,steps,_=_prefix(c,choices,'E07.S02');self.assertEqual(w['status'][remote],'wounded');self.assertEqual(w['status'][other],'healthy')
    i=n if mode=='R1' else n+2;v=c.project('E07.S02',remote,w,{},lambda p:p)
    row=next(r for r in v['shots'] if r['cameraId'].startswith('hq-') and r['atMs']==0);self.assertEqual(row['id'],f'E07.S02.P{i:02}.HQ')
    self.assertNotIn(remote,[x['role'] for x in row['visual']['cast']]);self.assertEqual(row['visual']['clipUrl'],f'assets/visual/clips/e07_civic_hq{i:02}.json')
    field=c.project('E07.S02',other,w,{},lambda p:p);self.assertFalse(any('e07_civic_hq' in str(q) for q in field['shots']))
if __name__=='__main__':unittest.main()
