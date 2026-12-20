"""One original weight-bearing wood-on-tile set-down with a quiet fabric finish, not a dropped heavy object."""
from pathlib import Path
import argparse,json
import numpy as np
from audio_master import ROOT,pack,write_json
import build_foley as b
KEY='FX.35';DESC='wooden-feet-weight-onto-dry-tile-with-fabric'
def chair():
 t=b.t;wood=b.band(235,1270);tile=b.band(740,2800);cloth=b.band(1060,4050);shape=np.zeros_like(t)
 # Four feet settle over only 14ms, producing one sense of weight, not four rhythmic knocks.
 for at,g,f in [(0.100,1.,238),(.104,.75,276),(.108,.48,322),(.114,.27,297)]:
  shape+=g*((.034*b.tone(f)+.015*b.tone(f*1.72)+.020*wood)*b.decay(at,.0019,.033)+.013*tile*b.decay(at,.0013,.010))
 shape+=.008*cloth*b.decay(.184,.015,.057)
 return shape
def build(root):
 f=root/'audio/foley.json';j=json.loads(f.read_bytes())
 if KEY in j and j[KEY].get('description')!=DESC:raise ValueError('occupied Foley ID')
 z=pack(b.finish(b.render(KEY,.47,chair),False),assets=root/'assets/audio');j[KEY]=dict(z,loop=False,bus='ambience',description=DESC);write_json(f,j);print(KEY,z['durationMs'],z['url'])
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=ROOT);build(p.parse_args().root)
