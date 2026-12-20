"""The same set05 footprint is the physical reference through all its cuts.
Actors carry the little model at the *edge* of a folded ground sheet, rather
than sinking through a billowing surface over 30 cm above the foot track."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[2]
def arrange(clip):
 cloth=clip.setdefault('props',{}).setdefault('pool_cover',{})
 # If this cut has its own measured handoff, its directed position wins.
 cloth.setdefault('transform',[[0,0,-1.30,0,0,0,0,1]])
 return clip
def build(root=ROOT):
 cat=json.loads((root/'art/catalog.json').read_text());count=0
 for row in cat['shots'].values():
  if row.get('model')!='assets/visual/set05.glb':continue
  for cfg in ([row] if 'clip' in row else row.get('performances',{}).values()):
   path=root/cfg['clip'];v=arrange(json.loads(path.read_text()));path.write_text(json.dumps(v,separators=(',',':'),allow_nan=False)+'\n');count+=1
 return count
if __name__=='__main__':print('set05 clip uses',build())
