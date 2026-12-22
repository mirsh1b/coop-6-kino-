"""Private physical key cue: actual saved legal entries, exact grants and dry timing."""
from copy import deepcopy
from http.client import HTTPConnection
from pathlib import Path
import hashlib
import json
import sys
import threading
import unittest
import numpy as np
from scipy.signal import butter, resample_poly, sosfiltfilt
from audio_master import RATE, ROOT, decode, rms
from build_handoff_press_key import KEY,DURATION_MS
from test_press_canopy_bed import SEATS, cuefiles, git_path

sys.path[:0]=[str(ROOT),str(ROOT/'tools/qa')]
from checkpoint_preflight import _prefix,prepare
from server.campaign import Campaign
from server.main import COOKIE,LANServer

SCENE='E09.S06'
NOW=21500
YES={'h1':('denis','timur','E09.L150'),'h2':('denis','asya','E09.L151'),
     'h3':('denis','lida','E09.L152'),'returnvt':('vera','timur','E09.L153'),
     'returnva':('vera','asya','E09.L154'),'d':('vera','lida','E09.L155')}

def route(name):
 for folder in (ROOT/'story/tests/routes',ROOT/'tools/qa/scene_recipes'):
  p=folder/f'{name}.json'
  if p.is_file():return json.loads(p.read_bytes())
 raise AssertionError(f'no recorded legal recipe {name}')

class HandoffPressKey(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.c=Campaign.from_disk(ROOT)
  cls.known=cuefiles(ROOT);cls.known.update({q:route(q)for q in YES})
  cls.effect=decode(ROOT/cls.c.foley[KEY]['url'].lstrip('/'))

 def test_exact_old_voice_gate_and_staging_from_all_six_native_recipes(self):
  c=self.c;seen=set();scoped=0;paired=0
  before=deepcopy(c.scenes);before[SCENE]['cues']=[q for q in before[SCENE]['cues'] if q.get('fxId')!=KEY]
  self.assertEqual([s for s,q in c.scenes.items()if any(a.get('fxId')==KEY for a in q['cues'])],[SCENE])
  contact=[x for x in c.scenes[SCENE]['cues']if x.get('fxId')==KEY]
  voice=[x for x in before[SCENE]['cues']if x.get('lineId')in {x[2]for x in YES.values()}]
  self.assertEqual((len(contact),len(voice)),(6,6))
  match=lambda x:{k:x[k] for k in ('visibility','ownerCharacter','when','atMs')}
  self.assertEqual(list(map(match,contact)),list(map(match,voice)))
  ids={x['id'] for x in c.scenes[SCENE]['cues']}; self.assertEqual(len(ids),len(c.scenes[SCENE]['cues']))
  for alt in (False,True):
   for name,recipe in self.known.items():
    w,*_=_prefix(c,recipe,SCENE,extended_cut=alt)
    results={}
    for role in SEATS:
     p=c.project(SCENE,role,w,{},lambda rel:rel);results[role]=p;paired+=1
     scoped_owner=[x for x in p['cues']if x.get('lineId')in {b[2]for b in YES.values()}]
     fx=[x for x in p['cues']if x.get('fxId')==KEY];self.assertEqual(len(fx),len(scoped_owner));self.assertLessEqual(len(fx),1)
     self.assertEqual(p['durationMs'],32000)
     stock=c.scenes;c.scenes=before
     try:baseline=c.project(SCENE,role,w,{},lambda rel:rel)
     finally:c.scenes=stock
     self.assertEqual({**p,'cues':[x for x in p['cues'] if x.get('fxId')!=KEY]},baseline)
     if not fx:continue
     scoped+=1; q,=fx;v,=scoped_owner
     self.assertEqual((q['atMs'],q['durationMs'],q['bus']),(NOW,DURATION_MS,'ambience'))
     self.assertEqual(set(q),{'id','fxId','atMs','bus','durationMs','url'})
     self.assertEqual(p['cues'][-1],v);self.assertEqual(v['atMs'],NOW)
     shot=p['shots'][-1];tx=json.loads(git_path(shot['visual']['clipUrl']))
     key=tx['props']['handoff_button']['transform'];rest=key[0][3];z=min(y[3]for y in key)
     first=min(y[0]for y in key if abs(y[3]-z)<1.e-7)
     self.assertLess(abs(rest-z-.012),1.e-6); self.assertEqual(round(first*1000)+shot['atMs'],NOW)
     ons=next(x for x in tx['props']['handoff_signal']['visible'] if x[-1]);self.assertEqual(ons,[11.53,1.0]);seen.add(v['lineId'])
    if name in YES:
     owner,actor,line=YES[name];other=next(x for x in SEATS if x!=owner)
     self.assertEqual(results[owner]['cues'][-1]['lineId'],line)
     self.assertEqual(results[owner]['cues'][-1]['speaker'],actor)
     self.assertFalse(any(q['atMs']==NOW for q in results[other]['cues']))
     view=results[other]['shots'][-1]['visual'];old=json.loads(git_path(view['clipUrl']))
     self.assertEqual(old['props']['handoff_signal']['visible'],[[0,0],[22,0]])
  self.assertEqual(seen,{x[2] for x in YES.values()});self.assertGreaterEqual(paired,76)
  print('actual role/edition paths:',paired,'granted scoped key:',scoped,'all six owners/actors verified')

 def test_only_issuing_role_gets_new_bytes_in_real_local_lan_handler(self):
  wanted=self.c.foley[KEY]['sha256'];asset=self.c.foley[KEY]['url']
  for fixture,(seat,kind,line) in YES.items():
   with self.subTest(fixture=fixture),prepare(ROOT,SCENE,fixture) as q:
    with LANServer(('127.0.0.1',0),ROOT,q.game) as s:
     runner=threading.Thread(target=s.serve_forever,args=(.015,),daemon=True);runner.start()
     def get(role,url):
      h={'Cookie':f'{COOKIE}={q.credential_for(role)}','Connection':'close'}
      conn=HTTPConnection('127.0.0.1',s.server_port,timeout=5)
      try:
       conn.request('GET',url,headers=h);reply=conn.getresponse();return reply.status,reply.read()
      finally:conn.close()
     try:
      urls={}
      for role in SEATS:
       self.assertEqual(get(role,'/')[0],200)
       st,b=get(role,'/api/state?fresh=1');self.assertEqual(st,200);snap=json.loads(b)
       self.assertEqual((snap['self']['role'],snap['scene']['id']),(role,SCENE));self.assertEqual(snap['elapsedMs'],0)
       cue=[x for x in snap['scene']['cues']if x.get('fxId')==KEY]
       self.assertEqual(len(cue),int(role==seat));self.assertEqual(get(role,asset)[0],404)
       if cue:urls[role]=cue[0]['url']
      only=urls[seat];status,buf=get(seat,only)
      self.assertEqual(status,200);self.assertTrue(buf.startswith(b'OggS'))
      self.assertEqual(hashlib.sha256(buf).hexdigest(),wanted)
      self.assertIn(get(next(x for x in SEATS if x!=seat),only)[0],(403,404))
     finally:s.shutdown();runner.join(timeout=3)

 def test_short_tactile_pcm_finishes_before_all_six_unmodified_words(self):
  c=self.c;x=self.effect;self.assertEqual(len(x),DURATION_MS*24)
  media=c.foley[KEY];file=ROOT/media['url'].lstrip('/');self.assertEqual(hashlib.sha256(file.read_bytes()).hexdigest(),media['sha256'])
  self.assertLess(float(np.max(np.abs(resample_poly(x,4,1)))),.091);self.assertGreater(rms(x),.008)
  window=RATE//100;p=np.sqrt(np.convolve(x*x,np.ones(window)/window,mode='same'));self.assertTrue(3.0<float(np.argmax(p)/24)<16.0)
  self.assertLess(rms(x[-24*8:]),.0015)
  b=butter(4,[290,3150],btype='bandpass',fs=RATE,output='sos');front=[]
  for _,_,lid in YES.values():
   original=c.audio[lid];voice=decode(ROOT/original['url'].lstrip('/'))
   y=sosfiltfilt(b,voice);win=y[:window*25].reshape(-1,window)
   start=int(np.flatnonzero(np.sqrt(np.mean(win**2,axis=1))>10**(-44/20))[0])*10
   self.assertGreaterEqual(start,DURATION_MS+15);front.append(start)
  print('52ms tactile contact ends before earliest active speech windows:',front)

if __name__=='__main__':unittest.main()
