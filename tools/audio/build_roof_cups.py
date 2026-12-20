"""One original two-contact performance: separate paper cups settle on the car roof."""
from pathlib import Path
import argparse,json
import numpy as np
from audio_master import ROOT,pack,write_json
import build_foley as b
KEY='FX.43';DESC='two-paper-cup-bases-rest-on-painted-roof'
def rest():
 t=b.t;paper=b.band(640,2310);edge=b.band(1510,3890);body=b.band(210,850);a=np.zeros_like(t)
 # Cardboard edge touches first; then the loaded bottom damps the steel panel.
 # The second set-down is not a time-shifted clone: weight, panel location,
 # high-frequency friction, and how the tip settles on its full base differ.
 for at,k,root,tail in [(0.,1.,187,.064),(3.2,.83,154,.048)]:
  u=np.maximum(0,t-at);d=lambda offset,attack,decay:b.decay(at+offset,attack,decay)
  steel=b.tone(root+28*np.exp(-u*51),.21 if at==0 else .8)
  a+=k*(.025*steel*d(.002,.0037,tail)+.008*b.tone(root*2.39,.51)*d(.003,.002,.029)
        +(.014*paper+.009*body)*d(0.,.002,.016)+.0065*edge*d(.020 if at==0 else .039,.005,.014))
  a+=k*.0035*body*d(.060 if at==0 else .082,.014,.025)
 return a
def build(root):
 f=root/'audio/foley.json';j=json.loads(f.read_bytes())
 if KEY in j and j[KEY].get('description')!=DESC:raise ValueError('occupied Foley ID')
 z=pack(b.finish(b.render(KEY,3.54,rest),False),assets=root/'assets/audio');j[KEY]=dict(z,loop=False,bus='ambience',description=DESC);write_json(f,j);print(KEY,z['durationMs'],z['url'])
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=ROOT);build(p.parse_args().root)
