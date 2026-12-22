"""One entrance only: move the left planting mark outside the solid plinth.
Offset during a swing, never during a planted hold. Finish at original pickup marks.
Both original lenses use the exact same actor/props and existing source clock.
"""
from pathlib import Path
import json,math
from e04_reels import at
ROOT=Path(__file__).resolve().parents[2]
def shift(a):
 # Old facing and step heights stay exact. Carry the torso around the same corner.
 assert a['root'][1][:3]==[2.1,-1.28,.01]
 a['root'][1][1:3]=[-1.49,-.105]
 for side,marks in {
   'l':[(0,0,0),(1.066667,0,0),(1.5,-.285,-.058),(2.566667,-.285,-.058),(3,0,0)],
   'r':[(0,0,0),(.6,0,0),(1.033333,-.12,-.025),(1.533333,-.12,-.025),(1.966667,-.145,-.053),(3.033333,-.145,-.053),(3.466667,0,0)]
 }.items():
  for row in a['feet'][side]:
   x,y=at(marks,row[0]);
   if side=='l' and 2.566667<row[0]<3:y-=.095*math.sin(math.pi*(row[0]-2.566667)/.433333)**2
   row[1]=round(row[1]+x,6);row[2]=round(row[2]+y,6)
def apply(root=ROOT):
 for n in [5,6]:
  p=Path(root)/f'assets/visual/clips/ce02s02p0{n}.json';c=json.loads(p.read_bytes());a=c['actors']['asya']
  if a['root'][1][1]==-1.49:continue
  shift(a);p.write_text(json.dumps(c,ensure_ascii=False,separators=(',',':'))+'\n')
if __name__=='__main__':apply()
