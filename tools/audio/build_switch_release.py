"""A small power key crosses its detent and extinguishes the indicator; no stamp strike."""
from pathlib import Path
import argparse,json
import numpy as np
from audio_master import ROOT,pack,write_json
import build_foley as b
KEY='FX.46';DESC='small-power-key-crosses-detent'
def detent():
 t=b.t
 # Short asperity at the edge, followed by an overdamped plastic-shell impulse.
 # No "power-down" electronic chirp and no moving stamp or running motor.
 grain=b.band(1070,4310);arm=b.band(460,1950)
 x=(.031*grain+.015*arm)*b.decay(0,.0007,.0053)
 x+=.021*b.tone(681+140*np.exp(-t*178),.55)*b.decay(.0014,.0011,.010)
 x+=.009*b.tone(316,.32)*b.decay(.004,.002,.013)+.0055*arm*b.decay(.006,.002,.009)
 return x
def build(root):
 f=root/'audio/foley.json';j=json.loads(f.read_bytes())
 if KEY in j and j[KEY].get('description')!=DESC:raise ValueError('occupied Foley ID')
 z=pack(b.finish(b.render(KEY,.176,detent),False),assets=root/'assets/audio');j[KEY]=dict(z,loop=False,bus='ambience',description=DESC);write_json(f,j);print(KEY,z['durationMs'],z['url'])
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=ROOT);build(p.parse_args().root)
