"""Rain gutter runoff hits the broad, shallow bed of a galvanized four-wheel cart."""
from pathlib import Path
import argparse,json
import numpy as np
from audio_master import ROOT,pack,write_json
import build_foley as b
KEY='FX.51';DESC='gutter-runoff-onto-broad-galvanized-cart-then-distant'
def runoff():
 t=b.t;r=b.R;n=len(t);plate=np.zeros(n);spatter=np.zeros(n);spray=b.band(680,4350);drain=b.band(210,1350)
 # Three low, deliberately overdamped broad panel modes. No ringing bucket,
 # rain on a roof, motor, siren, or voices. Vary force and contact spot per drop.
 events=[(.000,1.),(.097,.82),(.203,.90),(.316,.64),(.397,.68),(.473,.70)]
 at=.546
 while at<9.12:
  rate=24+5.0*np.sin(at*1.73+.4)+2.5*np.sin(at*3.07)
  at+=b.rng.uniform(.45,1.52)/rate;events.append((at,b.rng.uniform(.22,.74)))
 for at,amp in events:
  k=round(at*r);m=min(n-k,round(.123*r))
  if m<=0:continue
  u=np.arange(m)/r;wet=.68+.32*np.exp(-max(at-.39,0)*2.1);off=b.rng.uniform(-1,1)
  env=(1.-np.exp(-u/.0013));w=np.zeros(m)
  for f,a,tail,p in [(154,.013,.043,.19),(287,.010,.030,.62),(512,.006,.017,.33)]:
   w+=a*np.sin(2*np.pi*f*(1+.015*off)*u+p)*np.exp(-u/(tail*wet))
  plate[k:k+m]+=amp*env*w
  spatter[k:k+m]+=amp*((.0115*spray[k:k+m]+.0075*drain[k:k+m])*(1.-np.exp(-u/.0011))*np.exp(-u/.011))
 # A continuous narrow stream develops 550 ms after the first drop. A sheet of
 # water damps the early metal, while the turbulent wash remains naturally uneven.
 h=np.clip((t-.36)/.19,0,1);h=h*h*(3-2*h)
 body=h*(.0080*drain+.0060*spray)*(.82+.11*np.sin(t*7.16)+.07*np.sin(t*13.9+.7))
 # The two cameras move toward sheltered desks at scene 6.7. Lose higher air
 # first, then the whole source. No snap to a new acoustic position on the cut.
 walk=np.clip((t-6.15)/3,0,1);walk=walk*walk*(3-2*walk)
 gain=(1-walk)**1.25;result=gain*(plate+body+spatter*(1-.66*walk))
 return result
def build(root):
 f=root/'audio/foley.json';j=json.loads(f.read_bytes())
 if KEY in j and j[KEY].get('description')!=DESC:raise ValueError('occupied Foley ID')
 z=pack(b.finish(b.render(KEY,9.15,runoff),False),assets=root/'assets/audio');j[KEY]=dict(z,loop=False,bus='ambience',description=DESC);write_json(f,j);print(KEY,z['durationMs'],z['url'])
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=ROOT);build(p.parse_args().root)
