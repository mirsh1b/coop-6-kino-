"""Original short soft stop of the pivoting service gate in the existing shot.
No external recording; transients are shaped noise and damped mechanical modes.
"""
import argparse
import json
from pathlib import Path
import numpy as np
from scipy import signal
from audio_master import RATE, ROOT, pack, rms, write_json

KEY='FX.54'
DESC='padded-service-gate-at-open-stop'
DURATION_MS=285

def wave():
    n=round(DURATION_MS/1000*RATE)
    t=np.arange(n,dtype=float)/RATE
    u=np.maximum(0,t-.004)
    rng=np.random.default_rng(9540307)
    def band(lo,hi):
        y=signal.sosfilt(signal.butter(3,[lo,hi],fs=RATE,btype='bandpass',output='sos'),rng.standard_normal(n))
        return y/max(1.e-9,rms(y))
    # The small stop absorbs most energy. The frame rings briefly but does not
    # make a second impact: keep the common dialogue in front of this effect.
    attack=(t>=.004)*(1-np.exp(-u/.0015))
    weight=(.62*band(165,720)+.28*np.sin(2*np.pi*241*u+.35))*np.exp(-u/.013)
    steel=(.305*np.sin(2*np.pi*531*u+.19)+.142*np.sin(2*np.pi*1123*u+.63)+.105*np.sin(2*np.pi*1667*u+.90))*np.exp(-u/.037)
    edge=.094*band(1080,2440)*np.exp(-u/.014)
    y=attack*(weight+steel+edge)
    width=RATE//100
    window=np.sqrt(np.convolve(y*y,np.ones(width)/width,mode='same'))
    y*=.0166/max(float(window.max()),1.e-12)
    tail=np.clip((DURATION_MS/1000-t)/.048,0,1)
    y*=tail*tail*(3-2*tail)
    return y.astype(np.float32)

def build(root):
    path=root/'audio/foley.json';bank=json.loads(path.read_bytes())
    if KEY in bank and bank[KEY].get('description')!=DESC:raise ValueError(f'{KEY} already reserved')
    record=pack(wave(),assets=root/'assets/audio')
    assert record['durationMs']==DURATION_MS
    bank[KEY]=dict(record,bus='ambience',loop=False,description=DESC)
    write_json(path,bank)
    print(KEY,record['durationMs'],record['url'])

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--root',type=Path,default=ROOT)
    build(ap.parse_args().root.resolve())
