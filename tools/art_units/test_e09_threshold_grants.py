"""Reach both roles through ordinary choices, not a QA-created status."""
from copy import deepcopy
from pathlib import Path
import sys,json,unittest
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from server.campaign import Campaign
from tools.qa.checkpoint_preflight import _prefix
class ReverseOpening(unittest.TestCase):
 def test_two_different_desks_and_authorized_actions(self):
  c=Campaign.from_disk(ROOT);seen=set()
  for file in sorted((ROOT/'story/tests/routes').glob('*.json')):
   w=_prefix(c,json.loads(file.read_bytes()),'E09.S05')[0];before=deepcopy(w);inside=w['flags']['inside'];seen.add(inside)
   for seat,ix in (('denis',0),('vera',1)):
    grants=[]
    def share(p):grants.append(p);return p
    p=c.project('E09.S05',seat,w,{},share);first=[sh for sh in p['shots'] if sh['atMs']==0];self.assertEqual(len(first),1);s=first[0]
    self.assertEqual((s['id'],s['durationMs']),('E09.S05.P'+('01','02','03','04')[(0 if inside=='denis' else 2)+ix],8000));v=s['visual'];self.assertEqual(v['role'],seat)
    expected='assets/visual/e09_exit_'+('d' if seat==inside else 'v')+'.glb';self.assertEqual(v['dressing']['modelUrl'],expected)
    if inside=='vera':
     self.assertIn('e09_threshold_',v['clipUrl']);self.assertNotIn('e09_threshold_'+('04' if ix==0 else '03')+'.json',' '.join(grants));self.assertNotIn('performances',v)
   self.assertEqual(w,before)
  self.assertEqual(seen,{'denis','vera'})
if __name__=='__main__':unittest.main()
