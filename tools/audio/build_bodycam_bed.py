"""One 135 s original continuous sound field plus two synchronized synthetic breathing perspectives.
No external recording, dialogue, alarm, combat or mechanics tied to a cut. Build-time only.
"""
from __future__ import annotations
import json,sys
from pathlib import Path
import numpy as np
from scipy.fft import rfft,irfft,rfftfreq
from scipy.signal import butter,sosfilt
from audio_master import RATE,ROOT,pack,write_json,decode,rms
SECONDS=135;N=RATE*SECONDS

def periodic_noise(rng,low,high):
    f=rfftfreq(N,1/RATE);z=rfft(rng.standard_normal(N,dtype=np.float32));f[0]=1e-10
    # Circular filtering means no tail/head state discontinuity at the long loop boundary.
    h=(1/(1+(low/f)**4))*(1/(1+(f/high)**5));z*=h.astype(np.float32);z[0]=0
    x=irfft(z,n=N);return x/(np.sqrt(np.mean(x*x))+1e-8)
def slow(t,cycles,phase):return np.cos(2*np.pi*t*cycles/SECONDS+phase)
def field():
    g=np.random.default_rng(85520810);t=np.arange(N,dtype=np.float32)/RATE
    air=periodic_noise(g,85,510)*(.0092+.0017*slow(t,3,.4)+.0008*slow(t,8,2.1));
    floor=periodic_noise(g,46,170)*(.0073+.0011*slow(t,2,1.3));moist=periodic_noise(g,680,3600)*(.0055+.0014*slow(t,5,.25)+.001*slow(t,2,1.9));
    far=periodic_noise(g,960,2700)*(.0014+.0005*slow(t,11,1.))
    # No power-on beep, action hit, siren, word, or other repeatable story event in this bed.
    a=(air+floor+moist+far).astype(np.float32);return a
def near_breath(seed):
    rng=np.random.default_rng(seed);events=[];at=rng.uniform(.8,2.8)
    while at<SECONDS:
        in_d=rng.uniform(.50,.96);out_d=rng.uniform(.61,1.18);pause=rng.uniform(.12,.48)
        events.extend([(at,in_d,rng.uniform(.005,.009),rng.uniform(650,1050),True),
                       (at+in_d+pause,out_d,rng.uniform(.0035,.007),rng.uniform(380,690),False)]);at+=rng.uniform(3.65,7.15)
    y=np.zeros(N,dtype=np.float32)
    for t,d,v,c,up in events:
        n=round(d*RATE);r=np.arange(n)/max(1,n-1);src=rng.standard_normal(n)
        body=sosfilt(butter(3,[c*.44,c*1.35],fs=RATE,btype='bandpass',output='sos'),src)
        hiss=sosfilt(butter(2,[c*1.3,min(c*4.4,5100)],fs=RATE,btype='bandpass',output='sos'),src)
        env=np.sin(np.pi*r)**(1.7 if up else 2.2);env*=.78+.22*np.sin(r*2*np.pi*(1.3 if up else 1.8))
        x=(body+(0.27 if up else .12)*hiss)*env;x*=v/(rms(x)+1e-8);idx=(round(t*RATE)+np.arange(n))%N;y[idx]+=x.astype(np.float32)
    return y

def build(root):
    path=root/'audio/foley.json';foley=json.loads(path.read_text());common=field();b=[]
    for k,extra,desc in [('FX.10',None,'continuous-cavity-room'),('FX.11',852091,'continuous-cavity-near-a'),('FX.12',852095,'continuous-cavity-near-b')]:
        wave=common if extra is None else common+near_breath(extra);rec=pack(wave,assets=root/'assets/audio',speech=False);assert rec['durationMs']==135000
        foley[k]=dict(rec,bus='ambience',loop=True,description=desc,phaseSet='room135');buf=decode(root/rec['url'][1:]);b.append(buf);assert abs(buf[-1]-buf[0])<=np.quantile(np.abs(np.diff(buf)),.95),'loop boundary above ordinary field changes';print(k,rec['url'],rec['durationMs'],round(rms(buf),5),'seam delta',float(abs(buf[-1]-buf[0])),flush=True)
    # All perspectives contain the same underlying field and no shared speech. Independently validate the decoded clips, not just the input stems.
    for candidate in b[1:]:
        dots=[]
        for p in range(0,N,15*RATE):
            c=b[0][p:p+15*RATE:5];v=candidate[p:p+15*RATE:5];dots.append(float(np.dot(c,v)/np.sqrt(np.dot(c,c)*np.dot(v,v))))
        assert min(dots)>.75;print('min 15 s common-field correlation',round(min(dots),4),flush=True)
    write_json(path,foley)
if __name__=='__main__':build(ROOT)
