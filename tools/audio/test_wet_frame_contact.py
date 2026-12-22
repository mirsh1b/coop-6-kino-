"""Existing physical contact vs exact Opus timing, authority and mouth exclusion."""
from pathlib import Path
import copy
import hashlib
import json
import subprocess
import sys
import unittest

import numpy as np
from audio_master import RATE, ROOT, decode
from build_wet_frame_contact import KEY, DURATION_MS, wave
from test_press_canopy_bed import SEATS, cuefiles, git_path

sys.path[:0]=[str(ROOT),str(ROOT/'tools/qa')]
from checkpoint_preflight import _prefix
from server.campaign import Campaign

SCENE='E09.S05'
CUE='E09.S05.F010'
LEGACY='FX.33'
LEGACY_SHA='df6da8b106572e4eff428acf734f53cbea028c3718e7912980fae2032ae9b264'

def center_peak(x):
 w=RATE//100
 level=np.sqrt(np.convolve(x*x,np.ones(w)/w,mode='same'))
 return float(np.argmax(level)/RATE*1000),float(level.max())

class WetFrameContact(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.c=Campaign.from_disk(ROOT)
  cls.routes=cuefiles(ROOT)

 def test_contact_and_paper_agree_with_real_role_tracks(self):
  c=self.c
  w,*_=_prefix(c,self.routes['a'],SCENE)
  active=[]
  for role in SEATS:
   s=c.project(SCENE,role,w,{},lambda p:p)
   after=s['shots'][-1]
   a=json.loads(git_path(after['visual']['clipUrl']))
   frame=a['props']['p09_exit_frame']['transform']
   leaf=a['props']['p09_exit_leaf']['transform']
   seconds=next(x[0]for x in frame if x[4]>=90)
   leaf_contact=leaf[1][0]
   cue,=[q for q in s['cues'] if q['id']==CUE]
   self.assertEqual((cue['fxId'],cue['atMs'],cue['durationMs']), (KEY,9640,DURATION_MS))
   self.assertFalse(any(k in cue for k in ('loop','holdBed','speaker','text','lineId','ownerCharacter','bedSwitch')))
   self.assertLessEqual(abs(round(seconds*1000)+after['atMs']-cue['atMs']),3)
   self.assertLessEqual(abs(round(leaf_contact*1000)+after['atMs']-cue['atMs']),3)
   active.append(cue['url'])
  self.assertEqual(*active)

 def test_only_the_existing_cue_asset_is_replaced(self):
  c=self.c
  before=copy.deepcopy(c.scenes)
  raw,=[q for q in before[SCENE]['cues'] if q['id']==CUE]
  raw['fxId']=LEGACY
  self.assertEqual(c.foley[LEGACY]['sha256'],LEGACY_SHA)
  for extended in (False,True):
   for name,plan in self.routes.items():
    w,*_=_prefix(c,plan,SCENE,extended_cut=extended)
    expected=w['flags'].get('lead.result') not in ('loss','wound')
    for role in SEATS:
     with self.subTest(extended=extended,name=name,role=role):
      new=c.project(SCENE,role,w,{},lambda p:p)
      live=c.scenes;c.scenes=before
      try: old=c.project(SCENE,role,w,{},lambda p:p)
      finally:c.scenes=live
      a=[x for x in new['cues'] if x['id']==CUE]
      b=[x for x in old['cues'] if x['id']==CUE]
      self.assertEqual(len(a),int(expected));self.assertEqual(len(b),int(expected))
      if not expected:self.assertEqual(new,old);continue
      self.assertEqual(set(a[0]),set(b[0]))
      self.assertEqual({k:v for k,v in a[0].items() if k not in ('fxId','url')},
                       {k:v for k,v in b[0].items() if k not in ('fxId','url')})
      self.assertEqual({**new,'cues':[q for q in new['cues'] if q['id']!=CUE]},
                       {**old,'cues':[q for q in old['cues'] if q['id']!=CUE]})

 def test_codec_duration_and_transient_centers(self):
  c=self.c
  a,b=(ROOT/c.foley[k]['url'].lstrip('/') for k in (LEGACY,KEY))
  self.assertEqual(hashlib.sha256(a.read_bytes()).hexdigest(),LEGACY_SHA)
  self.assertEqual(hashlib.sha256(b.read_bytes()).hexdigest(),c.foley[KEY]['sha256'])
  y,z=decode(a),decode(b)
  self.assertEqual(len(y),len(z));self.assertEqual(len(z),DURATION_MS*24)
  old,rms_old=center_peak(y)
  new,rms_new=center_peak(z)
  self.assertTrue(310<old<345 and 0<new<16)
  self.assertTrue(.85<rms_new/rms_old<1.10)
  self.assertLess(max(np.abs(z)),max(np.abs(y)))
  self.assertTrue(np.isfinite(wave()).all())
  print(f'physical contact ~0–3ms, decoded 10ms RMS peak old→new {old:.2f}→{new:.2f}ms; cue length {len(z)/24:.0f}ms; peak RMS {rms_old:.5f}→{rms_new:.5f}')

if __name__=='__main__':unittest.main()
