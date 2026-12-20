"""One common original action: a crumpled paper edge is flattened until it lies still."""
from pathlib import Path
import argparse,json
import numpy as np
from audio_master import ROOT,pack,write_json
import build_foley as b
KEY='FX.41';DESC='crumpled-edge-smoothed-flat-in-one-pass'
def paper():
 t=b.t;u=np.clip(t/.91,0.,1.);fine=b.band(1350,4800);paper=b.band(640,2450);warm=b.band(320,1250)
 # Dry pressure stroke, three tiny irregular crease releases early in the pass.
 # No fluttering sheet, repeated loud crack, pen marks, radio, or reaction voice.
 glide=np.sin(np.pi*u)**1.28*(.9-.48*u)
 x=.0145*glide*(.67*paper+.33*warm+.21*fine)*(.73+.27*np.sin(t*21+.26*np.sin(t*35))**2)
 for at,g in [(0.113,.011),(0.259,.019),(0.416,.008)]:
  x+=g*(.76*paper+.24*fine)*b.decay(at,.0035,.022)
 x+=.0047*warm*b.decay(.55,.044,.074)
 # End on the exact flattening landmark, never across the next scene movement.
 return x*np.clip((.91-t)/.070,0,1)
def build(root):
 f=root/'audio/foley.json';j=json.loads(f.read_bytes())
 if KEY in j and j[KEY].get('description')!=DESC:raise ValueError('occupied Foley ID')
 z=pack(b.finish(b.render(KEY,.910,paper),False),assets=root/'assets/audio');j[KEY]=dict(z,loop=False,bus='ambience',description=DESC);write_json(f,j);print(KEY,z['durationMs'],z['url'])
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=ROOT);build(p.parse_args().root)
