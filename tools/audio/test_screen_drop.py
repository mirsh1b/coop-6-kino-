"""The branch 12 drip is present once for both seats and never issued elsewhere."""
import os,sys,json,unittest,hashlib,itertools
from pathlib import Path
root=Path(os.environ.get('PATROL_GAME_ROOT',str(Path(__file__).resolve().parents[2]))).resolve()
stage=Path(os.environ.get('PATROL_DRIP_STAGE',str(root))).resolve();sys.path.insert(0,str(root));sys.path.insert(0,str(root/'tools/audio'))
from audio_master import decode,rms
from server.campaign import Campaign
from server.rules import initial_world
def f(k):
 p=stage/k;return p if p.is_file() else root/k
def load(k):return json.loads(f(k).read_bytes())
class ScreenDrop(unittest.TestCase):
 def test_both_once_only_in_shown_joint_branch(self):
  c=Campaign.from_disk(root);c.foley=load('audio/foley.json');c.scenes.update(load('story/episodes/E05.json')['scenes'])
  path=c.foley['FX.42']['url'].lstrip('/')
  for pair,seat in itertools.product([None]+[a+b for a in '123'for b in '123'],('denis','vera')):
   w=initial_world();g=[]
   if pair is not None:w['flags']['cover.pair']=pair
   def grant(k):g.append(k);return k
   s=c.project('E05.S02',seat,w,{},grant);cues=s['cues']
   self.assertEqual([(v['atMs'],v['url'])for v in cues if v.get('fxId')=='FX.42'],[(21230,path)] if pair=='12' else [])
   self.assertEqual(path in g,pair=='12')
   if pair!='12':self.assertNotIn(path,json.dumps(s))
   self.assertEqual(any(v.get('fxId')=='FX.39'for v in cues),pair=='11')
 def test_one_absorbed_contact(self):
  m=load('audio/foley.json')['FX.42'];p=f(m['url'].lstrip('/'))
  self.assertEqual(m['sha256'],hashlib.sha256(p.read_bytes()).hexdigest());y=decode(p)
  self.assertEqual(len(y),280*24);self.assertGreater(rms(y[:30*24]),.005)
  self.assertLess(max(abs(y)),.07);self.assertLess(rms(y[100*24:]),.00035)
  self.assertGreater(rms(y[:40*24]),10*rms(y[80*24:120*24]))
if __name__=='__main__':unittest.main()
