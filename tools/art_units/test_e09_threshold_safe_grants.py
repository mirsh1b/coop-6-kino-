"""The safe result retains the same physical station and exact published 8→10 s join."""
from copy import deepcopy
from pathlib import Path
import json,sys,unittest
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from server.campaign import Campaign
from tools.qa.checkpoint_preflight import _prefix
class SafeGrant(unittest.TestCase):
 def test_reached_histories_and_legacy_lens(self):
  c=Campaign.from_disk(ROOT);seen=set()
  for file in sorted((ROOT/'story/tests/routes').glob('*.json')):
   route=json.loads(file.read_bytes());at=_prefix(c,route,'E09.S04')[0];inside=at['flags']['inside'];outside='vera' if inside=='denis' else 'denis';route['E09.C04']={inside:'STAY',outside:'HOLD'};w=_prefix(c,route,'E09.S05')[0];seen.add(inside);original=deepcopy(w)
   for seat,ix in (('denis',0),('vera',1)):
    share=[]
    def grant(path):share.append(path);return path
    p=c.project('E09.S05',seat,w,{},grant);(start,finish)=p['shots'];self.assertEqual(start['atMs']+start['durationMs'],finish['atMs']);self.assertEqual(finish['durationMs'],10000)
    s,f=start['visual'],finish['visual'];self.assertEqual(s['dressing'],f['dressing']);self.assertEqual(f['role'],seat);self.assertEqual(f['clipUrl'],'assets/visual/clips/'+('e09_threshold_safe_'+seat if inside=='vera' else 'e09_exit_p'+('09','10')[ix])+'.json');self.assertNotIn('insideVeraCut',f)
    a,b=[json.loads((ROOT/v['clipUrl']).read_bytes()) for v in (s,f)];self.assertEqual(a['camera'][-1][1:],b['camera'][0][1:]);self.assertEqual({k:v['root'][-1][1:] for k,v in a['actors'].items()},{k:v['root'][0][1:] for k,v in b['actors'].items()});self.assertTrue(all('threshold_safe' not in x for x in share) if inside=='denis' else True)
   self.assertEqual(original,w)
  self.assertEqual(seen,{'denis','vera'})
if __name__=='__main__':unittest.main()
