"""One common paper cue in the closing pair must not reveal the earlier private graphite observation."""
import os,sys,json,unittest,hashlib
from pathlib import Path
root=Path(os.environ.get('PATROL_GAME_ROOT',str(Path(__file__).resolve().parents[2]))).resolve()
stage=Path(os.environ.get('PATROL_FOLD_STAGE',str(root))).resolve();sys.path.insert(0,str(root));sys.path.insert(0,str(root/'tools/audio'))
from audio_master import decode,rms
from server.campaign import Campaign
from server.rules import initial_world
def f(k):
 p=stage/k;return p if p.is_file() else root/k
def load(k):return json.loads(f(k).read_bytes())
class QueueFold(unittest.TestCase):
 def test_both_shared_without_changing_private_grants(self):
  c=Campaign.from_disk(root);c.foley=load('audio/foley.json');c.scenes.update(load('story/episodes/E03.json')['scenes'])
  ident=set()
  for flag in (True,False,None):
   for seat in ('denis','vera'):
    w=initial_world()
    if flag is not None:w['flags']['map.checked']=flag
    v=c.project('E03.S04',seat,w,{},lambda p:p);rows=[q for q in v['cues'] if q.get('fxId')=='FX.41']
    self.assertEqual(len(rows),1);ident.add(json.dumps(rows[0],sort_keys=True));self.assertEqual(rows[0]['atMs']+rows[0]['durationMs'],43730)
    self.assertEqual(any(q.get('fxId')=='FX.40'for q in v['cues']),seat=='vera'and flag is True)
  self.assertEqual(len(ident),1)
 def test_recorded_stroke_settles_without_impact(self):
  c=load('audio/foley.json')['FX.41'];p=f(c['url'].lstrip('/'));self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),c['sha256']);y=decode(p)
  self.assertEqual(len(y),910*24);self.assertGreater(rms(y[100*24:550*24]),.002);self.assertLess(max(abs(y)),.07);self.assertLess(rms(y[-35*24:]),.00035)
if __name__=='__main__':unittest.main()
