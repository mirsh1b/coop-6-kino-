"""One drop lands on a tensioned textile screen; no metal, desk, or second impact."""
from pathlib import Path
import argparse,json
import numpy as np
from audio_master import ROOT,pack,write_json
import build_foley as b
KEY='FX.42';DESC='single-water-drop-caught-by-taut-cloth'
def catch():
 t=b.t
 # A soft textile arrests the drop: low inharmonic membrane response, fast top
 # absorption. No long, high-Q droplet ring as on glass or in a standing pool.
 membrane=.028*b.tone(173+48*np.exp(-t*63),.19)*b.decay(0,.0019,.024)
 ripple=.0093*b.tone(337+67*np.exp(-t*65),.74)*b.decay(.0014,.0024,.019)
 splash=.030*(.52*b.band(420,1510)+.48*b.band(1400,3640))*b.decay(0,.0014,.0075)
 fibre=.009*b.band(510,2010)*b.decay(.005,.0046,.019)
 return membrane+ripple+splash+fibre
def build(root):
 f=root/'audio/foley.json';j=json.loads(f.read_bytes())
 if KEY in j and j[KEY].get('description')!=DESC:raise ValueError('occupied Foley ID')
 z=pack(b.finish(b.render(KEY,.280,catch),False),assets=root/'assets/audio');j[KEY]=dict(z,loop=False,bus='ambience',description=DESC);write_json(f,j);print(KEY,z['durationMs'],z['url'])
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=ROOT);build(p.parse_args().root)
