"""E10.S02 0–14 s: an actual civic key exchange, with wet and dry boxes tracked independently.
Build only the legal reinforced cut. No assignment here for the other deployments.
"""
from pathlib import Path
from math import sin,cos,pi,hypot
from e02_street_reels import load,write,rig,hand,tr
from e04_balance import bake
from e04_reels import at
from e06_relief_transfer import prop_start
from e10_competition_hall import tools,V,ROOT
from e07_key_return import combine_static
from merge_unit import write as merge
D,VV='denis','vera'
MARKS={'major':[(0,.06,3.54,16),(2.3,.74,3.09,53),(4.1,1.86,2.88,64),(5.5,2.08,2.70,71),(8.2,2.08,2.70,71),(9.8,1.66,3.02,16),(12.48,.47,3.54,-73),(14,-.12,3.67,-102)],
'reserve_lead':[(0,5.03,4.27,-89),(2.25,4.15,3.81,-77),(4.4,3.15,3.0,-52),(5.6,2.83,2.64,-72),(8.0,2.83,2.64,-72),(9,2.71,2.31,-34),(10.1,2.065,1.96,-6),(11.5,2.105,2.01,-7),(13,2.385,2.21,-8),(14,2.49,2.27,-8)],
'denis':[(0,2.31,2.56,360),(1.6,1.98,2.96,33),(3.3,1.58,3.44,33),(5.8,1.49,3.55,36),(9,1.44,3.60,30),(11.5,1.49,3.67,69),(14,1.48,3.73,154)],
'vera':[(0,-1.36,2.20,-110),(2,-1.23,2.12,92),(4.3,-.17,2.28,92),(6.0,.41,2.56,86),(8,.42,2.60,87),(9.5,-.02,2.91,143),(11.48,-.78,3.37,150),(14,-1.13,3.69,157)]}
KEY=[(0,.15,3.25,1.08),(2.3,.91,2.80,1.10),(4.1,2.06,2.59,1.13),(5.5,2.36,2.60,1.175),(6.15,2.43,2.62,1.20),(6.8,2.45,2.63,1.194),(7.5,2.54,2.68,1.14),(8.20,2.69,2.69,.99),(8.64,2.71,2.64,.935)]
BOX=[(0,2.02,1.55,.907),(9.4,2.02,1.55,.907),(10.2,2.02,1.55,.907),(10.96,2.035,1.56,1.015),(11.56,2.06,1.62,1.022),(12.3,2.19,1.73,1.02),(13,2.34,1.84,1.022),(14,2.45,1.90,1.02)]
def state(o,s):return [0,*o[s][-1][1:]]
def lock(a,side,vals,rate):
 hand(a,side,vals,rate);a['hands'][side]['pad']='palm_locked'
def make_actor(old,track,d,k):
 start=state(old,'root');track=[start,*[list(t)for t in track if t[0]>0]]
 if track[-1][0]!=d:track.append([d,*track[-1][1:]])
 for i in range(1,len(track)):
  track[i][-1]=track[i-1][-1]+((track[i][-1]-track[i-1][-1]+180)%360-180)
 a=rig(track,[state(old,'neck'),[1.9,3,-7+k,0],[4.4,8,-11+k,1],[7.1,11,8-k,0],[11.3,3,11-k,-1],[d,4,-2+k,0]],[state(old,'spine'),[4.2,3,1,1],[7.4,7,-4,-1],[11.2,5,0,1],[d,4,0,0]],[state(old,'drop')if old.get('drop')else [0,0],[d,0]])
 bake(a,d,{s:v[-1][1:] for s,v in old['feet'].items()})
 for s,v in old['feet'].items():a['feet'][s][0]=[0,*v[-1][1:]]
 return a
def obj(path,base):
 m=tools();m.mat('u_brass','b79e65',.38,.58);m.mat('u_tab','527067',.84,.01)
 k='civic_hall_key'
 for i in range(16):
  a,b=i*pi/8,(i+1)*pi/8;m.tube(k,'u_brass',(.012*cos(a),0,.014*sin(a)),(.012*cos(b),0,.014*sin(b)),.003,7)
 m.tube(k,'u_brass',(.01,0,0),(.059,0,0),.004,8)
 for x,depth in [(.041,.009),(.049,.006),(.055,.011)]:m.box(k,'u_brass',(x,0,-depth/2),(.004,.006,depth))
 m.box(k,'u_tab',(-.015,.001,0),(.027,.005,.018));m.emit(path);combine_static(path,base)
def create(root=ROOT,attach=False):
 root=Path(root);ep=load(root/'art/units/E10.json')['shots'];units={}
 tlist=sorted({round(i/8,5)for i in range(113)}|{k[0]for k in KEY+BOX})
 for ix,seat in enumerate((D,VV)):
  src=ep[f'E10.S01.P{7+ix:02}'];pre=load(root/src['clip']);a={}
  for k,(r,o) in enumerate(pre['actors'].items()):a[r]=make_actor(o,MARKS.get(r,[]),14,k)
  base={n:prop_start(p)for n,p in pre['props'].items()};pp=[]
  for t in tlist:
   x,y,z=at(KEY,t);pp.append([t,x,y,z,0,0,-20+sin(t*.72)*5])
  base['civic_hall_key']=tr(*pp);base['civic_hall_key']['visible']=[[0,1],[8.49,1],[8.60,0],[14,0]]
  base['contest_active_box']=tr(*[(t,*at(BOX,t),0,0,0)for t in tlist])
  for r,s,delta,w in [('major','r',.003,[(0,1),(6.35,1),(6.9,0),(14,0)]),('reserve_lead','l',.027,[(0,0),(5.35,0),(6.08,1),(8.48,1),(8.95,0),(9.65,0),(10.14,1),(14,1)]),('reserve_lead','r',0,[(0,0),(9.65,0),(10.14,1),(14,1)])]:
   yy=[]
   for t in tlist:
    if r=='reserve_lead' and (s=='r' or t>=9):
     x,y,z=at(BOX,t);pos=(x+(.207 if s=='l'else-.207),y+.085,z+.15)
    else:
     x,y,z=at(KEY,t);pos=(x+delta,y,z)
    yy.append([t,*pos,at(w,t)[0]])
   lock(a[r],s,yy,[[0,.20],[5.3,.42],[6.9,.53],[8.9,.04],[10.45,.62],[14,.53]])
  cams=[
   [(0,*pre['camera'][-1][1:]),(1.7,1.75,3.26,1.64,.84,3.04,1.16,33),(3.8,1.57,3.59,1.63,1.78,2.85,1.32,34),(5.3,1.61,3.46,1.58,2.36,2.60,1.18,39),(7.3,1.65,3.45,1.55,2.45,2.62,1.18,40),(9.15,1.67,3.48,1.59,2.58,2.40,1.32,35),(11.65,1.59,3.58,1.59,2.20,1.75,1.14,37),(14,3.02,3.84,1.82,.06,6.409,2.16,35)],
   [(0,*pre['camera'][-1][1:]),(2.4,-.92,2.29,1.55,-2.95,2.14,1.28,32),(4.1,-.04,2.56,1.52,1.92,2.78,1.30,32),(6.0,.53,2.83,1.52,2.42,2.62,1.19,40),(7.4,.51,2.86,1.51,2.44,2.63,1.19,41),(9.75,-.10,3.02,1.57,.82,3.25,1.44,35),(11.5,-.69,3.40,1.56,2.08,1.67,1.06,35),(14,-1.10,3.75,1.55,.06,6.409,2.16,37)]][ix]
  # Authored cinematographic trajectories use linear actor/prop sampling. Camera splines are explicitly sampled for gentle starts.
  cam=[[t,*at(cams,t)] for t in sorted(set(tlist)|{c[0]for c in cams})]
  clip=V+f'clips/ce10s02p{ix+1:02}.json';write(root/clip,dict(version=1,clock='shot',baked=True,duration=14,camera=cam,actors=a,props=base))
  dr=V+'e10_key_'+seat[0]+'.glb';obj(root/dr,root/src['dressing']['model'])
  units[f'E10.S02.P{ix+1:02}']={**src,'dressing':{'model':dr},'clip':clip}
 if attach:merge(root,'E10',{'schema':1,'shots':units},units)
 return units
if __name__=='__main__':
 import sys
 create(attach='--attach'in sys.argv)
