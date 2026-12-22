"""Original non-verbal tactile button stop; only the holder's issued channel."""
import argparse
import json
from pathlib import Path
import numpy as np
from scipy import signal
from audio_master import RATE, ROOT, pack, rms, write_json

KEY='FX.55'
DESC='private-handoff-transmit-key-depression'
DURATION_MS=52

def wave():
    n=round(DURATION_MS/1000*RATE)
    t=np.arange(n,dtype=float)/RATE
    u=np.maximum(0,(t-.0031))
    rng=np.random.default_rng(55184507)
    dust=signal.sosfilt(signal.butter(3,[580,3010],fs=RATE,btype='bandpass',output='sos'),rng.standard_normal(n))
    dust/=max(1.e-9,rms(dust))
    attack=(t>=.0031)*(1-np.exp(-u/.0007))
    modes=(.24*np.sin(2*np.pi*454*u+.32)+.33*np.sin(2*np.pi*715*u+.31)+.17*np.sin(2*np.pi*1415*u+.38))*np.exp(-u/.0083)
    snap=.41*dust*np.exp(-u/.0038)
    plastic=.11*np.sin(2*np.pi*1030*u+.90)*np.exp(-u/.012)
    y=attack*(modes+snap+plastic)
    window=np.ones(RATE//100)/(RATE//100)
    y*=.020/max(float(np.sqrt(np.convolve(y*y,window,mode='same')).max()),1.e-9)
    edge=np.clip((DURATION_MS/1000-t)/.011,0,1);y*=edge*edge*(3-2*edge)
    return y.astype(np.float32)

def build(root):
    path=root/'audio/foley.json';bank=json.loads(path.read_bytes())
    if KEY in bank and bank[KEY].get('description')!=DESC:raise ValueError(f'{KEY} reserved')
    record=pack(wave(),assets=root/'assets/audio')
    assert record['durationMs']==DURATION_MS
    bank[KEY]=dict(record,bus='ambience',loop=False,description=DESC)
    write_json(path,bank)
    print(KEY,record['durationMs'],record['url'])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=ROOT)
    build(p.parse_args().root.resolve())
