"""Check real gate-stop animation, public cue scope, decoded Opus and speech margin."""
from copy import deepcopy
from itertools import product
import hashlib
import json
from math import dist,log10
import sys
import unittest
import numpy as np
from scipy.signal import resample_poly
from audio_master import RATE, ROOT, decode, rms
from build_relief_gate_stop import DURATION_MS, KEY
from test_press_canopy_bed import SEATS, cuefiles, git_path

sys.path[:0]=[str(ROOT),str(ROOT/'tools/qa')]
from checkpoint_preflight import _prefix
from server.campaign import Campaign

SCENE='E09.S04'
PREV='E09.S03'
EXPECTED_POSITIONS={f'{SCENE}.P0{i}'for i in range(1,5)}
EXPECTED_ID=f'{SCENE}.F027'
VOICE='E09.L110'
CONTACT_MS=17450

def load_clip(row):return json.loads(git_path(row['visual']['clipUrl']))

def stop_start(clip):
    p=clip['props']['press_relief_flap']
    assert not p.get('visible') or any(row[-1] for row in p['visible'])
    rows=p['transform'];stop=next(q for q in rows if q[6]==78)
    hold=[a for a in rows if a[0]>=stop[0]]
    assert len(hold)>1 and all(a[1:]==stop[1:] for a in hold)
    release=clip['actors']['older']['hands']['r']['keys']
    touch,=[k for k in release if abs(k[0]-stop[0])<1.e-6]
    following=next(x for x in release if x[0]>stop[0]);assert touch[-1]==1 and following[-1]<.81
    camera=min(clip['camera'],key=lambda x:abs(x[0]-stop[0]))
    return round(stop[0]*1000),dist(stop[1:4],camera[1:4])

class ReliefGateStop(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.c=Campaign.from_disk(ROOT);cls.routes=cuefiles(ROOT)
  cls.dec=decode(ROOT/cls.c.foley[KEY]['url'].lstrip('/'))

 def test_public_gate_contact_is_present_on_all_four_opening_positions(self):
  c=self.c;seen={};found_dist=[]
  for recipe in self.routes.values():
   w,*_=_prefix(c,recipe,SCENE)
   for seat in SEATS:
    p=c.project(SCENE,seat,w,{},lambda x:x)
    fx,=[q for q in p['cues'] if q.get('fxId')==KEY]
    shot,=[a for a in p['shots']if a['atMs']<=fx['atMs']<a['atMs']+a['durationMs']]
    self.assertEqual((shot['atMs'],shot['durationMs']),(0,20000));self.assertIn(shot['id'],EXPECTED_POSITIONS)
    if shot['id'] not in seen:
     end,listener=stop_start(load_clip(shot));self.assertEqual(end+shot['atMs'],CONTACT_MS)
     self.assertLess(listener,3.8);found_dist.append(listener);seen[shot['id']]=fx['url']
  self.assertEqual(set(seen),EXPECTED_POSITIONS);self.assertEqual(len(set(seen.values())),1)
  print('four real hinge positions; nearest staging cameras, meters:',','.join(f'{x:.2f}' for x in sorted(found_dist)))

 def test_legal_answer_pairs_keep_all_prior_roles_rules_and_timing(self):
  c=self.c;before=deepcopy(c.scenes);before[SCENE]['cues']=[q for q in before[SCENE]['cues']if q.get('fxId')!=KEY]
  self.assertEqual([s for s,q in c.scenes.items() if any(k.get('fxId')==KEY for k in q['cues'])],[SCENE])
  count=0; variants=set()
  for alternate in (False,True):
   for name,recipe in self.routes.items():
    prev,*_=_prefix(c,recipe,PREV,extended_cut=alternate)
    dec=c.scenes[PREV]['decision'];self.assertEqual(dec['order'],'parallel')
    valid=[[q['id'] for q in c.options(PREV,seat,prev,{})['options']]for seat in SEATS]
    for ans in product(*valid):
     mod={**recipe,dec['key']:dict(zip(SEATS,ans))};w,*_=_prefix(c,mod,SCENE,extended_cut=alternate)
     for seat in SEATS:
      now=c.project(SCENE,seat,w,{},lambda x:x);fx,=[q for q in now['cues']if q.get('fxId')==KEY]
      self.assertEqual((fx['id'],fx['atMs'],fx['durationMs'],fx['bus']),(EXPECTED_ID,CONTACT_MS,DURATION_MS,'ambience'))
      self.assertEqual(set(fx),{'id','fxId','atMs','bus','durationMs','url'})
      self.assertEqual(now['durationMs'],52000)
      old=c.scenes;c.scenes=before
      try:past=c.project(SCENE,seat,w,{},lambda x:x)
      finally:c.scenes=old
      self.assertEqual({**now,'cues':[q for q in now['cues']if q.get('fxId')!=KEY]},past,(name,seat,ans))
      variants.add(now['shots'][1]['variant']);count+=1
  self.assertGreaterEqual(count,200);print('actual role/route projections:',count,'interior branches:',sorted(variants))

 def test_real_opus_accent_at_stop_and_dialogue_in_front(self):
  c=self.c;x=self.dec;p=c.foley[KEY];file=ROOT/p['url'].lstrip('/')
  self.assertEqual(hashlib.sha256(file.read_bytes()).hexdigest(),p['sha256'])
  self.assertEqual(len(x),DURATION_MS*24)
  W=RATE//100
  sm=np.sqrt(np.convolve(x*x,np.ones(W)/W,mode='same')); peak=int(np.argmax(sm))/24
  self.assertTrue(5<=peak<=19);self.assertLess(float(np.max(np.abs(resample_poly(x,4,1)))),.065)
  self.assertLess(rms(x[-24*50:]),.00025)
  w,*_=_prefix(c,self.routes['a'],SCENE);texts=[]
  for seat in SEATS:
   s=c.project(SCENE,seat,w,{},lambda x:x);v,=[q for q in s['cues']if q.get('lineId')==VOICE]; voice=decode(ROOT/v['url'].lstrip('/'))
   i=(CONTACT_MS-v['atMs'])*24;frame=24*25
   fx=.68*x;fx_over_voice=20*log10(rms(voice[i:i+frame])/rms(fx[:frame]))
   self.assertGreater(fx_over_voice,12.0);self.assertGreater(fx_over_voice+20*log10(1/.4),20.0)
   self.assertLess(float(np.max(np.abs(resample_poly(.7944*(voice[i:i+len(fx)]+fx),4,1)))),.80)
   texts.append(fx_over_voice)
  print(f'codec peak center +{peak:.2f}ms; min first 25ms voice/FX {min(texts):.2f} dB before duck, {min(texts)+20*log10(1/.4):.2f} dB after')

if __name__=='__main__':unittest.main()
