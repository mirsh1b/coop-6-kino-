"""A small original Foley library: generated from mechanics, never ripped from recordings."""
from audio_master import RATE as R,ROOT,pack,write_json
import numpy as np
from scipy.signal import butter,sosfilt

def render(key,secs,fn):
    global t,rng
    t=np.arange(round(R*secs))/R
    rng=np.random.default_rng(8552+int(key.split('.')[1]))
    a=fn(); return np.asarray(a,dtype='float32')

def filt(x,lo,hi): return sosfilt(butter(3,[lo,hi],fs=R,btype='bandpass',output='sos'), x)
def band(lo,hi):
    x=filt(rng.normal(size=len(t)),lo,hi); return x/max(1e-7,x.std())
def tone(freq,phase=0): return np.sin(2*np.pi*np.cumsum(np.broadcast_to(freq,t.shape))/R+phase)
def decay(time,attack,tail):
    d=np.maximum(t-time,0); return (1-np.exp(-d/attack))*np.exp(-d/tail)
def paper():
    x=np.zeros_like(t); base=band(650,4300); grains=band(1700,7400)
    # Roller catches, separates sheet, advances it across four little teeth; relay lets go.
    for at,v in [(0.04,.55),(.19,.28),(.54,.18),(1.05,.48),(1.43,.22)]:
        x+=v*decay(at,.0018,.023)*(base+.45*tone(422))
    env=np.clip((t-.18)*11,0,1)*np.clip((1.28-t)*8,0,1)
    feed=tone(94+7*np.sin(t*23))+.23*tone(280)+.18*tone(651)
    x+=.085*env*(feed+.7*grains*(.32+.68*tone(16)**2))
    x+=.095*grains*(decay(1.21,.025,.077)+.6*decay(1.52,.012,.08))
    return x
def room():
    return .008*tone(50)+.0023*tone(100)+.008*band(120,390)+.003*band(1250,3500)
def car():
    rpm=39+.9*np.sin(t*.89)+.42*np.sin(t*2.7); reson=tone(rpm)+.4*tone(2*rpm)+.23*tone(4*rpm)
    return .029*reson+.014*band(65,400)+.004*band(900,1850)
def rain():
    x=.022*band(500,4000)+.017*band(220,1050)
    for at in rng.uniform(.04,t[-1]-.11,85):
        f=rng.uniform(490,2120); x+=rng.uniform(.009,.058)*decay(at,.0005,.008)*tone(f,.2)
    return x
def radio():
    return .155*decay(.019,.0009,.025)*(band(650,6100)+.35*tone(1150))+.17*decay(.059,.0007,.009)*band(330,4900)
def foot():
    low=tone(82+30*np.exp(-np.maximum(t-.07,0)*45))
    return (.30*low+.13*band(110,490))*decay(.07,.003,.052)+.10*band(850,2950)*decay(.125,.013,.067)+.055*band(2100,4800)*decay(.227,.025,.035)
def door():
    return .19*band(710,1950)*decay(.047,.004,.041)+.12*band(130,440)*decay(.13,.009,.085)+(.26*tone(103)+.09*band(500,1540))*decay(.64,.002,.071)
def siren():
    f=540+170*(1-np.cos(2*np.pi*t/2.5)); return .042*(tone(f)+.38*tone(2*f)+.18*tone(3*f))+.007*band(630,2100)
def cloth():
    return .12*(.55*band(480,1650)+.45*band(1300,5200))*(decay(.08,.018,.080)+.72*decay(.29,.035,.100))
def finish(a,loop):
    if loop:
        # Overlap end over beginning; use a piece from the middle on both sides
        # of the seam. The speaking player controls fade-in/out, not this bed.
        k=R//3; u=np.linspace(0,1,k); mixed=a[-k:]*(1-u)+a[:k]*u
        a=np.r_[mixed,a[k:-k]]
    else:
        k=min(len(a)//2,round(R*.012)); a[:k]*=np.linspace(0,1,k); a[-k:]*=np.linspace(1,0,k)
    return np.clip(a,-.88,.88)
rows=[
 ('FX.01',1.85,paper,False,'printer-feed'),
 ('FX.02',7.0,room,True,'station-night'),
 ('FX.03',6.9,car,True,'cabin-idle'),
 ('FX.04',8.4,rain,True,'rain-roof'),
 ('FX.05',.19,radio,False,'radio-switch'),
 ('FX.06',.51,foot,False,'boot-concrete'),
 ('FX.07',1.02,door,False,'closer-latch'),
 ('FX.08',5.34,siren,True,'distant-beacon'),
 ('FX.09',.76,cloth,False,'jacket-radio')]
if __name__=='__main__':
    out={}
    for id,sec,fn,loop,desc in rows:
        a=finish(render(id,sec,fn),loop)
        out[id]=dict(pack(a),bus='ambience',loop=loop,description=desc)
    write_json(ROOT/'audio/foley.json',out)
    print(f'{len(out)} original foley cues, Ogg/Opus decoded at {R} Hz')
