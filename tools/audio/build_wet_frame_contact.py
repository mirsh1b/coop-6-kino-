"""Original contact accent for the existing wet notice frame and discarded leaf.

Same on-screen event, source length and cue boundaries. The event is a soft
rim contact on wet paper at +3ms, not a sliding hard shim striking a metal box
at +320ms. Synthesized locally, with no samples/voice/source from outside.
"""
from pathlib import Path
import argparse,json
import numpy as np
from scipy import signal
from audio_master import RATE, ROOT, pack, rms, write_json

KEY='FX.53'
DESC='light-notice-frame-settles-on-wet-paper'
DURATION_MS=720
FIRST_MS=3
SETTLE_MS=399
rng_seed=0xE0950F03

def wave():
 t=np.arange(round(RATE*DURATION_MS/1000))/RATE
 rng=np.random.default_rng(rng_seed)
 def band(lo,hi):
  z=signal.sosfilt(signal.butter(3,[lo,hi],btype='bandpass',fs=RATE,output='sos'),rng.standard_normal(len(t)))
  return z/max(rms(z),1.e-8)
 def knock(at,amplitude,soft=.85):
  u=np.maximum(0,t-at);wet=(t>=at)*(1-np.exp(-u/.0013))
  pressure=.055*band(145,990)*np.exp(-u/(.012*soft))
  rim=(.041*np.sin(2*np.pi*226*u+.19)+.029*np.sin(2*np.pi*421*u+.52))*np.exp(-u/(.031*soft))
  edge=.019*band(850,2400)*np.exp(-u/(.010*soft))
  return amplitude*wet*(pressure+rim+edge)
 # At the rebound apex the frame is not striking the floor. The smaller
 # second contact is placed near the next floor return in the authored clip.
 paper=band(540,1910);cloth=band(1150,3020)
 def leaf(at,amp,tail):
  u=np.maximum(0,t-at);return amp*(t>=at)*(1-np.exp(-u/.008))*np.exp(-u/tail)*(.70*paper+.30*cloth)
 y=knock(FIRST_MS/1000,1.0)+leaf(.013,.019,.069)+leaf(.134,.007,.054)
 y+=knock(SETTLE_MS/1000,.207,.74)+leaf(.411,.006,.064)
 # No transient thicker than the prior authored event; leave mix headroom.
 w=RATE//100
 level=np.sqrt(np.convolve(y*y,np.ones(w)/w,mode='same'))
 y*=.0325/max(float(level.max()),1.e-9)
 taper=np.clip((DURATION_MS/1000-t)/.032,0,1);y*=taper*taper*(3-2*taper)
 assert np.max(np.abs(y))<.145
 return y.astype(np.float32)

def build(root):
 f=root/'audio/foley.json';j=json.loads(f.read_bytes())
 if KEY in j and j[KEY].get('description')!=DESC:raise ValueError(f'{KEY} reserved for other sound')
 v=pack(wave(),assets=root/'assets/audio')
 assert v['durationMs']==DURATION_MS
 j[KEY]=dict(v,bus='ambience',loop=False,description=DESC)
 write_json(f,j)
 print(KEY, v['durationMs'], v['url'])

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=ROOT)
 build(p.parse_args().root.resolve())
