"""A loaded platform caster compresses, displaces a film of water and leaves the seam."""
from pathlib import Path
import argparse,json
import numpy as np
from audio_master import ROOT,pack,write_json
import build_foley as b
KEY='FX.49';DESC='single-wet-caster-crosses-shallow-paving-joint'
def cross():
 t=b.t;road=b.band(180,700);rubber=b.band(400,1350);water=b.band(1150,4050)
 # One short, broad, soft thud with pressure spray. Keep metal ringing and
 # extra wheel revolutions out; the original rain bed already supplies texture.
 d=b.decay
 u=np.maximum(0,t-.013)
 compressed=.041*b.tone(138+47*np.exp(-u*55),.32)*d(.002,.003,.035)
 wet=.032*road*d(0,.002,.025)+.017*rubber*d(.009,.004,.018)
 rim=.011*water*d(.015,.002,.018)+.004*water*d(.046,.008,.021)
 return compressed+wet+rim
def build(root):
 f=root/'audio/foley.json';j=json.loads(f.read_bytes())
 if KEY in j and j[KEY].get('description')!=DESC:raise ValueError('occupied Foley ID')
 z=pack(b.finish(b.render(KEY,.280,cross),False),assets=root/'assets/audio');j[KEY]=dict(z,loop=False,bus='ambience',description=DESC);write_json(f,j);print(KEY,z['durationMs'],z['url'])
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=ROOT);build(p.parse_args().root)
