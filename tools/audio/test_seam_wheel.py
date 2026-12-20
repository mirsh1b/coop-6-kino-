"""One wet seam in the visible closing action, on both authorized audio buses."""
from pathlib import Path
import os,json,itertools,sys,unittest,hashlib
import numpy as np
from scipy.signal import butter,sosfilt
root=Path(os.environ.get('PATROL_GAME_ROOT',str(Path(__file__).resolve().parents[2]))).resolve()
stage=Path(os.environ.get('PATROL_WHEEL_STAGE',str(root))).resolve();sys.path.insert(0,str(root));sys.path.insert(0,str(root/'tools/audio'))
from audio_master import decode,rms
from server.campaign import Campaign
from server.rules import initial_world
def f(k):
 p=stage/k;return p if p.is_file() else root/k
def load(k):return json.loads(f(k).read_bytes())
class WetSeam(unittest.TestCase):
 def test_both_shared_with_no_duplicate_impacts(self):
  c=Campaign.from_disk(root);c.foley=load('audio/foley.json');c.scenes.update(load('story/episodes/E06.json')['scenes'])
  path=c.foley['FX.49']['url'].lstrip('/')
  for seat,worldFlag in itertools.product(('denis','vera'),[None,True,False]):
   w=initial_world()
   if worldFlag is not None:w['flags']['map.checked']=worldFlag
   p=c.project('E06.S01',seat,w,{},lambda v:v);rows=[v for v in p['cues']if v.get('fxId')=='FX.49']
   self.assertEqual([(v['atMs'],v['url'])for v in rows],[(34600,path)])
   self.assertFalse(any(v.get('fxId')=='FX.13' for v in p['cues']))
   self.assertEqual([(v['atMs'],v['durationMs'])for v in p['cues']if v.get('fxId')=='FX.20'],[(0,42000)])
 def test_quiet_under_voice_and_clear_of_distant_bed(self):
  cat=load('audio/catalog.json');sfx=load('audio/foley.json');m=sfx['FX.49'];p=f(m['url'].lstrip('/'))
  self.assertEqual(m['sha256'],hashlib.sha256(p.read_bytes()).hexdigest());y=decode(p)
  self.assertEqual(len(y),280*24);self.assertLess(max(abs(y)),.12);self.assertLess(rms(y[170*24:]),.00025)
  b=decode(f(sfx['FX.20']['url'].lstrip('/')));b=b[(34600*24+np.arange(len(y)))%len(b)]
  low=butter(3,[160,670],fs=24000,btype='bandpass',output='sos')
  self.assertGreater(rms(sosfilt(low,y)[:55*24]),1.2*rms(sosfilt(low,b)[:55*24]))
  v=decode(f(cat['E06.L005']['url'].lstrip('/')));ofs=34600-27200
  self.assertLess(rms(y[:120*24])*.68*.4,rms(v[(ofs-100)*24:(ofs+120)*24])*.45)
if __name__=='__main__':unittest.main()
