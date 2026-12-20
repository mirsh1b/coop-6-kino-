"""One practical surface track following the actual paired camera transform; no voices, paper, samples or generic crowd."""
import argparse,json
from pathlib import Path
import numpy as np
from audio_master import ROOT,pack,write_json
import build_foley as b
KEY='FX.34';DESC='small-hard-case-roll-then-rubber-shoe-stop'
def source_motion(picture):
 files=[picture/'assets/visual/clips'/f'ce03s01p0{n}.json' for n in (3,4)]
 tracks=[json.loads(f.read_bytes())['props']['court_case']['transform'] for f in files]
 if tracks[0]!=tracks[1]:raise ValueError('record a separate perspective if this physical motion diverges')
 a=np.asarray(tracks[0],float);indices=np.flatnonzero(np.linalg.norm(np.diff(a[:,1:4],axis=0),axis=1)>.0001)
 if not len(indices):raise ValueError('the case must actually move')
 start,end=indices[0],indices[-1]+1;chunk=a[start:end+1];t=chunk[:,0]-chunk[0,0];d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(chunk[:,1:4],axis=0),axis=1))];return chunk[0,0],chunk[-1,0],t,d
def build(root,picture):
 begin,end,kt,kd=source_motion(picture)
 if abs(begin-2.05)>.001 or abs(end-4.78)>.001:raise ValueError('real motion changed: rescore the cue time before rebuilding')
 contact=end-begin
 def case():
  t=b.t;pos=np.interp(t,kt,kd,left=0,right=kd[-1]);v=np.gradient(pos,1/b.R)
  roll=np.sqrt(np.clip(v/.58,0,1.3))*np.clip(t/.065,0,1)*np.clip((contact-t)/.045,0,1)
  # Small feet over hard paving; shell resonance follows speed. No loose microphone inside.
  wheel=(.019*b.band(105,520)+.010*b.band(760,2180))*(.66+.23*np.sin(2*np.pi*pos/.087)+.11*np.sin(2*np.pi*pos/.039))
  inner=.0072*(b.tone(173)+.36*b.tone(344))*(.46+.54*np.sin(2*np.pi*pos/.122)**2)
  # Soft yielding shoe, not a second hard impact. The rest of the shot is silent.
  rubber=(.048*b.band(210,850)+.051*b.tone(102))*b.decay(contact,.0022,.030)
  return roll*(wheel+inner)+rubber+.008*b.band(670,1800)*b.decay(contact+.012,.006,.034)
 f=root/'audio/foley.json';j=json.loads(f.read_bytes())
 if KEY in j and j[KEY].get('description')!=DESC:raise ValueError('occupied Foley ID')
 z=pack(b.finish(b.render(KEY,contact+.29,case),False),assets=root/'assets/audio');j[KEY]=dict(z,loop=False,bus='ambience',description=DESC);write_json(f,j)
 print(KEY,z['durationMs'],z['url'],round(kd[-1],4),'metres from real tracks')
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=ROOT);p.add_argument('--picture',type=Path);a=p.parse_args();build(a.root,a.picture or a.root)
