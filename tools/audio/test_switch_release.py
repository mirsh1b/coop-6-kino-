"""The power switch is shared by every legal path, and the click does not blot out the next syllable."""
from pathlib import Path
import os,json,itertools,sys,unittest,hashlib
import numpy as np
from scipy.signal import butter,sosfilt
root=Path(os.environ.get('PATROL_GAME_ROOT',str(Path(__file__).resolve().parents[2]))).resolve()
stage=Path(os.environ.get('PATROL_SWITCH_STAGE',str(root))).resolve();sys.path.insert(0,str(root));sys.path.insert(0,str(root/'tools/audio'))
from audio_master import decode,rms
from server.campaign import Campaign
from server.rules import initial_world
def f(k):
 p=stage/k;return p if p.is_file() else root/k
def load(k):return json.loads(f(k).read_bytes())
class SwitchRelease(unittest.TestCase):
 def test_both_shared_without_branch_leak(self):
  c=Campaign.from_disk(root);c.foley=load('audio/foley.json');c.scenes.update(load('story/episodes/E05.json')['scenes'])
  path=c.foley['FX.46']['url'].lstrip('/')
  for pair,seat in itertools.product([None]+[d+v for d in '123'for v in '123'],('denis','vera')):
   w=initial_world()
   if pair:w['flags']['cover.pair']=pair
   p=c.project('E05.S02',seat,w,{},lambda v:v);rows=[v for v in p['cues'] if v.get('fxId')=='FX.46']
   self.assertEqual([(v['atMs'],v['url'])for v in rows],[(50880,path)])
   self.assertEqual(any(v.get('fxId')=='FX.42'for v in p['cues']),pair=='12')
   self.assertEqual([(v['atMs'],v['durationMs'],v['loop'])for v in p['cues']if v.get('fxId')=='FX.23'],[(0,56000,True)])
 def test_contact_fades_in_the_real_speech_gap(self):
  m=load('audio/foley.json')['FX.46'];p=f(m['url'].lstrip('/'))
  self.assertEqual(m['sha256'],hashlib.sha256(p.read_bytes()).hexdigest());y=decode(p)
  self.assertEqual(len(y),176*24);a=abs(y)
  self.assertGreater(rms(y[:30*24]),.0028);self.assertLess(max(a),.045)
  self.assertLess(rms(y[50*24:]),.00015);self.assertLess(rms(y[50*24:]),.025*rms(y[:30*24]))
  c=load('audio/catalog.json');v=decode(f(c['E05.L024']['url'].lstrip('/')));pos=50880-45200
  self.assertLess(rms(v[(pos-50)*24:pos*24]),.002)
  self.assertGreater(rms(v[(pos+50)*24:(pos+125)*24]),rms(y[50*24:125*24])*.68*.40*20)
 def test_shared_bed_preserves_discrete_new_contacts_and_active_words(self):
  c=load('audio/foley.json');b=decode(f(c['FX.23']['url'].lstrip('/')))
  for key,at,limits,win in [('FX.46',50880,(1230,4000),25),('FX.42',21230,(1200,3800),30)]:
   y=decode(f(c[key]['url'].lstrip('/')));d=b[(at*24+np.arange(len(y)))%len(b)]
   h=butter(3,limits,fs=24000,btype='bandpass',output='sos')
   self.assertGreater(rms(sosfilt(h,y)[:win*24]),1.4*rms(sosfilt(h,d)[:win*24]))
  cc=load('audio/catalog.json');raw=load('story/episodes/E05.json')['scenes']['E05.S02']['cues']
  for q in (v for v in raw if v.get('lineId')):
   y=decode(f(cc[q['lineId']]['url'].lstrip('/')));n=len(y)//1920;d=b[(q['atMs']*24+np.arange(n*1920))%len(b)]
   vr=np.sqrt(np.mean(y[:n*1920].reshape(n,1920)**2,axis=1));ar=np.sqrt(np.mean(d.reshape(n,1920)**2,axis=1))*.68*.40
   self.assertGreater(float(np.percentile(20*np.log10(vr[vr>.018]/ar[vr>.018]),10)),15.)
if __name__=='__main__':unittest.main()
