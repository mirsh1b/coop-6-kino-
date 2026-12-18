"""Offline-only mastering. The release needs no codec CLI, inference runtime, or network."""
from __future__ import annotations
import hashlib, json, os, subprocess,tempfile
from pathlib import Path
import numpy as np
from scipy import signal

RATE=24000
ROOT=Path(__file__).resolve().parents[2]
def exec_bytes(args, data=None):
    p=subprocess.run(args,input=data,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=False)
    if p.returncode: raise RuntimeError(f"{args[0]}: {p.stderr.decode(errors='replace')[-950:]}")
    return p.stdout

def decode(path):
    return np.frombuffer(exec_bytes(['ffmpeg','-v','error','-i',str(path),'-vn','-sn','-dn','-ac','1','-ar',str(RATE),'-f','f32le','-']),dtype='<f4')

def write_json(path, data):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
        f.write((json.dumps(data,ensure_ascii=False,indent=2,sort_keys=True)+'\n').encode()); name=f.name
    os.replace(name,path)

def rms(x):
    return float(np.sqrt(np.mean(np.square(x,dtype=np.float64)))) if len(x) else 0.

def envelope(x, hz=25):
    """Amplitude for jaw animation; speech only, no ambient/squelch in the source."""
    window=RATE//hz
    padded=np.pad(x,(0,(-len(x))%window))
    p=np.sqrt(np.square(padded.reshape(-1,window),dtype=np.float64).mean(axis=1))
    db=20*np.log10(1e-8+p/max(0.015,np.percentile(p,92)))
    return np.rint(255*np.clip((db+37)/39,0.,1.)**1.3).astype(int).tolist()

def shape_speech(x, bus):
    """Remove only excessive leading/tail digital silence; preserve breath and final consonants."""
    x=np.asarray(x,dtype=float); x=x-np.median(x)
    if len(x)<RATE//5 or not np.isfinite(x).all(): raise ValueError('empty or invalid speech')
    mask=np.flatnonzero(np.abs(x)>max(0.0007,np.quantile(np.abs(x),.90)*.007))
    if not len(mask): raise ValueError('silent speech')
    x=x[max(0,mask[0]-int(.05*RATE)):min(len(x),mask[-1]+int(.10*RATE)+1)]
    x=np.r_[np.zeros(int(.025*RATE)),x,np.zeros(int(.095*RATE))]
    for hi,cutoff in ((True,75 if bus!='radio' else 210),(False,9900 if bus!='radio' else 4650)):
        x=signal.sosfilt(signal.butter(2,cutoff,fs=RATE,btype='highpass' if hi else 'lowpass',output='sos'),x)
    # Room speech is just high-passed/de-essed by the encoder. Radio has a gentle
    # saturating preamp, not harsh clipping or an alert tone superimposed on words.
    if bus=='radio': x=np.tanh(1.7*x)/1.7
    chunks=np.array_split(x,max(1,len(x)//(RATE//20)))
    mid=np.array([rms(i) for i in chunks]); active=mid[mid>max(.0003,np.max(mid)*.115)]
    level=np.sqrt(np.mean(active**2)) if len(active) else 0.
    if level<.002: raise ValueError('no active signal')
    x*=min(12.,.125/level)
    # Smooth bounded peak curve only above -3 dBFS.
    a=np.abs(x); x=np.sign(x)*np.where(a<.70,a,.70+.17*np.tanh((a-.70)/.17))
    return np.asarray(x,dtype=np.float32)

def pack(x, assets=ROOT/'assets/audio', speech=False):
    a=np.asarray(x,dtype='<f4')
    if a.ndim!=1 or not len(a) or not np.isfinite(a).all() or rms(a)<1.e-5: raise ValueError('invalid audio')
    if np.max(np.abs(a))>1: raise ValueError('clipping input')
    assets.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'encode.ogg'
        # Lossy reconstruction may overshoot the input even if it is below full scale.
        # Inspect the actual 48 kHz Opus decoder output at 4x true-peak; keep -1 dBTP.
        for attempt in range(4):
            exec_bytes(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(RATE),'-ac','1','-i','-',
                '-map_metadata','-1','-fflags','+bitexact','-flags:a','+bitexact','-c:a','libopus',
                '-b:a','48k' if speech else '56k','-application','audio','-frame_duration','20','-f','ogg',str(path)],a.tobytes())
            pcm=np.frombuffer(exec_bytes(['ffmpeg','-v','error','-i',str(path),'-ac','1','-ar','48000','-f','f32le','-']),dtype='<f4')
            peak=float(np.max(np.abs(signal.resample_poly(pcm,4,1))))
            if peak<=.8913:break
            a=(a*(.855/peak)).astype('<f4')
        else:raise ValueError('reconstructed codec peak exceeds the mastering ceiling')
        b=path.read_bytes(); digest=hashlib.sha256(b).hexdigest(); name=digest[:16]+'.ogg'
        dst=assets/name
        if dst.exists() and hashlib.sha256(dst.read_bytes()).hexdigest()!=digest: raise ValueError('asset name collision')
        if not dst.exists():
            with tempfile.NamedTemporaryFile(dir=assets,delete=False) as f: f.write(b); temp=f.name
            os.replace(temp,dst)
        decoded=decode(path)
    if abs(len(decoded)-len(a))>1: raise ValueError(f'codec/sample-length drift: {len(decoded)} != {len(a)}')
    meta={'url':'/assets/audio/'+name,'sha256':digest,'durationMs':int(round(1000*len(decoded)/RATE))}
    if speech: meta.update(envelopeHz=25,envelope=envelope(decoded))
    return meta
