"""E06.S02 B2, a loose painted stop and an unadvanced relief cart.
New shots inherit the same people/seat-granted surroundings. The wait cut is
reframed at the actual location, with all planted feet, palms and cloth continuous.
"""
from pathlib import Path
from copy import deepcopy
from math import hypot,sin
import json
from e04_reels import at
from e04_balance import vector,bake
from e06_relief_mark import ROLL
from e06_wait_props import append
from merge_unit import write as merge
ROOT=Path(__file__).resolve().parents[2];V='assets/visual/'
MOBILE=('shelter_folded_platform','board_axle_f','board_axle_r','wash_mark','holder_pencil')
def load(root,p):return json.loads((root/p).read_bytes())
def write(root,p,d):(root/p).write_text(json.dumps(d,separators=(',',':'),allow_nan=False)+'\n')
def profile(t):return at(ROLL,t)[0]
def slow(t):return at([(0,0),(6,0),(10,.13),(15,.41),(18,.61),(22,.61)],t)[0]
def points(rows,dy):return [[t,x,round(y-dy(t),6),*v] for t,x,y,*v in rows]
def new_props(p,wait):
 t0=16 if wait else 22
 # Local origin is the tire at x=.91, y=3.622. Small retreat reveals a
 # growing strip of wet paving between the tread and the chipped old paint.
 xx=.91;yy=3.622;tt=[(0,.217),(t0,.217)] if wait else [(0,.142),(4,.142),(6.1,.153),(9.5,.205),(11.3,.215),(13,.217),(22,.217)]
 p['relief_worn_chock']={'transform':[[t,xx,yy+d,0,0,0,-5,1] for t,d in tt]}
 p['relief_frame_dab']={'transform':[[0,.735,3.205,.3005,0,0,9,1],[t0,.735,3.205,.3005,0,0,9,1]]}
 p['relief_sleeve_dab']={'worn':{'actor':'anton','bone':'lowerarm_r'},'visible':[[0,1],[t0,1]]}
def middle(src,tag):
 c=deepcopy(src);a=c['actors'];p=c['props'];duration=22
 for n in MOBILE:p[n]['transform']=[p[n]['transform'][0],[22,*p[n]['transform'][0][1:]]]
 for name,slope in [('anton',profile),('porterb',slow)]:
  actor=a[name];orig=deepcopy(actor);track=orig['root'];times=sorted({r[0]for r in track}|{r[0]for r in ROLL}|{6,10,15,18,22})
  actor['root']=[[t,x,round(y-slope(t),6),yaw]for t in times for x,y,yaw in [vector(track,t)]]
  old=actor.pop('feet');bake(actor,22,{s:tuple(v[0][1:]) for s,v in old.items()})
  for h in actor.get('hands',{}).values():h['keys']=points(h['keys'],slope)
 # The existing subtle breathing remains. Once the stop slips the right hand
 # stays on the steel grip, the head follows it, and no wheel advances.
 an=a['anton'];neck=an['neck'];an['neck']=[neck[0],[3.3,17,-6,2],[6.4,23,11,0],[9.1,14,15,-4],[12.5,20,7,-2],[15.2,15,-8,-1],[18.6,8,7,0],neck[-1]]
 new_props(p,False)
 root=a['denis' if tag=='d' else 'vera']['root'];start=src['camera'][0]
 aim=([(0,*start[4:]),(2.4,1.22,3.80,1.25,32),(4.5,.91,3.76,.22,29),(6.6,.91,3.80,.105,28),(10,.91,3.82,.105,30),(12.3,.87,3.02,.841,30),(16.4,.74,2.69,1.18,30),(19.8,.87,3.00,.84,30),(22,.81,2.88,1.03,32)] if tag=='d' else
      [(0,*start[4:]),(2.5,1.23,3.79,1.30,32),(5.4,1.25,3.07,1.05,29),(7.7,.77,3.17,.302,27),(10,.84,3.13,.37,28),(13.5,.89,2.99,.85,31),(16,.78,2.75,1.20,31),(19.6,.70,5.08,1.46,32),(22,.81,2.91,1.09,31)])
 camera=[]
 for t in sorted({i/4 for i in range(89)}|{k[0]for k in aim}):
  if t==0:camera.append(start);continue
  x,y,_=vector(root,t);u,v,h,f=at(aim,t);dist=max(.01,hypot(u-x,v-y));z=(1.552 if tag=='d' else 1.515)+.009*sin((t+18)*1.72)
  camera.append([t,x+.19*(u-x)/dist,y+.19*(v-y)/dist,z,u,v,h,f])
 # The camera refit serializes to eight decimals. Share the authored cut
 # precision with waiting() rather than independently rounding the next shot.
 camera[-1]=[camera[-1][0],*[round(v,8) for v in camera[-1][1:]]]
 c['camera']=camera;return c
def waiting(src,mid):
 c=deepcopy(src);a=c['actors'];p=c['props'];end=16;delta=lambda t:.61
 for n in MOBILE:
  entry=mid['props'][n]['transform'][-1][1:];p[n]['transform']=[[0,*entry],[end,*entry]]
 for name in ('anton','porterb'):
  actor=a[name];actor['root']=points(actor['root'],delta);actor['feet']={s:[[0,*v[-1][1:]],[end,*v[-1][1:]]]for s,v in mid['actors'][name]['feet'].items()}
  for h in actor['hands'].values():h['keys']=points(h['keys'],delta)
 for n in ('relief_route_plate','relief_wet_sling'):p.setdefault(n,{})['transform']=[[0,0,-.61,0,0,0,0,1],[end,0,-.61,0,0,0,0,1]]
 p['relief_ripple']['transform']=points(p['relief_ripple']['transform'],delta);new_props(p,True)
 c['camera']=[[t,x,y,z,u,round(v-.61,6),h,f] for t,x,y,z,u,v,h,f in c['camera']]
 c['camera'][0]=[0,*mid['camera'][-1][1:]];return c
def create(root=ROOT,source_root=None):
 root=Path(root);source_root=Path(source_root or root);cat=load(source_root,'art/units/E06.json')['shots'];inc={}
 for n,tag in enumerate('dv'):
  before=cat['E06.S02.P%02d'%(5+n)];after=cat['E06.S02.P%02d'%(9+n)];original=load(source_root,before['clip']);fixed=middle(original,tag);tail=waiting(load(source_root,after['clip']),fixed)
  for pre,model in [(before,'e06_held_'+tag),(after,'e06_wait_fixed_'+tag)]:append(source_root/pre['dressing']['model'],root/(V+model+'.glb'))
  path=V+'clips/ce06s02p%02d.json'%(7+n);write(root,path,fixed);write(root,V+'clips/e06_wait_fixed_'+tag+'.json',tail)
  head={k:v for k,v in before.items() if k not in ('clip','dressing')};inc['E06.S02.P%02d'%(7+n)]=dict(head,dressing={'model':V+'e06_held_'+tag+'.glb'},variantOnly=True,performances={'B2':{'clip':path}})
  inc['E06.S02.P%02d'%(9+n)]=dict(after,stationaryPlatform=True)
 merge(root,'E06',dict(schema=1,shots=inc),inc,replace=True)
if __name__=='__main__':
 import sys
 create(*sys.argv[1:])
