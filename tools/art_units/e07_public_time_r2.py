"""E07.S03.R2 only, 0–23s: existing station stays mounted and live.
Timur leaves his former place, talks to the existing staff member in the open
corridor, then takes the exact outgoing marks needed by the shared following cut.
No surfaces, voices, branch rules or off-camera private data are authored here.
"""
from pathlib import Path
from copy import deepcopy
from math import hypot,sin,pi
from e02_street_reels import load,rig,write
from e04_balance import bake
from merge_unit import write as merge

ROOT=Path(__file__).resolve().parents[2]
V='assets/visual/'
D=23
PATH={
 'timur':[(2.15,-2.36,9.54,163),(4.62,-2.56,9.37,-54),(6.72,-2.81,8.94,-42),(8.58,-3.12,8.59,-74),(9.72,-3.14,8.58,-84),(12.48,-3.15,8.57,-85),(15.40,-3.10,8.62,-83),(17.10,-2.84,8.85,59),(18.44,-2.47,9.15,126),(20.12,-2.01,9.62,119),(21.35,-1.97,9.73,125)],
 'worker':[(1.20,-3.25,10.13,-151),(3.8,-3.36,10.25,-151),(7.5,-3.37,10.29,-157),(10.1,-3.35,10.24,-153),(12.6,-3.31,10.42,160),(15.5,-3.60,11.02,163),(18.4,-3.71,11.67,-168),(20.5,-3.73,11.96,-157),(21.49,-3.73,12.05,-153)],
}
NECK={
 'timur':[(1.8,5,8,1),(3.5,2,-13,1),(5.4,6,-6,-2),(7.5,6,6,0),(9.4,2,-5,1),(11.2,3,7,-1),(13.7,1,-9,0),(15.6,6,12,1),(17.2,5,-11,0),(20.8,3,1,1)],
 'worker':[(1.7,4,0,0),(4.3,1,-6,1),(6.7,6,9,0),(8.5,3,-7,0),(10.1,7,10,-1),(12.4,3,-3,1),(16.4,4,5,0),(20.7,3,2,0)],
 'lida':[(2.7,4,-10,0),(7.8,3,5,0),(9.1,1,8,1),(11.5,3,-4,-1),(14.6,5,4,0),(16.1,1,13,-1),(19.3,4,-7,1)],
}
def rnd(a):return [round(float(x),6) for x in a]
def point(seq,t,smooth=True):
 for a,b in zip(seq,seq[1:]):
  if t<=b[0]+1e-8:
   u=max(0,(t-a[0])/(b[0]-a[0]));q=u*u*(3-2*u) if smooth else u
   return [x+(y-x)*q for x,y in zip(a[1:],b[1:])]
 return seq[-1][1:]
def tile(x,y):return .06 if abs(abs(x)-2.72)<1.07 and 8.035<y<17.25 else 0
def view_end(table,x):return [x,*table[0 if x==0 else -1][1:]]

def changed(name,because,after):
 """New walking action, actual planted heels and identical entry/exit marks."""
 s=[0,*because['root'][0][1:]];e=[D,*after['root'][0][1:]]
 route=[s,*PATH[name],e]
 neck=[[0,*because['neck'][0][1:]],*NECK[name],[D,*after['neck'][0][1:]]]
 spine=[[0,*because['spine'][0][1:]],(5.5,2,1,-1),(9.7,5,-2,1),(13.6,3,0,-1),(18.3,5,0,0),(21,3,0,1),[D,*after['spine'][0][1:]]]
 drop=[[0,*because['drop'][0][1:]],(4.62,.06),(9.22,.06),(15.16,.06),(20.35,.06),[D,*after['drop'][0][1:]]]
 a=rig(route,neck,spine,drop)
 before_heel={k:tuple(v[0][1:]) for k,v in because['feet'].items()}
 bake(a,D,{k:(x,y,z-tile(x,y)) for k,(x,y,z) in before_heel.items()})
 for side,rows in a['feet'].items():
  for q in rows:q[3]=round(q[3]+tile(q[1],q[2]),6)
  rows[0]=[0,*before_heel[side]]
  # The last measured floor targets are inherited, not recomputed across the
  # shared edit. One final tiny settling step occurs before the camera leaves.
  dest=after['feet'][side][0][1:]
  start=21.55 if side=='l' else 22.15;stop=start+.43
  p=point(rows,start,smooth=False)
  if hypot(p[0]-dest[0],p[1]-dest[1])>.28:raise ValueError('end plant too distant to settle')
  hip=[q for q in rows if q[0]<start]
  for i in range(9):
   t=i/8;q=t*t*(3-2*t)
   swing=min(.035,.18*hypot(p[0]-dest[0],p[1]-dest[1]))*sin(pi*t)**1.35
   xyz=[x+(y-x)*q for x,y in zip(p,dest)];xyz[2]+=swing
   hip.append(rnd([start+(stop-start)*t,*xyz]))
  a['feet'][side]=hip+[[D,*dest]]
 # R1 right arm turns the station off and left lifts it. Neither appears here.
 # Both hands are ordinary procedural locomotion, with no scheduled station grab.
 return a

def r2_performance(incoming,following):
 a=deepcopy(incoming['actors']);p=deepcopy(incoming['props'])
 for k in PATH:a[k]=changed(k,incoming['actors'][k],following['actors'][k])
 n=a['lida']['neck']
 a['lida']['neck']=[[0,*n[0][1:]],*NECK['lida'],[D,*following['actors']['lida']['neck'][0][1:]]]
 for name in ('f7_portable_monitor','f7_power_led'):
  x=incoming['props'][name]['transform'][0][1:]
  p[name]={'transform':[[0,*x],[D,*x]],'visible':[[0,1],[D,1]]}
 return a,p

FOCUS={
 'denis':[(.65,-3.48,10.51,1.31,29),(1.72,-3.52,10.44,1.409,34),(3.33,-3.51,10.44,1.417,33),(4.48,-3.51,10.46,1.419,32),(5.62,-2.72,9.31,1.47,28),(7.09,-2.87,9.08,1.46,29),(9.63,-3.14,8.59,1.48,33),(11.4,-3.37,8.55,1.48,34),(13.75,-3.35,8.57,1.43,29),(15.4,-2.41,12.64,1.13,27)],
 'vera':[(.78,4.52,12.06,1.35,28),(2.53,4.50,12.09,1.39,29),(4.4,-3.52,10.5,1.44,29),(6.29,-2.70,9.30,1.38,29),(7.89,-3.01,8.83,1.41,31),(10.13,-3.32,8.54,1.46,33),(12.1,-3.17,8.55,1.47,33),(14.32,-3.18,8.62,1.42,31),(15.44,-2.30,12.72,1.11,29)],
}
def camera(role,old,next_):
 rows=old['camera'];seed=rows[0];fore=next_['camera'][0]
 focus=[[0,*seed[4:]],*FOCUS[role],[16.65,*point(rows,16.65)[3:]]]
 lookup=sorted({q[0] for q in rows}|{q[0] for q in focus}|{i/4 for i in range(93)})
 out=[]
 for t in lookup:
  eye=point(rows,t)[:3];aim=point(focus,t) if t<=16.65 else point(rows,t)[3:]
  out.append(rnd([t,*eye,*aim]))
 # P05/P06 use those exact optical records and look toward the cases, not the
 # active station left operating at the other end of the gallery.
 out[0]=[0,*seed[1:]];out[-1]=[D,*fore[1:]]
 return out

def create(root=ROOT, source=None):
 root=Path(root);source=Path(source or root);u=load(source/'art/units/E07.json')['shots'];out={}
 for i,role in enumerate(('denis','vera')):
  origin=u[f'E07.S03.P0{i+1}'];next_g=u[f'E07.S03.P0{i+5}']
  src=load(source/origin['clip']);after=load(source/next_g['clip'])
  assert src['duration']==23 and after['duration']==16
  a,p=r2_performance(src,after)
  n=i+3;clip=V+f'clips/ce07s03p{n:02}.json'
  write(root/clip,dict(version=1,clock='shot',baked=True,duration=D,camera=camera(role,src,after),actors=a,props=p))
  assert not origin.get('portraits') and not origin.get('card')
  out[f'E07.S03.P{n:02}']={**origin,'clip':clip}
 merge(root,'E07',{'schema':1,'shots':out},out)
 return out
if __name__=='__main__':
 import sys
 create(*sys.argv[1:])
