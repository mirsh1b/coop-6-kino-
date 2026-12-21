"""A physically carried secondary camera, E07.S02.P90, 17–54s.
The entire ensemble, props and vehicle use the published shared field master;
only the lens belongs to the walking observer. No private branch caption.
"""
from pathlib import Path
from copy import deepcopy
from math import hypot,sin
import sys
from e02_street_reels import ROOT,load,write
from e07_civic_take import curve,rn
from merge_unit import write as merge
V='assets/visual/'
def exact_sparsify(rows,channel):
 # Beyond the engine's 192-key limit, remove only samples on constant spans.
 # Hold endpoints and every single changing material/rig sample remain intact.
 i=1;rows=[*rows]
 while i<len(rows)-1:
  if rows[i-1][1:]==rows[i][1:]==rows[i+1][1:]:rows.pop(i)
  else:i+=1
 if len(rows)>192:
  # Only two baked, linearly sampled feet exceed the native track limit.
  # RDP measures vector error against every original key of each replacement
  # segment; Euclidean error between keys cannot exceed the endpoint bound.
  if '/feet/' not in channel:raise ValueError(f'{len(rows)} keys in {channel}')
  def part(lo,hi):
   a,b=rows[lo],rows[hi];worst=0;peak=lo
   for j in range(lo+1,hi):
    q=rows[j];f=(q[0]-a[0])/(b[0]-a[0]);e=sum((x-((1-f)*y+f*z))**2 for x,y,z in zip(q[1:],a[1:],b[1:]))**.5
    if e>worst:worst=e;peak=j
   return part(lo,peak)+part(peak,hi) if worst>.007 else [a]
  rows=part(0,len(rows)-1)+[rows[-1]]
  if len(rows)>192:raise ValueError(f'{len(rows)} keys in {channel}')
 return rows
def join(a,b,offset,channel=''):
 if isinstance(a,dict):
  assert a.keys()==b.keys(),('channels differ',a.keys()^b.keys());return {k:join(v,b[k],offset,channel+'/'+k) for k,v in a.items()}
 if not isinstance(a,list) or not a or not isinstance(a[0],list):
  assert a==b;return a
 assert a[-1][1:]==b[0][1:],('physical seam',a[-1],b[0]);rows=[*a,*[[round(k[0]+offset,6),*k[1:]] for k in b[1:]]]
 return exact_sparsify(rows,channel) if len(rows)>192 else rows
def bodylens(owner,body,aim):
 root=body['root'];elev=body.get('elevation',[[0,0],[root[-1][0],0]])
 T=sorted({*[r[0] for r in root+aim],*[i/4 for i in range(int(root[-1][0]*4)+1)]});camera=[]
 for t in T:
  x,y,_=curve(root,t);ax,ay,z,l=curve(aim,t);dx=ax-x;dy=ay-y;d=max(.00001,hypot(dx,dy));r=.257 if owner=='timur' else .241
  eye=(1.552 if owner=='timur' else 1.521)+curve(elev,t)[0]+.005*sin(t*2.7)
  camera.append(rn([t,x+r*dx/d,y+r*dy/d,eye,ax,ay,z,l]))
 return camera
def aims():
 return [(0,1.88,3.56,1.16,25),(1.60,.14,2.4,1.22,29),(3.25,.25,3.13,1.23,30),(4.65,.31,4.14,1.18,26),(6.1,-.28,5.50,1.25,28),(8.35,-.67,6.43,1.20,33),(10.7,-.64,7.36,1.18,32),(13.75,-.64,8.20,1.18,29),(16.4,2.55,10.4,1.10,30),(18.,2.55,10.4,1.10,31),(19.62,4.351,10.718,1.372,38),(22.46,4.351,10.718,1.372,40),(24.0,2.64,10.37,1.35,29),(26.42,2.60,10.42,1.47,30),(29.05,2.60,10.42,1.47,32),(31.2,.03,8.05,1.25,28),(33.75,-.64,8.415,1.172,28),(36.1,-.64,8.415,1.172,32),(37,-.64,8.415,1.172,31)]
def create(root=ROOT,source=None):
 root=Path(root);src=Path(source or root);book=load(src/'art/units/E07.json')['shots'];left=book['E07.S02.P05'];right=book['E07.S02.P07']
 a=load(src/left['clip']);b=load(src/right['clip']);assert a['duration']==18 and b['duration']==19
 actors=join(a['actors'],b['actors'],18);props=join(a['props'],b['props'],18)
 cam=bodylens('timur',actors['timur'],aims());f=V+'clips/e07_civic_observer37.json';write(root/f,dict(version=1,clock='shot',baked=True,duration=37,camera=cam,actors=actors,props=props))
 key='E07.S02.P90';item={**deepcopy(left),'clip':f};merge(root,'E07',{'schema':1,'shots':{key:item}},[key])
if __name__=='__main__':create(*sys.argv[1:])
