"""E07.S04 field eye contact: keep room above the speaking partner's eyes.
The first real two-client capture showed a shoulder and clipped brow. The film
clock, hands, props and branch-specific gestures are unchanged.
"""
from pathlib import Path
import math,sys
from e02_street_reels import ROOT,load,write
from e04_reels import at
from e07_receipt_review import lens
def smooth(x):x=max(0,min(1,x));return x*x*(3-2*x)
def fix(c,role):
 v=role=='vera';other='denis' if v else 'vera'
 nominal=lens(role,0,24);period=[.45,1.52,5.96,7.24] if v else [5.65,7.13,9.20,10.96]
 # Stay slightly forward of this wearer, not halfway across the gap. A small
 # offset puts the body lens outside its own cheek while preserving proximity.
 for row in c['camera']:
  t=row[0];w=smooth((t-period[0])/(period[1]-period[0]))*(1-smooth((t-period[2])/(period[3]-period[2])))
  if w<=0:continue
  base=at(nominal,t);ox,oy,_=at(c['actors'][role]['root'],t);px,py,_=at(c['actors'][other]['root'],t)
  # Current costume roots and the actual crouched head path differ by seat.
  aimx=px+(.065 if v else -.047);aimy=py+(.143 if v else .105)
  aimz=at([(0,1.699),(1.6,1.690),(2.8,1.656),(4.5,1.650),(6.1,1.665),(24,1.679)] if v else [(0,1.625),(7.2,1.592),(8.5,1.573),(10,1.568),(24,1.618)],t)[0]
  dx=aimx-ox;dy=aimy-oy;d=math.hypot(dx,dy);relief=.205 if v else .178
  nx=ox+relief*dx/d;ny=oy+relief*dy/d+(.150 if v else .055)
  dst=(nx,ny,(1.554 if v else 1.599)+.003*math.sin(2.4*t),aimx,aimy,aimz,21.8 if v else 22.4)
  row[1:]=[round(a+(b-a)*w,6) for a,b in zip(base,dst)]
 return c
def create(root=ROOT,source=None):
 root=Path(root);src=Path(source or root)
 for n in range(1,5):
  path=f'assets/visual/clips/e07_receipt_p{n:02}.json';c=load(src/path);write(root/path,fix(c,'vera' if n%2==0 else 'denis'))
if __name__=='__main__':create(*sys.argv[1:])
