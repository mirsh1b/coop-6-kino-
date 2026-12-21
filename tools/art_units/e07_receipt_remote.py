"""Field eyeline with a remote partner: stable props, no absent person or hands."""
import argparse,sys
from copy import deepcopy
from math import hypot,sin
from pathlib import Path
from e07_receipt_reply import load,write,sample
ROOT=Path(__file__).resolve().parents[2]

# World coordinates of the persistent counter, physical objects and the aisle.
# These tasks do not depend on which reply the remote person previously chose.
SHEET=(-2.91,10.34,1.094);SLEEVE=(-2.483,10.345,1.10)
RADIO=(-2.675,10.617,1.163);CABINET=(-3.53,11.31,.795)
def track(who,branch):
 d=who=='denis';paper=SHEET if d else SLEEVE
 return [
 [0,*paper,26],[1.38,*paper,28],
 [3.15,*((-2.868,10.329,1.105) if d else (-2.505,10.315,1.105)),34],
 [5.36,*paper,31],[6.79,-2.70,10.40,1.125,24],
 [8.44,*((-2.91,10.34,1.095) if d else (-2.53,10.32,1.14)),30],
 [10.33,*((-2.91,10.34,1.11) if d else (-2.58,10.225,1.151)),31],
 [12.93,*((-2.905,10.331,1.10) if d else (-2.591,10.326,1.108)),29],
 [14.55,*RADIO,29],[16.22,*RADIO,33],
 [17.71,*((-2.89,10.31,1.13) if d and branch=='R2' else (-2.82,10.30,1.10) if d else (-2.518,10.29,1.19) if branch=='R2' else (-2.651,10.619,1.16)),30],
 [19.25,*((-2.849,10.293,1.135) if d and branch=='R2' else (-2.86,10.32,1.104) if d else (-2.524,10.279,1.192) if branch=='R2' else RADIO),30],
 [21.72,*RADIO,29],[24,*RADIO,27],[26.8,*RADIO,31],
 [29.54,-2.80 if d else -2.52,10.47,1.13,27],[31.07,-3.36 if d else -2.97,10.85,1.14,25],
 [32.55,*CABINET,29],[34.25,-3.52,11.32,1.04,27],
 [36.18,-3.02,12.26,1.19,25],[39,-2.71,12.78,1.23,27],
 [42.44,-2.73,13.07,1.248,27],[45.44,-2.70,13.62,1.30,25],
 [48.62,-2.73,14.01,1.34,27],[53,-2.71,14.18,1.35,25]]
def solo(src,seat,st,branch):
 out=deepcopy(src);partner='vera' if seat=='denis' else 'denis';out['actors'].pop(partner)
 # If the owner never touched the object, it remains on its original desk
 # mark for ALL three cuts. A field actor cannot move remote hands via props.
 name,rest=(('receipt_sleeve',[-2.482,10.345,1.088,0,0,0,1]) if seat=='denis' else ('receipt_pencil',[-2.952,10.235,1.096,0,0,22,1]))
 d=src['duration'];out['props'][name]['transform']=[[0,*rest],[d,*rest]]
 aims=track(seat,branch)
 times=sorted({0,d,*[r[0] for r in src['camera']],*[r[0]-st for r in aims if st<=r[0]<=st+d]})
 camera=[]
 for t in times:
  pos=sample(src['actors'][seat]['root'],t);px,py=pos[:2];x,y,z,mm=sample(aims,t+st);_,_,basez,*_=sample(src['camera'],t);dx=x-px;dy=y-py;dist=max(.001,hypot(dx,dy))
  # Eye relief brings the lens forward of the rig's own brow, not directly
  # down into the hand. The same formula is used on either side of every cut.
  eye=.255 if seat=='denis' else .239
  camera.append([round(t,6),*[round(v,6) for v in (px+dx*eye/dist,py+dy*eye/dist,basez,x,y,z,mm)]])
 out['camera']=camera;return out
def create(root=ROOT,source=None,overlays=()):
 root=Path(root);src=Path(source or root);book=load(root/'art/units/E07.json')
 def find(p):
  for base in [*map(Path,overlays),src]:
   if (base/p).is_file():return load(base/p)
  raise FileNotFoundError(p)
 for n in range(1,9):
  k=f'E07.S04.P{n:02}';u=book['shots'][k];mode='R1' if n<=2 else 'R2' if n<=4 else 'common'
  path=u['performances'][mode]['clip'] if mode!='common' else u['clip']
  assert path==f'assets/visual/clips/e07_receipt_p{n:02}.json'
  st=0 if n<=4 else 24 if n<=6 else 39
  c=solo(find(path),'denis' if n%2 else 'vera',st,mode)
  u['remoteDeskPartner']=f'assets/visual/clips/e07_receipt_solo{n:02}.json';write(root/u['remoteDeskPartner'],c)
 write(root/'art/units/E07.json',book)
if __name__=='__main__':create(*sys.argv[1:3],sys.argv[3:])
