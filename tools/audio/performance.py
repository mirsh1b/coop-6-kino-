"""A short, restrained original production breath. This is not a recorded or cloned voice.
Use only explicitly directed beats; never sprinkle breaths, laughs or applause over the entire story.
"""
import hashlib
import numpy as np
from scipy.signal import butter,sosfilt
from audio_master import RATE

def inhale(line_id,index,duration_ms,bus):
    n=round(duration_ms*RATE/1000);seed=int.from_bytes(hashlib.sha256((line_id+':'+str(index)).encode()).digest()[:8],'little')
    g=np.random.default_rng(seed);t=np.arange(n)/RATE;u=np.arange(n)/max(1,n-1)
    center=g.uniform(750,1450);outer=g.uniform(3200,5100);noise=g.standard_normal(n)
    body=sosfilt(butter(3,[center*.4,center*1.35],fs=RATE,btype='bandpass',output='sos'),noise)
    air=sosfilt(butter(2,[center*1.3,outer],fs=RATE,btype='bandpass',output='sos'),noise)
    env=(np.sin(np.pi*u)**1.45)*(1-.55*u)*(1+.12*np.sin(2*np.pi*t*g.uniform(5.,9.)))
    x=(body+.30*air)*env;x*=.011/(np.sqrt(np.mean(x*x))+1e-8)
    if bus=='radio':x=sosfilt(butter(2,[260,3600],fs=RATE,btype='bandpass',output='sos'),x)*.82
    return np.asarray(np.r_[x,np.zeros(round(.035*RATE))],dtype=np.float32)

def validate(d):
    if not d:return
    if d.get('space') not in (None,'doorway'):raise ValueError('unknown acoustic perspective')
    if not isinstance(d.get('note'),str) or not d['note'].strip():raise ValueError('missing acting motivation')
    for k,v in d.get('beats',{}).items():
        if str(int(k))!=k or int(k)<0 or not isinstance(v,dict):raise ValueError('invalid speech beat')
        if not -6<=v.get('gainDb',0)<=1 or not 0<=v.get('inhaleMs',0)<=480 or not 0<=v.get('holdMs',0)<=850:raise ValueError('invalid acting beat limits')


def space(y,setting):
    # Gentle real obstruction, used only while the same actor is behind a closed door.
    # Keep intelligible consonants; do not make a new actor by filtering a familiar voice.
    if not setting:return y
    if setting!='doorway':raise ValueError('unknown speech environment')
    low=sosfilt(butter(2,3400,fs=RATE,btype='lowpass',output='sos'),y)
    return np.asarray(.86*(.73*low+.27*y),dtype=np.float32)
