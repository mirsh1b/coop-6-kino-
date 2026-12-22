"""Reversible, offline speech-level pass on two already-recorded transmissions.
No resynthesis, retiming or pitch processing. Retain the signed dry media files.
"""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter,sosfiltfilt
from audio_master import ROOT,RATE,decode,pack,write_json
SOURCE={'E09.L141':('0b6b590a2e9205196fb22b264924fd07d9cdb70eda2b72101bad4e330f74519c',2.45,.35),
        'E09.L145':('31b0dbc92eb8385ea4e155fffb32f8fea22f783bc47da243c86285d9c2806cc1',1.50,1.30)}
def smooth(a,b,x):
 q=np.clip((x-a)/(b-a),0,1);return q*q*(3-2*q)
def processing(y,gain,presence):
 # A symmetric 32ms RMS control never moves a syllable. Fade out correction in
 # pauses/noise, and return loud syllables to unity. Preserve silence itself.
 level=np.sqrt(np.maximum(0,uniform_filter1d(y.astype('d')**2,int(.032*RATE),mode='constant')))
 db=20*np.log10(level+1e-8);active=smooth(-55,-39,db)
 gain_db=gain*active*(1-smooth(-22,-9,db))
 # Broad source-local presence, not a radio re-filter. No added transients or PTT.
 mid=sosfiltfilt(butter(2,[1500,3650],fs=RATE,btype='bandpass',output='sos'),y)
 new=y*10**(gain_db/20)+mid*(10**(presence/20)-1)*active
 # Individual hot wave peaks do not need gain; keep ample codec reconstruction headroom.
 v=np.abs(new);new=np.sign(new)*np.where(v<=.66,v,.66+.15*np.tanh((v-.66)/.15))
 return np.asarray(new,'<f4')
def make(root=ROOT):
 root=Path(root);cat=root/'audio/catalog.json';a=json.loads(cat.read_bytes());changed=0
 for key,(digest,level,presence) in SOURCE.items():
  c=a[key];dry=root/'assets/audio'/(digest[:16]+'.ogg');assert hashlib.sha256(dry.read_bytes()).hexdigest()==digest
  if c.get('presencePass',{}).get('rev')=='return-presence-1':continue
  assert c['sha256']==digest and c['bus']=='radio';x=decode(dry);assets=root/'assets/audio';meta=pack(processing(x,level,presence),assets,speech=True);assert c['durationMs']==meta['durationMs']
  a[key]={**c,**meta,'presencePass':{'rev':'return-presence-1','originalSha256':digest}};changed+=1
 if changed:write_json(cat,a)
 return changed
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=ROOT);print(make(p.parse_args().root))
