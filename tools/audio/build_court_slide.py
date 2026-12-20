"""One purpose-made sliding steel shim: short scrape, one box-side impact, damped metal."""
from pathlib import Path
import argparse,json
import numpy as np
from audio_master import ROOT,pack,write_json
import build_foley as b
KEY='FX.33';DESC='steel-spacer-slides-to-transport-box-wall';ORIGIN_MS=45880;CONTACT_IN_CUE_MS=320
def slide():
 t=b.t;paper=b.band(850,2900);grain=b.band(200,850);bright=b.band(1850,6400)
 onset=np.clip((t-.027)/.09,0,1);stop=np.clip((.320-t)/.021,0,1)
 friction=(.010*paper+.006*grain)*onset*stop*(.58+.42*np.sin(2*np.pi*(t*19+t*t*71))**2)
 # A sliding disk, not a rolling coin: one continuous contact path and exactly one collision.
 tone=np.zeros_like(t)
 for f,g,dt in [(714,.058,.043),(1226,.044,.058),(2061,.028,.034),(2793,.013,.024)]:
  tone+=g*b.tone(f,.2)*b.decay(.320,.0009,dt)
 return .48*(friction+tone+.054*bright*b.decay(.320,.0008,.011)+.041*grain*b.decay(.323,.002,.037))
def build(root):
 f=root/'audio/foley.json';j=json.loads(f.read_bytes())
 if KEY in j and j[KEY].get('description')!=DESC:raise ValueError('occupied Foley ID')
 z=pack(b.finish(b.render(KEY,.72,slide),False),assets=root/'assets/audio')
 j[KEY]=dict(z,loop=False,bus='ambience',description=DESC);write_json(f,j);print(KEY,z['url'],z['durationMs'])
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=ROOT);build(p.parse_args().root)
