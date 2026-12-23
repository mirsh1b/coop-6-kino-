"""One public cart performance, baked into each authorized private view.

The palm-bone midpoint is inside the skin; a real palm/finger wrap needs an
outboard offset and an opposing thumb. Coordinates and offsets are Blender
metres, joint rotations are local degrees. Preserve the previous unheld pose.
"""
from pathlib import Path
import json
from e03_court_model import ROOT,js
V=Path('assets/visual/clips');SIDE=(.0456,.0527,-.0079);G=.5893
FINGERS={'thumb_01':[11,16,14],'thumb_02':[18,-4,0],'index_01':[23,-5,24],'middle_01':[23,-5,24],'ring_01':[12,31,-10],'pinky_01':[12,31,-10]}
ARRIVE=[f'ce06s02p{i:02}'for i in range(5,9)]+['e06_wait_observer','e06_wait_fixed_t']
HOLD=['ce06s02p09','ce06s02p10','e06_wait_fixed_d','e06_wait_fixed_v']
LEAVE=['ce06s03p01','ce06s03p02']+[f'e06_s03_p{i:02}_company'for i in range(3,7)]
def smooth(x):x=max(0,min(1,x));return x*x*(3-2*x)
def fade(row,t):
 if row[0][0]>=t:return row[0][1]
 for (a,x),(b,y)in zip(row,row[1:]):
  if t<=b:return x+(y-x)*(t-a)/(b-a)
 return row[-1][1]
def bake(path,kind):
 c=json.loads(path.read_bytes());h=c['actors']['anton']['hands']['r'];assert h.get('pad')=='palm_locked';d=c['duration'];
 if h.get('digitPose',{}).get('joints')==FINGERS:return False
 assert not h.get('digitPose'),'will not overwrite another hand performance';g0=h['grip'];mark=[]
 for k in h['keys']:
  t=k[0];active=1
  if kind=='leave':active=(1-smooth((t-(1.3 if '_company' in path.name else 0))/(2.25 if '_company' in path.name else 1.65)))
  if kind=='arrive':
   arc=smooth((t-7.45)/(9.10-7.45))*(1-smooth((t-9.10)/(.65)))
   k[1]=round(k[1]+.23*arc,6);k[3]=round(k[3]+.04*arc,6)
  for i,q in enumerate(SIDE):k[i+1]=round(k[i+1]+q*active,6)
  if kind=='leave':mark.append([t,round(active,6)])
 if kind=='arrive':mark=[[0,0],[7.65,0],[9.55,1],[d,1]];h['grip']=[[0,g0[0][1]],[7.65,g0[0][1]],[9.55,G],[d,G]]
 if kind=='hold':mark=[[0,1],[d,1]];h['grip']=[[0,G],[d,G]]
 if kind=='leave':
  # The first camera already sees the same gripped handle. Return to this cut's
  # existing independent keyframes as soon as the hand leaves the cart.
  times=sorted({x[0]for x in mark}|{x[0]for x in g0});h['grip']=[[t,round(fade(g0,t)*(1-fade(mark,t))+G*fade(mark,t),6)]for t in times];mark=[x for i,x in enumerate(mark) if not(0<i<len(mark)-1 and mark[i-1][1]==x[1]==mark[i+1][1])]
 h['digitPose']={'joints':FINGERS,'weight':mark};path.write_bytes(js(c)+b'\n');return True

def create(root=ROOT):
 return sum(bake(Path(root)/V/(name+'.json'),kind)for kind,files in [('arrive',ARRIVE),('hold',HOLD),('leave',LEAVE)] for name in files)
if __name__=='__main__':print('updated clips:',create())
