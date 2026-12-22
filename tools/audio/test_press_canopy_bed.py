"""Film range, real media and role-authorized dry/weather comparison. Never an ear test."""
from pathlib import Path
import copy
import hashlib
import json
import math
import subprocess
import sys
import unittest

import numpy as np
from scipy import signal
from audio_master import RATE, ROOT, decode, rms
from build_press_canopy_bed import KEY, synth

sys.path[:0]=[str(ROOT),str(ROOT/'tools/qa')]
from checkpoint_preflight import _prefix
from server.campaign import Campaign

SCENE='E09.S05'
SEATS=('denis','vera')
CASES=('a','b','c','d','h1','h2','h3','k1a','k1b','k2a','k2b','k3a','k3b','k4a','k4b','k5a','k5b',
       'm2e09wd','m2e09wv')
def read(p):return json.loads(Path(p).read_bytes())
def git_path(p):
 q=ROOT/p
 return q.read_bytes() if q.is_file() else subprocess.check_output(['git','-C',str(ROOT),'show','HEAD:'+p])
def cuefiles(root):
 def pick(tag):
  for p in (root/'story/tests/routes'/f'{tag}.json',root/'tools/qa/scene_recipes'/f'{tag}.json'):
   if p.is_file():return read(p)
  raise AssertionError('missing otherwise evidenced fixture: '+tag)
 return {k:pick(k) for k in CASES}
def ampdb(x):return 20*math.log10(max(1.e-8,float(x)))

class PressCanopy(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.c=Campaign.from_disk(ROOT)
  cls.dec=decode(ROOT/cls.c.foley[KEY]['url'].lstrip('/'))
  cls.routes=cuefiles(ROOT)

 def test_real_scene_range_and_previous_grants_preserved(self):
  c=self.c;original=copy.deepcopy(c.scenes)
  original[SCENE]['cues']=[v for v in original[SCENE]['cues'] if v.get('fxId')!=KEY]
  for alternate in (False,True):
   for name,plan in self.routes.items():
    world,*_=_prefix(c,plan,SCENE,extended_cut=alternate);flags=world['flags']
    allowed=flags.get('lead.result') not in ('loss','wound')
    if name in ('a','b','c'):self.assertTrue(allowed)
    if name in ('d','h1','h2','h3','m2e09wd','m2e09wv'):self.assertFalse(allowed)
    for seat in SEATS:
     with self.subTest(alternate=alternate,name=name,seat=seat):
      now=c.project(SCENE,seat,world,{},lambda p:p)
      old=c.scenes;c.scenes=original
      try: before=c.project(SCENE,seat,world,{},lambda p:p)
      finally:c.scenes=old
      cues=[x for x in now['cues'] if x.get('fxId')==KEY]
      original_now={**now,'cues':[x for x in now['cues'] if x.get('fxId')!=KEY]}
      self.assertEqual(original_now,before)
      self.assertEqual((now['durationMs'],now.get('take')),(18000,None))
      if not allowed:self.assertEqual(cues,[]);continue
      bed,=cues
      self.assertEqual((bed['atMs'],bed['durationMs'],bed['bus']),(8000,10000,'ambience'))
      self.assertFalse(any(k in bed for k in ('loop','holdBed','speaker','text','lineId','ownerCharacter','bedSwitch')))
      after=now['shots'][-1]
      self.assertEqual((after['atMs'],after['durationMs'],after['variant']),(8000,10000,'S'))
      self.assertEqual(after['visual']['modelUrl'],'assets/visual/e09_printworks.glb')
      rain=json.loads(git_path(after['visual']['clipUrl']))['props']['p09_rain']
      self.assertEqual([x[1:4] for x in rain['transform']],[[-3.98,-1.46,-.53]]*2)
      self.assertFalse('visible' in rain and all(not row[-1] for row in rain['visible']))
  self.assertEqual([sid for sid,s in c.scenes.items() if any(q.get('fxId')==KEY for q in s['cues'])],[SCENE])

 def test_future_outcome_cannot_leak_through_weather(self):
  c=self.c
  for extended in (False,True):
   seen={role:[] for role in SEATS}
   for recipe,expected in (('a',None),('a','wound'),('h1','loss')):
    route=copy.deepcopy(self.routes[recipe])
    if expected is not None: route['E09.C04']={'denis':'STAY','vera':'MOVE'}
    w,*_=_prefix(c,route,SCENE,extended_cut=extended)
    self.assertEqual(w['flags'].get('asya.cause'),expected)
    self.assertNotIn(w['flags'].get('lead.result'),('loss','wound'))
    for role in SEATS:
     s=c.project(SCENE,role,w,{},lambda p:p)
     self.assertEqual(s['shots'][-1]['variant'],'S')
     bed,=[v for v in s['cues'] if v.get('fxId')==KEY]
     seen[role].append(bed)
   self.assertTrue(all(v[0]==v[1]==v[2] for v in seen.values()))

 def test_exact_native_durations_no_clipping_and_soft_edges(self):
  row=self.c.foley[KEY];p=ROOT/row['url'].lstrip('/')
  self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),row['sha256'])
  self.assertEqual(len(self.dec),10000*24)
  self.assertTrue(np.isfinite(self.dec).all())
  self.assertEqual(len(synth()),len(self.dec))
  core=self.dec[8400:222000]
  self.assertTrue(.0072<rms(core)<.0092)
  self.assertLess(float(np.max(np.abs(signal.resample_poly(self.dec,4,1)))),.063)
  self.assertLess(rms(self.dec[:round(RATE*.052)]),.0025)
  self.assertLess(rms(self.dec[-round(RATE*.055):]),.0008)
  self.assertLess(abs(float(np.corrcoef(core[:RATE*2],core[3*RATE:5*RATE])[0,1])),.16)

 def test_stock_duck_leaves_existing_utterance_dominant(self):
  c=self.c;world,*_=_prefix(c,self.routes['a'],SCENE)
  all_ducked=[];all_not_ducked=[]
  for role in SEATS:
   s=c.project(SCENE,role,world,{},lambda p:p)
   for line in (v for v in s['cues'] if v.get('lineId')):
    at=line['atMs'];offset=8000
    start=max(0,at-offset);start_voice=max(0,offset-at)
    pcm=decode(ROOT/line['url'])
    n=min(len(self.dec)-start*24,len(pcm)-start_voice*24)//1920
    if n<=0:continue
    voiced=np.sqrt(np.mean(pcm[start_voice*24:start_voice*24+n*1920].reshape(n,1920)**2,axis=1))
    noise=np.sqrt(np.mean(self.dec[start*24:start*24+n*1920].reshape(n,1920)**2,axis=1))
    gate=voiced>.018
    # Compare both sides of the actual stock mixer. Master -2dB cancels from
    # ratios; worst case before duck is reported separately from stable duck.
    voice=voiced[gate]*(.92 if line['bus']=='radio' else 1.)
    floor=np.maximum(noise[gate]*.68,1.e-7)
    all_ducked.extend(20*np.log10(voice/(floor*.40)))
    all_not_ducked.extend(20*np.log10(voice/floor))
  self.assertGreater(len(all_ducked),62)
  self.assertGreater(float(np.percentile(all_ducked,10)),18)
  self.assertGreater(float(np.percentile(all_not_ducked,10)),10)
  print(f'active 80ms windows={len(all_ducked)}, p10 margins pre-duck {np.percentile(all_not_ducked,10):.2f} dB / steady duck {np.percentile(all_ducked,10):.2f} dB')

if __name__=='__main__':unittest.main()
