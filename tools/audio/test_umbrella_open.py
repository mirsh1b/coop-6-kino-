"""Both conventional seats receive one original material opening; the original uniform sound remains."""
from pathlib import Path
import os,json,itertools,sys,unittest,hashlib
import numpy as np
root=Path(os.environ.get('PATROL_GAME_ROOT',str(Path(__file__).resolve().parents[2]))).resolve()
stage=Path(os.environ.get('PATROL_CANOPY_STAGE',str(root))).resolve();sys.path.insert(0,str(root));sys.path.insert(0,str(root/'tools/audio'))
from audio_master import decode,rms
from server.campaign import Campaign
from server.rules import initial_world
def f(k):
 p=stage/k;return p if p.is_file() else root/k
def load(k):return json.loads(f(k).read_bytes())
class UmbrellaOpen(unittest.TestCase):
 def test_both_real_seat_projections_keep_independent_earlier_effect(self):
  c=Campaign.from_disk(root);c.foley=load('audio/foley.json');c.scenes.update(load('story/episodes/E06.json')['scenes'])
  path=c.foley['FX.44']['url'].lstrip('/')
  for seat,worldFlag in itertools.product(('denis','vera'),[None,True,False]):
   w=initial_world()
   if worldFlag is not None:w['flags']['map.checked']=worldFlag
   p=c.project('E06.S01',seat,w,{},lambda v:v);fx={v['fxId']:(v['atMs'],v.get('durationMs'))for v in p['cues'] if 'fxId' in v}
   self.assertEqual(fx['FX.44'],(7050,720));self.assertEqual(fx['FX.09'][0],4700)
   self.assertEqual([v['url']for v in p['cues'] if v.get('fxId')=='FX.44'],[path])
   bed=[v for v in p['cues'] if v.get('fxId')=='FX.20']
   self.assertEqual([(v['atMs'],v['durationMs'],v['loop'])for v in bed],[(0,42000,True)])
   self.assertFalse(bed[0].get('holdBed'))
   later=min(v['atMs']for v in p['cues']if v.get('lineId') and v['atMs']>7050);self.assertGreaterEqual(later-7770,1000)
 def test_taut_crown_and_quiet_tail(self):
  m=load('audio/foley.json')['FX.44'];p=f(m['url'].lstrip('/'))
  self.assertEqual(m['sha256'],hashlib.sha256(p.read_bytes()).hexdigest());y=decode(p)
  self.assertEqual(len(y),720*24);a=abs(y);self.assertTrue(400*24<=np.argmax(a)<455*24)
  body=rms(y[400*24:460*24]);self.assertGreater(body,3*rms(y[130*24:300*24]))
  self.assertLess(float(a.max()),.09);self.assertLess(rms(y[655*24:]),.00035)
  c=load('audio/catalog.json');v=decode(f(c['E06.L001']['url'].lstrip('/')));pos=7450-500
  self.assertGreater(rms(v[(pos-120)*24:(pos+180)*24]),body*.68*.4*3.16)
 def test_full_wet_bed_stays_behind_real_approved_voices(self):
  c=load('audio/catalog.json');fcat=load('audio/foley.json');b=decode(f(fcat['FX.20']['url'].lstrip('/')))
  ev=load('story/episodes/E06.json')['scenes']['E06.S01']['cues']
  scope=0
  for line in (e for e in ev if e.get('lineId')):
   v=decode(f(c[line['lineId']]['url'].lstrip('/')));sig=.92 if line.get('bus')=='radio' else 1.
   ix=(line['atMs']*24+np.arange(len(v)))%len(b);n=len(v)//1920;scope+=1
   vr=np.sqrt(np.mean((v[:n*1920].reshape(n,1920)*sig)**2,axis=1));ar=np.sqrt(np.mean((b[ix][:n*1920].reshape(n,1920)*.68*.40)**2,axis=1))
   live=vr>.018;self.assertGreater(np.sum(live),8)
   snr=20*np.log10(vr[live]/ar[live])
   self.assertGreater(float(np.percentile(snr,10)),12.0)
  self.assertEqual(scope,5)
if __name__=='__main__':unittest.main()
