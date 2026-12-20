"""One private two-stroke pencil observation and one joint-branch soft handoff; entirely original."""
from pathlib import Path
import argparse,json
import numpy as np
from audio_master import ROOT,pack,write_json
import build_foley as b
def basket():
 t=b.t;grip=b.band(180,1050);poly=b.band(650,2300)
 # Both hands share the rubberized handles; short compression transient, not a dropped wire basket.
 x=.022*grip*b.decay(.018,.012,.046)+.010*poly*b.decay(.039,.010,.038)
 x+=.0075*(b.tone(302)+.26*b.tone(557))*b.decay(.057,.003,.035)
 return x
def marks():
 t=b.t;paper=b.band(930,3330);grain=b.band(2100,6700);low=b.band(400,1300);out=np.zeros_like(t)
 # No identifying voices or extra fold noise. Gestures have different speeds and pressures.
 for begin,dt,force,spin in ((0.,.800,1.,19),(1.400,.300,.78,31)):
  q=(t-begin)/dt;inside=(q>0)&(q<1);u=np.clip(q,0,1);touch=np.sin(np.pi*u)**.80
  pressure=.63+.23*np.sin(2*np.pi*(u*1.1+.08))+.12*np.sin(2*np.pi*u*3)
  drag=paper*(.55+.45*np.sin(2*np.pi*(spin*u+.38*np.sin(u*11)))**2)+.32*grain+.21*low
  out+=force*.0195*inside*touch*pressure*drag
 return out
ROWS=[('FX.39',.36,basket,'shared-wire-basket-rubber-handhold-load'),('FX.40',1.72,marks,'two-quiet-graphite-lines-on-folded-map')]
def build(root):
 f=root/'audio/foley.json';j=json.loads(f.read_bytes())
 for k,sec,fn,desc in ROWS:
  if k in j and j[k].get('description')!=desc:raise ValueError('occupied Foley ID')
  z=pack(b.finish(b.render(k,sec,fn),False),assets=root/'assets/audio');j[k]=dict(z,loop=False,bus='ambience',description=desc);print(k,z['durationMs'],z['url'])
 write_json(f,j)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=ROOT);build(p.parse_args().root)
