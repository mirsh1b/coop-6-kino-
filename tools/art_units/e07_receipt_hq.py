"""E07.S04: the wounded lead watches the authorized subordinate's physical camera.
Never stage that lead at the scene. The shared wagon has the identical axle
clock as the optional rear picture. The operator's immediate response differs
for the two actual previously saved outcomes.
"""
from pathlib import Path
from copy import deepcopy
import math,sys
from e02_street_reels import ROOT,MODELS,rig,write
from e04_balance import bake,simplify
from e04_reels import window
from e07_civic_link import V
from e07_civic_take import curve,rn,att
from e07_receipt_tailcamera import build,PATHS,CAR
from merge_unit import write as merge
TIM=[(0,2.13,7.1,81),(3.1,2.04,7.43,91),(6.16,2.03,7.76,92),(9.61,2.00,8.04,95),(12.48,1.99,8.12,102),(16.4,1.99,8.12,95),(21.2,2.04,8.35,145),(24,2.10,8.54,159),(29.2,2.14,9.43,162),(34.5,2.21,10.38,147),(39,2.25,10.87,145)]
def observer(mode):
 a=rig(TIM,[(0,1,7,0),(3.4,3,-8,0),(6,3,-2,1),(8.2,3,7,2),(12,5,7,1),(16.2,3,-4,-1),(20,2,7,0),(24,3,6,0),(30,2,10,1),(39,2,2,0)],[(0,2,0,0),(6.5,3,-3,-1),(12.2,4,0,1),(18,2,1,0),(28,3,2,0),(39,2,0,0)])
 bake(a,39)
 for k,foot in a['feet'].items():
  for r in foot:r[3]=round(r[3]+.06*max(0,min(1,(r[2]-7.88)/.34)),5)
  if len(foot)>192:a['feet'][k]=simplify(foot,.0065)
 a['elevation']=[rn([t,.06*max(0,min(1,(curve(TIM,t)[1]-7.88)/.34))]) for t in (j/4 for j in range(157))]
 # A deliberately readable affirmative raised palm versus a partly lifted
 # hand that withdraws. Both reset before the common walk, no phantom gesture.
 h=([(0,.28,.10,1.01,0),(2.3,.28,.10,1.01,0),(3.6,.33,.23,1.28,.65),(4.5,.30,.34,1.50,1),(7.2,.30,.34,1.51,1),(8.5,.29,.26,1.26,.68),(10.1,.26,.12,1.02,0),(39,.26,.12,1.02,0)] if mode=='R1' else
    [(0,.28,.10,1.01,0),(2.3,.28,.10,1.01,0),(4.3,.29,.18,1.23,.75),(5.9,.30,.19,1.24,.75),(6.8,.29,.18,1.15,.42),(7.7,.26,.12,1.02,0),(10.1,.26,.12,1.02,0),(39,.26,.12,1.02,0)])
 a['hands']={'r':{'space':'local','pad':'palm_locked','keys':[list(v) for v in h],'grip':[[0,.20],[4.3,.07 if mode=='R1' else .42],[7.2,.09 if mode=='R1' else .43],[10.1,.20],[39,.20]]}}
 return a
def sec(rows,st,en):
 return [[round(t-st,6),*rn(curve(rows,t))] for t in sorted({st,en,*[q[0] for q in rows if st<q[0]<en]})]
def camera(owner,mode):
 if owner=='timur':
  aims=[(0,.15,6.11,1.15,27),(2.4,-.14,7.04,1.26,30),(4.55,-.26,7.50,1.25,33),(7.37,-.27,8.04,1.26,34),(10.4,-.24,8.02,1.30,30),(14.6,-.18,7.98,1.30,27),(17.65,2.55,10.4,1.12,34),(21.4,2.55,10.4,1.10,36),(24.,2.55,10.4,1.11,30),(27.3,2.78,10.83,1.38,29),(30.29,2.79,11.44,1.40,30),(33.85,2.87,12.35,1.41,31),(36.55,.29,11.47,1.16,26),(39,.16,11.6,1.21,28)]
  if mode=='R2':aims[2]=(4.55,1.11,7.40,1.02,30);aims[3]=(7.37,.64,7.74,1.14,29)
 else:
  aims=[(0,.15,5.08,.90,25),(2.26,.13,5.44,.99,26),(5.9,-.60,7.78,1.19,29),(8.,-.909,8.415,1.172,39),(10.64,-.91,8.415,1.172,41),(14.40,-.91,8.415,1.172,40),(17.65,2.55,10.4,1.10,28),(22,2.55,10.4,1.10,34),(24.,2.55,10.4,1.10,28),(27.41,-3.15,10.93,1.42,28),(30.55,-3.23,11.92,1.42,28),(34.42,-3.25,12.60,1.46,29),(39,.13,11.62,1.29,28)]
  if mode=='R2':aims[2]=(5.9,-2.14,7.31,1.27,27);aims[3]=(8.,-2.95,8.37,1.43,28)
 roots=TIM if owner=='timur' else PATHS['asya'];out=[]
 for t in sorted({i/4 for i in range(157)}|{p[0] for p in aims}|{p[0] for p in roots}):
  px,py,_=curve(roots,t);tx,ty,tz,l=curve(aims,t);dx=tx-px;dy=ty-py;norm=math.hypot(dx,dy);relief=.257 if owner=='timur' else .248
  z=(1.584 if owner=='timur' else 1.538)+.06*max(0,min(1,(py-7.88)/.34))*max(0,min(1,(abs(px)-1.65)/.10))+.003*math.sin(2.4*t)
  out.append(rn((t,px+relief*dx/norm,py+relief*dy/norm,z,tx,ty,tz,l)))
 return out
def create(root=ROOT):
 root=Path(root);base=build();rows={};compiled={}
 for n in range(1,7):
  st,en=(0,24) if n<=4 else (24,39);mode='R2' if n in [3,4] else 'R1';owner='timur' if n%2 else 'asya';key=f'E07.S04.P{n:02}.HQ';path=V+f'clips/e07_receipt_hq{n:02}.json'
  if mode not in compiled:compiled[mode]={**base['actors'],'timur':observer(mode)}
  actors=window(compiled[mode],st,en);props=window(base['props'],st,en)
  c=dict(version=1,clock='shot',baked=True,duration=en-st,camera=sec(camera(owner,mode),st,en),actors=actors,props=props)
  write(root/path,c)
  rows[key]=dict(set='e07_civic_link',setup='measured',model=V+'e07_civic_link.glb',dressing={'model':V+'e07_civic_auto.glb'},cast=[{'role':r,'model':V+MODELS[r]+'.glb'} for r in actors],clip=path)
 merge(root,'E07',{'schema':1,'shots':rows},rows)
if __name__=='__main__':create(*sys.argv[1:])
