"""Reblock the two tracking lenses around moving heads, retaining the action's
eye-line, focal track, role separation and all timing. Ease back to the original
lens during the first two seconds of the following move, preserving each cut."""
import json,math
from pathlib import Path
V=Path('assets/visual/clips')
SHIFTS={'d':(.35,-.75,.32),'v':(-.15,-.85,.32)}
def cubic(t):
 t=min(1.,max(0.,t));return t*t*(3-2*t)
def patch(root):
 total=0
 for n in range(1,9):
  role='d'if n%2 else 'v'; f=Path(root)/V/f'ce06s02p{n:02d}.json';d=json.loads(f.read_bytes());cam=d['camera']
  # Authoring inputs are shared by both role outcomes. On subsequent runs this
  # first physically authored eye height distinguishes old and reblocked decks.
  if (n<=4 and max(x[3] for x in cam)>1.81) or (n>4 and cam[0][3]>1.8):continue
  for r in cam:
   original=r[1:4].copy()
   k=1 if n<=4 else 1-cubic(r[0]/2.55)
   for i,delta in enumerate(SHIFTS[role],1):r[i]=round(r[i]+k*delta,8)
   if n in (2,4):
    # Stay on the action side of the three planted canopies on entry, then
    # arc around the live seat's shoulder rather than crossing its face.
    t=r[0];p=cubic((t-4)/8);r[1]=round(r[1]+.09*(1-p)+.60*math.sin(math.pi*p),8);r[2]=round(r[2]+1.42*(1-p),8)
    r[3]=round(r[3]-.02*(1-p)+.21*cubic((t-1.6)/.55)*(1-cubic((t-3.1)/.55)),8)
   # The alternate seat crosses the helper at 13.625 s; lift above the crossing,
   # then return to the identical booked 18 s eye for the following shot.
   if n==3:r[3]=round(r[3]+.28*cubic((r[0]-7.5)/3.3)*(1-cubic((r[0]-15.1)/2.4)),8)
   if n<=4 and r[0]<1.8:
    # Preserve the LAST exact E06.S01 eye and lens. A side step outside the
    # owner's head opens only over the first 1.8s, no teleport at the cut.
    t=cubic(r[0]/1.8)
    r[1:4]=original if t==0 else [round(old+(new-old)*t+(.45*math.sin(math.pi*t) if j==0 else 0),8) for j,(old,new) in enumerate(zip(original,r[1:4]))]
  f.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n');total+=1
 return total
if __name__=='__main__':print(patch(Path(__file__).resolve().parents[2]))
