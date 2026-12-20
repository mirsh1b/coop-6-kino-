"""Two real role projections, a precise camera-distance tail, preserved initial dialogue."""
from pathlib import Path
import os,json,itertools,sys,unittest,hashlib
import numpy as np
root=Path(os.environ.get('PATROL_GAME_ROOT',str(Path(__file__).resolve().parents[2]))).resolve()
stage=Path(os.environ.get('PATROL_RUNOFF_STAGE',str(root))).resolve();sys.path.insert(0,str(root));sys.path.insert(0,str(root/'tools/audio'))
from audio_master import decode,rms
from server.campaign import Campaign
from server.rules import initial_world
def f(k):
 p=stage/k;return p if p.is_file() else root/k
def load(k):return json.loads(f(k).read_bytes())
class CartRunoff(unittest.TestCase):
 def test_both_normal_views_same_event_and_existing_voice(self):
  c=Campaign.from_disk(root);c.foley=load('audio/foley.json');c.scenes.update(load('story/episodes/E09.json')['scenes'])
  path=c.foley['FX.51']['url'].lstrip('/')
  for seat,res in itertools.product(('denis','vera'),(True,False,None)):
   w=initial_world()
   if res is not None:w['flags']['pap.release']=res
   v=c.project('E09.S01',seat,w,{},lambda p:p);ev=[q for q in v['cues'] if q.get('fxId')=='FX.51']
   self.assertEqual([(q['atMs'],q['durationMs'],q['url'])for q in ev],[(550,9150,path)])
   self.assertEqual([(q['atMs'],q['durationMs'])for q in v['cues']if q.get('lineId')=='E09.L001'],[(400,9266)])
 def test_drop_to_continuous_then_distance(self):
  c=load('audio/foley.json')['FX.51'];p=f(c['url'].lstrip('/'))
  self.assertEqual(c['sha256'],hashlib.sha256(p.read_bytes()).hexdigest());y=decode(p)
  self.assertEqual(len(y),9150*24);meter=lambda a,b:rms(y[round(a*24000):round(b*24000)])
  self.assertGreater(meter(.012,.036),meter(.061,.087)*2)
  self.assertGreater(meter(.55,1.0),.005);self.assertGreater(meter(1.0,6.0),.005)
  self.assertLess(meter(7.7,8.0),meter(5.5,6.1)*.65);self.assertLess(meter(8.7,9.05),meter(5.5,6.1)*.10)
  self.assertLess(max(abs(y)),.075);self.assertLess(meter(9.11,9.15),.00012)
 def test_opening_spoken_identity_dominates_the_new_water(self):
  cat=load('audio/catalog.json');sfx=load('audio/foley.json');v=decode(f(cat['E09.L001']['url'].lstrip('/')))
  y=decode(f(sfx['FX.51']['url'].lstrip('/')));n=min(len(v)-150*24,len(y))//1920
  vr=np.sqrt(np.mean(v[150*24:150*24+n*1920].reshape(n,1920)**2,axis=1));ar=np.sqrt(np.mean(y[:n*1920].reshape(n,1920)**2,axis=1))*.68*.40
  live=vr>.018;self.assertGreater(np.sum(live),60)
  self.assertGreater(float(np.percentile(20*np.log10(vr[live]/np.maximum(ar[live],1.e-7)),10)),15.)
if __name__=='__main__':unittest.main()
