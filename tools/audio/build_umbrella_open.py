"""One wet umbrella billows and seats, without adding a fake crowd or rain loop."""
from pathlib import Path
import argparse,json
import numpy as np
from audio_master import ROOT,pack,write_json
import build_foley as b
KEY='FX.44';DESC='wet-umbrella-opens-soft-crown'
def canopy():
 t=b.t;u=np.clip(t/.400,0,1);skin=b.band(360,1680);warm=b.band(100,560);weave=b.band(1400,3200)
 # The fabric displaces air on the way out. Tautness is reached at 400ms;
 # the first large contact is a wet textile crown, not a latch or a hard snap.
 gather=(np.sin(np.pi*u)**1.5)*(.18+.82*u)
 x=.0125*gather*(.48*warm+.37*skin+.15*weave)*(.8+.2*np.sin(t*46+.7)**2)
 dt=np.maximum(0,t-.400)
 x+=(.039*b.tone(100+39*np.exp(-dt*36),.31)+.032*warm+.011*skin)*b.decay(.4,.0032,.041)
 x+=.0075*weave*b.decay(.408,.004,.018)+.0055*skin*b.decay(.427,.009,.029)
 return x
def build(root):
 f=root/'audio/foley.json';j=json.loads(f.read_bytes())
 if KEY in j and j[KEY].get('description')!=DESC:raise ValueError('occupied Foley ID')
 z=pack(b.finish(b.render(KEY,.720,canopy),False),assets=root/'assets/audio');j[KEY]=dict(z,loop=False,bus='ambience',description=DESC);write_json(f,j);print(KEY,z['durationMs'],z['url'])
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=ROOT);build(p.parse_args().root)
