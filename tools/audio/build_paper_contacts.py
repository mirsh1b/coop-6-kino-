"""Two distinct original quiet practicals: cardboard lifting from wood and paper freeing from a clipboard."""
from pathlib import Path
import argparse,json
import numpy as np
from audio_master import ROOT,pack,write_json
import build_foley as b
def cardboard():
 t=b.t;fibre=b.band(230,1250);corr=b.band(760,2400);wood=b.band(320,1300)
 # Slotted handhold takes tension; a short cardboard/wood release, never a set-down.
 a=.020*fibre*b.decay(.012,.029,.074)+.012*corr*b.decay(.055,.014,.078)
 a+=(.019*wood+.010*corr)*b.decay(.240,.0042,.035)+.006*fibre*b.decay(.260,.010,.038)
 return a
def slip():
 t=b.t;thin=b.band(920,3900);tip=b.band(1900,6100);back=b.band(560,1800)
 # A bowed paper edge unbends over one continuous pull. No flap, repeated sheet or case movement.
 u=np.clip(t/.45,0,1);en=np.sin(np.pi*u)**1.5
 return .016*thin*en*(.41+.36*np.sin(2*np.pi*(t*7+.15*np.sin(t*21)))**2)+.012*tip*b.decay(.134,.009,.038)+.009*back*b.decay(.283,.014,.044)
ROWS=[('FX.37',.47,cardboard,'corrugated-handhold-release-from-wood'),('FX.38',.45,slip,'one-sheet-flex-away-from-clipboard')]
def build(root):
 f=root/'audio/foley.json';j=json.loads(f.read_bytes())
 for k,sec,fn,desc in ROWS:
  if k in j and j[k].get('description')!=desc:raise ValueError('occupied Foley ID')
  z=pack(b.finish(b.render(k,sec,fn),False),assets=root/'assets/audio');j[k]=dict(z,loop=False,bus='ambience',description=desc);print(k,z['durationMs'],z['url'])
 write_json(f,j)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=ROOT);build(p.parse_args().root)
