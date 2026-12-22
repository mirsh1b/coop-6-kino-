"""A quiet continuation of the authored zinc-cart runoff in E09.S05.

Same physical gutter, not a new event or sampled recording. Distant droplets
and a damp wall reflection remain behind the handoff; no voices, score, or
player/network audio. Limited to the already filmed ten-second second plan.
"""
from pathlib import Path
import argparse,json
import numpy as np
from scipy import signal
from audio_master import RATE, ROOT, pack, rms, write_json

KEY='FX.52'
DESCRIPTION='distant-zinc-cart-runoff-under-press-canopy'
SECONDS=10
SEED=0xE0905C1
TARGET_RMS=.0083

def smooth(x):
 x=np.clip(x,0.,1.);return x*x*(3-2*x)

def synth():
 t=np.arange(RATE*SECONDS)/RATE
 rng=np.random.default_rng(SEED)
 def noise(lo,hi):
  n=signal.sosfilt(signal.butter(3,[lo,hi],btype='bandpass',fs=RATE,output='sos'),rng.standard_normal(len(t)))
  return n/max(rms(n),1e-8)
 drain=noise(175,840); spat=noise(730,3050); room=noise(280,1720)
 # Shared-mode damped panel resonances matching the existing authored FX.51
 # palette, here much smaller and less concentrated at the listener.
 plate=np.zeros_like(t); drop=np.zeros_like(t); start=.035
 while start<SECONDS-.11:
  start+=rng.uniform(.52,1.54)/(23+3.0*np.sin(start*1.73+.4))
  at=round(start*RATE);length=min(len(t)-at,round(.082*RATE))
  if length<=0:break
  dt=t[:length];phase=rng.uniform(-.45,.45);amp=rng.uniform(.31,.77)
  wet=.80+.18*np.sin(start*.67+.22)
  front=(1-np.exp(-dt/.0019))
  ring=sum(level*np.sin(2*np.pi*f*(1+.008*phase)*dt+p)*np.exp(-dt/(decay*wet))
           for f,level,p,decay in ((154,.0043,.18,.040),(287,.0031,.61,.028),(512,.0013,.33,.019)))
  plate[at:at+length]+=amp*front*ring
  drop[at:at+length]+=amp*front*np.exp(-dt/.014)*(.0038*drain[at:at+length]+.0029*spat[at:at+length])
 # A little depth from reflections on masonry; no periodic silence or sudden
 # energy spike. Start/end smoothing is entirely inside the original shot.
 base=(.0050*drain+.0029*room+.0025*spat)*(.91+.055*np.sin(t*.89)+.035*np.sin(t*7.16))
 x=base+plate+drop
 for offset,multiplier in ((.034,.095),(.063,.057),(.107,.025)):
  n=round(offset*RATE);x[n:]+=multiplier*(plate[:-n]+drop[:-n])
 x*=TARGET_RMS/max(rms(x[round(.35*RATE):round(9.25*RATE)]),1.e-8)
 x*=smooth(t/.21)*smooth((SECONDS-t)/.55)
 assert np.max(np.abs(x))<.055
 return x.astype(np.float32)

def build(root):
 p=root/'audio/foley.json';manifest=json.loads(p.read_bytes())
 if KEY in manifest and manifest[KEY].get('description')!=DESCRIPTION:
  raise ValueError(f'{KEY} already reserved for another effect')
 row=pack(synth(),assets=root/'assets/audio')
 assert row['durationMs']==10000
 manifest[KEY]=dict(row,bus='ambience',loop=False,description=DESCRIPTION)
 write_json(p,manifest)
 print(KEY,row['durationMs'],row['url'])

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=ROOT)
 build(p.parse_args().root.resolve())
