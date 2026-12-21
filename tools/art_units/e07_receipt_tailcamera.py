"""E07.S04.P90: one 39s body camera at the rear of the return wagon.
Ordinary motion, not a held poster. The lens walks to the wing mirror, waits
for the last pedestrian to pass, then follows the marked public walkway.
"""
from pathlib import Path
import math,sys
from e02_street_reels import ROOT,MODELS,load,rig,write
from e04_balance import bake,simplify
from e07_civic_link import V,BOARD
from e07_civic_auto import MIRROR,SEAT
from e07_civic_take import att,car_tracks,common_cabin,curve,rn,set_props
from e07_civic_exit import foot_height
from merge_unit import write as merge
D=39; ID='E07.S04.P90'
CAR=[(0,.15,6.93,0),(2.3,.15,6.93,0),(5.4,.15,7.40,0),(7.35,.15,7.70,0),(22.55,.15,7.70,0),(26.3,.15,8.40,0),(30.75,.15,10.15,0),(34.7,.15,11.38,0),(37.2,.15,11.62,0),(D,.15,11.62,0)]
PATHS={
'asya':[(0,-1.37,4.52,174),(2.21,-1.46,4.88,178),(5.6,-1.51,6.39,-178),(8.44,-1.50,7.43,168),(10.58,-1.52,7.65,153),(14.6,-1.49,7.72,146),(17.65,-1.52,7.82,155),(20.3,-1.61,7.91,-166),(23.16,-1.85,8.10,-151),(26.4,-2.14,8.65,161),(30.5,-2.26,9.45,153),(34,-2.22,10.20,138),(37.37,-2.30,10.78,141),(39,-2.30,10.78,142)],
'adulta':[(0,-2.64,6.83,173),(4,-2.81,7.55,174),(9,-2.97,8.50,176),(13,-3.04,9.24,170),(18,-3.16,9.55,150),(23,-3.13,10.12,163),(29,-3.28,11.6,176),(34,-3.25,12.58,165),(39,-3.18,13.04,157)],
'adultb':[(0,2.52,8.05,172),(4.5,2.59,8.73,173),(8.6,2.62,9.39,163),(12.4,2.72,9.75,-119),(19.6,2.72,9.75,-98),(23.3,2.71,10.,152),(28.7,2.78,11.13,170),(34.4,2.89,12.49,165),(39,2.92,12.91,164)]}
def build():
 actors={};props={};T=sorted({0,D,*[round(n/4,3) for n in range(157)],*[r[0] for r in CAR]})
 for i,(r,roots) in enumerate(PATHS.items()):
  body=rig(roots,[(0,3,-4+i*8,1),(3.7,5,8-i*2,-1),(7.3,3,14-i*8,1),(10.6,12,16-i*5,2),(14.6,11,10-i,-1),(19.3,4,-18+i,1),(24.5,1,7+i,0),(31,6,13-i,1),(D,3,7-i,0)],[(0,2,i,0),(9.3,2,-2,1),(13.65,7,3,1),(18.68,2,1,0),(26,4,-2,-1),(D,2,0,0)])
  bake(body,D)
  # Only the elevated left/right pavements begin beyond the rail mouth; the
  # open centre lane at -1.5m has not risen to that pavement.
  def height(x,y):return foot_height(y)*max(0,min(1,(abs(x)-1.65)/.10))
  for rows in body['feet'].values():
   for k in rows:k[3]=round(k[3]+height(*k[1:3]),5)
  for side,tr in body['feet'].items():
   if len(tr)>192:body['feet'][side]=simplify(tr,.0065)
  body['elevation']=[rn([t,height(*curve(roots,t)[:2])]) for t in T]
  actors[r]=body
 # This driver is the civilian already present in the series; actual palms and
 # shoe references remain fixed inside the slowly moving cabin, never floating.
 driver=rig([rn((t,x+SEAT[0],y+SEAT[1],180)) for t in T for x,y,_ in [curve(CAR,t)]],[(0,2,-2,0),(5.62,4,8,-1),(10.6,5,-11,0),(17.55,4,-4,0),(23.14,6,8,1),(29.2,3,3,0),(39,4,0,0)],[(0,1,0,0),(D,1,0,0)],[(0,-.573),(D,-.573)])
 for s,sg in [('l',-1),('r',1)]:
  driver.setdefault('feet',{})[s]=[rn([t,x+SEAT[0]+sg*.118,y+.515,.427]) for t in T for x,y,_ in [curve(CAR,t)]]
  att(driver,s,[rn([t,x+SEAT[0]+sg*.111,y+.718,.995,1]) for t in T for x,y,_ in [curve(CAR,t)]],[[0,.54],[D,.54]])
 actors['gleb']=driver;car_tracks(props,T,CAR);common_cabin(props,T,CAR)
 for n,p in [('civic_direction',BOARD),('civic_house_number',(4.61,12.0,1.56)),('civic_wet_tile',(2.77,9.65,.066))]:
  set_props(props,n,[(0,*p,0,0,0),(D,*p,0,0,0)])
 # Camera direction travels from rear cargo and worker to the ACTUAL model's
 # driver-side glass. Finish inside the public entrance, not an empty skyline.
 aim=[(0,.13,5.08,.90,25),(2.26,.12,5.28,.97,26),(4.90,-.42,6.82,1.20,28),(7.42,-.899,8.413,1.173,36),(9.75,-.91,8.415,1.172,42),(12.5,-.91,8.415,1.172,45),(14.44,-.91,8.415,1.172,42),(16.64,2.72,9.75,1.47,27),(19.33,2.55,10.4,1.1,35),(22.46,2.55,10.4,1.10,33),(25.4,-.14,8.23,1.12,27),(27.3,-2.98,10.79,1.47,28),(30.5,-3.25,11.93,1.48,28),(33.7,-3.24,12.53,1.48,27),(36.62,.12,11.39,1.26,26),(39,.135,11.64,1.26,27)]
 camera=[]
 for t in sorted({*T,*[p[0] for p in aim]}):
  px,py,_=curve(PATHS['asya'],t);tx,ty,tz,l=curve(aim,t);dx,dy=tx-px,ty-py;norm=math.hypot(dx,dy);relief=.252
  crouch=curve([(0,0),(7.5,0),(10.52,.092),(14.4,.089),(16.7,0),(39,0)],t)[0]
  camera.append(rn([t,px+relief*dx/norm,py+relief*dy/norm,1.544+.058*max(0,min(1,(abs(px)-1.65)/.1))-.003*math.cos(t*2.7)-crouch,tx,ty,tz,l]))
 return dict(version=1,clock='shot',baked=True,duration=D,camera=camera,actors=actors,props=props)
def create(root=ROOT):
 root=Path(root);clip=build();p=V+'clips/e07_receipt_rear39.json';write(root/p,clip)
 item=dict(set='e07_civic_link',setup='measured',model=V+'e07_civic_link.glb',dressing={'model':V+'e07_civic_auto.glb'},cast=[{'role':r,'model':V+MODELS[r]+'.glb'} for r in clip['actors']],clip=p)
 merge(root,'E07',{'schema':1,'shots':{ID:item}},[ID])
if __name__=='__main__':create(*sys.argv[1:])
