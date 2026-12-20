"""One original damped practical: filled ceramic cup seats on a thin brass pad; no samples."""
from pathlib import Path
import argparse,json
import numpy as np
from audio_master import ROOT,pack,write_json
import build_foley as b
KEY='FX.32';DESC='filled-ceramic-cup-on-thin-brass-pad';ORIGIN_MS=14250;CONTACT_IN_CUE_MS=100
def cup():
 t=b.t;hit=.100
 # One physical contact only. Short inharmonic ceramic modes plus a lossy thin plate;
 # a tea load damps them, and paper between metal and wood prevents a bell-like ring.
 grain=b.band(850,4100);base=b.band(250,780);water=b.band(330,1020)
 out=.032*grain*b.decay(hit,.0006,.0105)+.043*base*b.decay(hit,.0014,.020)
 for f,g,dt in [(882,.056,.031),(1463,.034,.023),(2284,.017,.017),(3273,.012,.011)]:
  out+=g*b.tone(f,.15)*b.decay(hit,.0007,dt)
 out+=.017*b.tone(261)*b.decay(hit+.0013,.0017,.027)+.0105*water*b.decay(hit+.034,.019,.046)
 return out
def build(root):
 f=root/'audio/foley.json';cat=json.loads(f.read_bytes())
 if KEY in cat and cat[KEY].get('description')!=DESC:raise ValueError('occupied Foley ID')
 z=pack(b.finish(b.render(KEY,.48,cup),False),assets=root/'assets/audio')
 cat[KEY]=dict(z,loop=False,bus='ambience',description=DESC);write_json(f,cat);print(KEY,z['url'],z['durationMs'])
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=ROOT);build(p.parse_args().root)
