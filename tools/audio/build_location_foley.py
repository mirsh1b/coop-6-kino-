"""Eight original cues tied to visible locations and actions; no speech, sampled melodies or branded sounds."""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
import build_foley as b
from audio_master import RATE,ROOT,pack,write_json,decode,rms

def wheel():
    t=b.t;road=b.band(180,820);grit=b.band(1200,4700);axle=b.tone(138+6*np.sin(t*.7))+.24*b.tone(340)
    env=np.sin(np.pi*np.clip((t-.05)/2.58,0,1))**1.25;x=.037*road*env+.005*grit*env
    for at,v in ((.17,1.),(.49,.85),(.83,.82),(1.19,.74),(1.6,.64),(2.09,.49)):
        x+=v*b.decay(at,.004,.040)*(.14*axle+.11*b.band(220,830));x+=.022*v*b.decay(at+.043,.012,.057)*grit
    return x
def paper_breeze():
    t=b.t;fib=b.band(800,3550);edge=b.band(2200,7700);x=np.zeros_like(t)
    for i,(at,v) in enumerate(((.10,.66),(.37,.95),(.59,.53),(.98,.70),(1.25,.42))):
        x+=v*(.14*fib*b.decay(at,.021,.075)+.080*edge*b.decay(at+.05,.005,.024))
    return x
def pharmacy_g():
    t=b.t;x=.12*b.band(500,1920)*b.decay(.055,.002,.024);g4=391.99543598174927
    for at,v in ((.11,1.),(.236,.36)):
        for p,a,tail in ((1.0,.085,.44),(2.006,.034,.29),(2.671,.015,.19),(3.992,.013,.105)):
            x+=v*a*b.tone(g4*p,.15*p)*b.decay(at,.0018,tail)
    return x
def scanfeed():
    t=b.t;grain=b.band(780,4900);whirr=b.tone(116+7*np.sin(t*7))+.28*b.tone(357)+.13*b.tone(466)
    start=np.clip((t-.18)*8,0,1);stop=np.clip((2.32-t)*7,0,1);adv=start*stop
    x=.037*whirr*adv+.046*grain*adv*(.34+.20*np.sin(2*np.pi*t*13.4)**2)
    x+=.085*b.band(250,780)*b.decay(.113,.006,.04)+.068*grain*b.decay(.178,.006,.037)+.07*grain*b.decay(2.28,.018,.109);return x
def scanner_stop():
    t=b.t;drop=np.clip(1.-t/.63,0,1);motor=b.tone(52+85*drop)+.29*b.tone(140+120*drop)
    return .031*motor*drop**1.55+(.105*b.band(1400,5200)+.07*b.tone(300))*b.decay(.437,.0011,.024)+.014*b.band(370,1000)*b.decay(.476,.009,.048)
def connection():
    # Physical handset contact plus short line noise; no OS ringtone or alert copied.
    return .087*b.band(320,2700)*b.decay(.06,.001,.025)+.025*b.band(280,3350)*b.decay(.142,.017,.24)+.033*b.band(720,2300)*b.decay(.17,.0009,.025)
def corridor():
    t=b.t;wind=b.band(110,510);duct=b.tone(86.7+.23*np.sin(t/2))+.28*b.tone(172.9)
    return .0092*wind*(.89+.10*np.sin(t*.6))+.0049*duct+.0025*b.band(1000,2750)
def canopy():
    t=b.t;wet=b.band(750,4200);metal=b.band(260,1040);floor=b.band(130,720);x=.012*wet+.008*metal+.006*floor
    for at in b.rng.uniform(.09,t[-1]-.12,72):
        fr=b.rng.uniform(480,1220);x+=b.rng.uniform(.004,.019)*b.tone(fr,.3)*b.decay(at,.001,.017)
    return x
ROWS=[('FX.13',2.8,wheel,False,'empty-wheel-wet-paving'),('FX.14',1.62,paper_breeze,False,'loose-certificates-in-breeze'),('FX.15',1.95,pharmacy_g,False,'little-door-bell-g4'),('FX.16',2.70,scanfeed,False,'archive-single-sheet-roller'),('FX.17',.9,scanner_stop,False,'scanner-stop-relay'),('FX.18',.76,connection,False,'handset-connection'),('FX.19',16.34,corridor,True,'quiet-clinic-corridor'),('FX.20',17.72,canopy,True,'wet-canopy-and-paving')]
def build(root):
    target=root/'audio/foley.json';j=json.loads(target.read_text());seen=set()
    for key,sec,fn,loop,desc in ROWS:
        wave=b.finish(b.render(key,sec,fn),loop);r=pack(wave,assets=root/'assets/audio');assert r['sha256'] not in seen;seen.add(r['sha256']);j[key]=dict(r,bus='ambience',loop=loop,description=desc);print(key,r['durationMs'],r['url'],flush=True)
    write_json(target,j)
if __name__=='__main__':build(ROOT)
