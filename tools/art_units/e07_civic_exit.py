"""E07.S02 both 17–35 and 35–54 role takes, continue the real established civil unit.
Brief editorial cuts to the common cabin detail and facade, not network/camera events."""
import math
from pathlib import Path
from e02_street_reels import load,rig,tr
from e04_balance import bake
from e07_civic_link import ROOT,V,BOARD
from e07_civic_auto import WHEELS,SEAT
from e07_civic_take import att,car_tracks,common_cabin,curve,cut_frame,pair,rn,set_props,way
T=[i/8 for i in range(145)]
CAR=[(0,.42,.84,0),(.62,.42,.84,0),(2.8,.41,1.58,0),(5.4,.42,3.54,0),(8.2,.43,5.74,0),(11.3,.42,7.02,0),(13.5,.42,7.58,0),(15.4,.42,7.70,0),(18,.42,7.70,0)]
MID={
'denis':[(1.2,-1.69,.75,171),(3.3,-1.74,2.38,179),(5.8,-1.74,3.92,-168),(8.8,-1.68,5.77,166),(11.5,-1.92,6.83,155),(14.6,-2.36,7.62,165),(17,-2.48,8.35,162),(18,-2.48,8.35,156)],
'vera':[(1.5,2.53,2.38,-161),(3.7,2.67,3.74,-154),(6.8,2.52,5.78,176),(10.2,2.43,7.15,-164),(12.4,2.54,7.72,-169),(15.3,2.72,8.46,161),(18,2.72,8.46,162)],
'timur':[(1.0,1.00,4.27,-178),(3.15,.96,5.54,178),(4.1,.90,6.13,160),(5.2,-.25,6.85,-96),(6.25,-1.42,7.34,-108),(7.7,-1.74,7.41,-96),(9.5,-1.94,7.41,-96),(11.6,-2.30,7.43,127),(14.1,-2.27,7.56,101),(18,-2.29,7.56,102)],
'lida':[(1.0,-2.72,.76,176),(3.4,-2.70,2.04,-180),(6.2,-2.74,3.74,170),(9.1,-2.87,5.65,167),(12.5,-3.02,6.73,173),(16.4,-3.10,7.68,174),(18,-3.09,7.69,179)],
'asya':[(1.5,3.13,2.85,176),(4.15,3.36,4.44,-175),(6.2,3.32,5.59,-166),(9.1,3.14,6.93,170),(12.2,3.14,7.8,174),(15.4,3.03,8.29,177),(18,3.06,8.31,-158)]}
END={
'denis':[(.90,-2.54,8.57,158),(3.4,-2.67,9.37,164),(6.6,-2.63,10.38,170),(8.2,-2.63,10.38,170),(19,-2.63,10.38,170)],
'vera':[(1.12,2.65,8.79,155),(4.7,2.72,9.84,-172),(6.9,2.60,10.42,-150),(9.2,2.60,10.42,-150),(19,2.60,10.42,-150)],
'timur':[(1.3,-2.31,7.89,-164),(3.0,-2.29,8.63,167),(6.9,-2.37,9.53,165),(19,-2.37,9.53,165)],
'lida':[(2.4,-3.11,8.04,173),(4.6,-3.12,8.44,170),(19,-3.12,8.44,170)],
'asya':[(2.,2.94,8.60,-169),(4.1,2.93,9.28,-158),(6.6,2.80,9.59,-155),(19,2.80,9.59,-155)]}
def foot_height(y):return 0 if y<7.88 else .06*min(1,(y-7.88)/.34)
def after(prior,paths,duration,car,offset):
 p=prior['actors'];a={};q={}
 for j,(n,keys) in enumerate(paths.items()):
  orig=p[n];O=lambda k,c:orig.get(k,[[0,*c]])[-1][1:]
  roots=[(0,*O('root',[0,0,0])),*keys]
  def style(name,k):
   base=O(name,k);return [(0,*base),(2.85,4,6-j,.5),(6.85,7,10-j*3,1),(9.7,4,-8+j,-.5),(13.2,7,9-j,1),(16.8,3,-4+j,-1),(duration,2,j-3,0)]
  b=rig(roots,style('neck',[0,0,0]),style('spine',[0,0,0]));f={k:tuple(v[-1][1:]) for k,v in orig['feet'].items()}
  f={k:(x,y,z-foot_height(y)) for k,(x,y,z) in f.items()};bake(b,duration,f)
  for track in b['feet'].values():
   for row in track:row[3]=round(row[3]+foot_height(row[2]),5)
  b['elevation']=[rn([t,foot_height(way(roots,t)[1])]) for t in (i/8 for i in range(duration*8+1))]
  # Existing final hand key at 17s is already relaxed; keep zero-weight continuity
  # even though its prop remains stationed on the bench.
  a[n]=b
 times=sorted({i/8 for i in range(duration*8+1)}|{v[0] for v in car});car_tracks(q,times,car)
 driver=p['gleb'];root=[];f={k:[] for k in ('l','r')};h={k:[] for k in f}
 for t in times:
  x,y,yaw=way(car,t);root.append(rn([t,x+SEAT[0],y+SEAT[1],180]))
  for k,sg in [('l',-1),('r',1)]:
   f[k].append(rn([t,x+SEAT[0]+sg*.118,y+.515,.427]));h[k].append(rn([t,x+SEAT[0]+sg*.111,y+.718,.995,1]))
 d=rig(root,[(0,*driver['neck'][-1][1:]),(3.2,3,4,0),(7.3,4,-5,0),(11.5,7,11,0),(14.89,6,-13,1),(duration,3,-9,0)],[(0,*driver['spine'][-1][1:]),(duration,1,0,0)],[(0,-.573),(duration,-.573)])
 d['feet']=f
 for k in f:att(d,k,h[k],[[0,.54],[duration,.54]])
 a['gleb']=d
 # Continue original rigid rims with the actual prior rotation; do not zero the tread at a camera cut.
 for name in ('fl','fr','rl','rr'):
  k='civic_wheel_'+name;o=prior['props'][k]['transform'][-1][4]
  for row in q[k]['transform']:row[4]=round(row[4]+o,5)
 # Stays in the original place, never moves with the car or teleports after a choice.
 for k in ('civic_bench_photo','civic_card','civic_card_note','civic_wet_seal'):
  v=prior['props'][k]['transform'][-1][1:];q[k]={'transform':[[0,*v],[duration,*v]]}
 common_cabin(q,times,car)
 set_props(q,'civic_direction',[(0,BOARD[0],BOARD[1],BOARD[2],0,0,-23),(duration,BOARD[0],BOARD[1],BOARD[2],0,0,-23)])
 set_props(q,'civic_house_number',[(0,4.351,10.718,1.372,0,0,90),(duration,4.351,10.718,1.372,0,0,90)])
 set_props(q,'civic_wet_tile',[(0,2.74,10.01,.066),(duration,2.74,10.01,.066)])
 return a,q
def mid_lens(k,prev):
 st=prev['camera'][-1];times={i/4 for i in range(73)}
 if k=='d':
  # Two intentional cuts in the same take: short quiet dashboard insert, then back outside with Timur.
  eye=[(0,*st[1:4]),(2.4,-1.58,1.94,1.54),(3.599,-1.59,2.53,1.54),
       (3.600,.800,0,1.284),(5.499,.792,0,1.293),
       (5.5,-1.55,3.90,1.56),(8.1,-1.52,5.36,1.6),(10.7,-1.77,6.67,1.60),(13.3,-2.08,7.35,1.633),(15.5,-2.24,7.91,1.624),(18,-2.386,8.51,1.633)]
  aim=[(0,*st[4:]),(2.4,.42,3.82,1.,30),(3.599,.41,4.25,.84,29),(3.6,.68,0,1.166,28),(5.499,.68,0,1.164,30),(5.5,.50,6.55,1.03,29),(8.15,.42,7.70,1.05,27),(10.7,-.34,7.71,1.23,31),(13.45,.42,9.6,1.15,35),(16,-1.64,8.41,1.24,29),(18,-1.61,9.64,1.30,27)]
 else:
  eye=[(0,*st[1:4]),(2.2,2.53,2.70,1.60),(4.3,2.55,3.91,1.60),(6.9,2.49,5.77,1.575),(9.61,2.34,7.13,1.65),(13.1,2.54,7.93,1.65),(16.5,2.59,8.28,1.724),(18,2.655,8.42,1.715)]
  aim=[(0,*st[4:]),(2.42,.51,4.48,1.,26),(5.2,.63,6.55,.89,29),(7.3,2.57,10.39,1.10,32),(9.7,4.351,10.718,1.372,41),(12.5,4.351,10.718,1.372,48),(14.4,3.40,9.89,1.38,31),(16,.64,8.56,.90,28),(18,2.90,9.79,1.27,28)]
 seq=[]
 for t in sorted(times|{a[0] for a in eye+aim}):
  row=cut_frame(t,eye,aim)
  if k=='d' and 3.6<=t<=5.499:
   y=way(CAR,t)[1];row[2]=round(y-.10,5);row[5]=round(y+.770,5)
  seq.append(row)
 return seq
def end_lens(k,prev):
 st=prev['camera'][-1];times={i/4 for i in range(77)}
 if k=='d':
  eye=[(0,*st[1:4]),(2.68,-2.64,9.10,1.708),(5.6,-2.58,10.22,1.694),(8,-2.53,10.385,1.71),(13,-2.62,10.45,1.697),(19,-2.63,10.51,1.698)]
  aim=[(0,*st[4:]),(2.81,-2.61,11.65,1.43,25),(5.25,-2.73,13.3,1.20,24),(7.98,-2.38,9.56,1.414,34),(11.7,-2.56,12.58,1.29,26),(15.8,-2.57,11.65,1.39,27),(19,-2.73,12.40,1.50,27)]
 else:
  eye=[(0,*st[1:4]),(2.68,2.64,9.17,1.70),(5.3,2.65,9.89,1.71),(7.46,2.61,10.40,1.707),(9.95,2.65,10.54,1.713),(13.75,2.67,10.51,1.711),(19,2.67,10.55,1.713)]
  aim=[(0,*st[4:]),(2.81,2.74,10.01,.070,29),(5.22,2.72,11.37,1.03,28),(7.8,2.78,9.61,1.29,29),(10.45,2.80,9.55,1.43,37),(14.13,2.70,10.02,.067,31),(16.38,2.77,11.61,1.31,29),(19,2.78,12.07,1.41,28)]
 return [cut_frame(t,eye,aim) for t in sorted(times|{a[0] for a in eye+aim})]
def create(root=ROOT):
 root=Path(root);clip=lambda q:load(root/(V+'clips/ce07s02p'+q+'.json'))
 p1,p2=(clip(n) for n in ('01','02'));a,p=after(p1,MID,18,CAR,17);pair(root,a,p,[('d','05',mid_lens('d',p1)),('v','06',mid_lens('v',p2))])
 p5,p6=(clip(n) for n in ('05','06'));a,p=after(p5,END,19,[(0,*CAR[-1][1:]),(19,*CAR[-1][1:])],35)
 pair(root,a,p,[('d','07',end_lens('d',p5)),('v','08',end_lens('v',p6))])
if __name__=='__main__':
 import sys
 create(*sys.argv[1:])
