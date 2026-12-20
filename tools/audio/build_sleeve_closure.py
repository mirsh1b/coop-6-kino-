"""One quiet, shared nonverbal sleeve closing, not a clue identifying either insertion."""
from pathlib import Path
import argparse,json
import numpy as np
from audio_master import ROOT,pack,write_json
import build_foley as b
KEY='FX.36';DESC='transparent-sleeve-short-soft-zipper'
def closure():
 t=b.t;film=b.band(1050,4100);teeth=b.band(740,2900);cloth=b.band(220,1080)
 # Fine paper-like flex of clear polymer, then small close-spaced nylon teeth;
 # the cursor's speed follows ease-in/out, not four identical mechanical clicks.
 flex=.012*film*b.decay(.017,.041,.086)+.009*cloth*b.decay(.066,.030,.105)
 start=.16;end=.62;u=np.clip((t-start)/(end-start),0,1)
 speed=np.sin(np.pi*u)**.82;pos=np.cumsum(speed)/b.R;phase=2*np.pi*pos*80
 pull=.022*(.21+.79*(.5+.5*np.sin(phase))**3)*teeth*speed
 finish=(.023*cloth+.020*b.tone(398))*b.decay(end,.002,.023)+.0065*film*b.decay(end+.004,.004,.025)
 return flex+pull+finish
def build(root):
 f=root/'audio/foley.json';j=json.loads(f.read_bytes())
 if KEY in j and j[KEY].get('description')!=DESC:raise ValueError('occupied Foley ID')
 z=pack(b.finish(b.render(KEY,.79,closure),False),assets=root/'assets/audio');j[KEY]=dict(z,loop=False,bus='ambience',description=DESC);write_json(f,j);print(KEY,z['durationMs'],z['url'])
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=ROOT);build(p.parse_args().root)
