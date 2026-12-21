"""Existing E04.S05 duty room, two separately authorized final eight-second cuts.
Only original physical objects and actors: no printed or handwritten insert,
no camera from another role, no change to music, dialogue or choice."""
from pathlib import Path
from math import cos,sin,radians
import json
from e04_reels import at
from e04_score import rows,pose,hand
from e04_balance import bake
from e04_final_tracks import emit,xform
from e06_relief_walk import bounded_linear
from merge_unit import write as merge
ROOT=Path(__file__).resolve().parents[2]
PEN=(-.78,.28,.826);FLAP=(2.10,4.60,1.21);SWITCH=(1.57,3.56,1.21)
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def rotated(p,deg):
 x,y,z=p;a=radians(deg);return (x,y*cos(a)-z*sin(a),y*sin(a)+z*cos(a))
def pen_point(c,tilt,yaw,local):
 x,y,z=local;g=radians(tilt);a=radians(yaw);u=x*cos(g)+z*sin(g)
 return add(c,(u*cos(a)-y*sin(a),u*sin(a)+y*cos(a),z*cos(g)-x*sin(g)))
def gr(actor,side,keys,amt):
 hand(actor,side,keys,[[q[0],q[-1]*amt]for q in keys]);actor['hands'][side]['pad']='palm_locked'
def actor(path,neck,spine,drop):
 a=pose(*path[0][1:],neck=neck,spine=spine,drop=drop);a['root']=path;bake(a,8)
 for k,v in a['feet'].items():a['feet'][k]=bounded_linear(v)
 return a
def stage(s):
 # An intentional editorial cut from the dry public seats outside into the different physical room.
 # It doesn't teleport the chairs into the office or retain a hold from the previous shot.
 d=actor(rows((0,-.799,.823,-16),(2.6,-.797,.836,-13),(3.48,-.790,.870,-10),(3.82,-.68,.971,58),(4.31,-.23,1.03,89),(4.92,.51,1.19,96),(5.63,1.15,1.78,143),(6.37,1.84,2.52,145),(7.22,2.18,3.56,177),(8,2.17,4.85,175)),
 rows((0,21,6,-3),(1.2,19,4,-2),(2.7,18,3,-2),(3.45,12,-4,1),(3.8,5,12,1),(5.6,4,-11,0),(7.62,4,0,0),(8,3,4,0)),
 rows((0,20,3,2),(2.60,18,3,2),(3.48,16,0,1),(4.04,3,1,1),(4.9,1,-1,0),(8,0,1,0)),
 rows((0,-.188),(2.7,-.183),(3.48,-.183),(4.04,0),(8,0)))
 v=actor(rows((0,2.225,4.217,-157),(.90,2.23,4.21,-155),(1.34,2.222,4.13,-141),(2.12,2.16,3.64,-2),(2.95,2.09,3.11,-63),(3.7,1.87,3.045,-142),(4.66,1.70,3.16,168),(5.54,1.69,3.16,170),(6.03,1.86,3.24,142),(6.44,2.14,3.64,167),(7.14,2.20,4.60,175),(8,2.25,5.42,174)),
 rows((0,14,-4,0),(.72,12,6,2),(1.3,1,-7,0),(2.2,5,14,0),(2.95,2,-13,1),(3.73,2,17,0),(4.62,8,-9,-2),(5.47,7,-4,-1),(6.20,1,-9,0),(8,1,4,0)),
 rows((0,4,-3,1),(.90,6,1,1),(1.74,1,2,0),(3.74,3,4,1),(4.66,5,-2,0),(5.54,6,-2,0),(6.2,2,1,-1),(8,1,-1,0)),
 rows((0,-.055),(1,-.040),(1.83,0),(4.48,-.04),(5.54,-.055),(6.2,0),(8,0)))
 # A small stationary tip slides above existing ruled stock, then the original pen is placed on its existing wooden support. No legible mark is added.
 ppath=rows((0,-.809,.336,.888,54,-140),(.5,-.81,.336,.888,53,-140),(1.35,-.804,.343,.888,54,-140),(2.5,-.794,.347,.887,53,-141),(3.00,-.820,.378,.872,27,-120),(3.44,-.858,.427,.8352,0,-12),(3.60,-.858,.427,.8352,0,-12),(8,-.858,.427,.8352,0,-12))
 flap=rows((0,-59),(.23,-59),(.51,-48),(.82,-19),(1.12,0),(8,0))
 rock=rows((0,0),(4.75,0),(4.95,2),(5.17,9),(5.38,18),(8,18))
 props={'door':{'transform':rows((0,0,0,0,0,0,-78,1),(8,0,0,0,0,0,-78,1))},
        'e04_duty_switch':xform(SWITCH,*[(t,*SWITCH,k,0,0)for t,k in rock])}
 ts=sorted({i/16 for i in range(129)}|{q[0]for q in ppath+flap+rock}|{1.15,1.43,3.46,3.70,4.55,5.30,5.62,5.89})
 if s=='d':
  p=[]
  for t in ts:
   x,y,z,ti,ya=at(ppath,t);w=at(rows((0,1),(3.49,1),(3.76,0),(8,0)),t)[0];p.append([t,*pen_point((x,y,z),ti,ya,(.005,0,.002)),w])
  gr(d,'r',p,.5)
  props['e04_duty_log']={'visible':rows((0,1),(8,1))}
  props['e04_duty_pen']=xform(PEN,*[[t,x,y,z,0,ti,ya]for t,x,y,z,ti,ya in ppath])
 if s=='v':props['e04_duty_mailflap']=xform(FLAP,*[[t,*FLAP,k,0,0]for t,k in flap])
 pp=[]
 for t in ts:
  if t<=1.43 and s=='v':
   rot=at(flap,t)[0];q=add(FLAP,rotated((.052,-.026,-.036),rot))
   w=at(rows((0,1),(1.125,1),(1.43,0)),t)[0]
  elif t>=4:
   k=at(rock,t)[0];q=add(SWITCH,rotated((.012,-.024,.012),k))
   w=at(rows((4,0),(4.55,.62),(4.75,1),(5.45,1),(5.89,0),(8,0)),t)[0]
  else:q=(1.67,3.225,1.072);w=0
  pp.append([t,*q,w])
 gr(v,'r',pp,.42)
 return {'denis':d,'vera':v},props
CAMS={
 5:rows((0,-.776,.012,1.193,-.874,.390,.834,45),(1.45,-.768,.020,1.188,-.849,.390,.834,45),(2.83,-.759,.017,1.190,-.835,.385,.835,46),(3.62,-.654,-.044,1.254,-.744,.427,.980,37),(4.63,-.52,-.30,1.45,-2.015,2.997,.805,35),(5.51,-.47,-.28,1.46,-2.010,3.000,.805,38),(6.29,-.33,-.20,1.47,-1.30,2.80,.96,34),(7.34,-.03,.06,1.50,2.17,3.55,1.22,32),(8,.08,.07,1.52,2.41,3.71,1.07,36)),
 6:rows((0,2.51,3.90,1.382,2.158,4.567,1.207,35),(.78,2.49,3.88,1.395,2.159,4.57,1.205,36),(1.41,2.51,3.79,1.43,2.20,4.17,1.406,35),(2.12,2.69,2.56,1.47,2.14,3.75,1.39,35),(3.05,2.66,2.22,1.45,2.02,3.08,1.41,34),(4.01,2.55,2.15,1.40,1.77,3.28,1.37,38),(4.75,2.36,2.22,1.347,1.58,3.53,1.215,41),(5.38,2.26,2.31,1.33,1.575,3.54,1.215,43),(6.22,2.51,2.15,1.43,1.96,3.26,1.32,36),(7.22,2.27,1.92,1.48,2.19,3.76,1.26,34),(8,2.19,1.86,1.49,2.39,3.86,1.19,36))}
def create(root=ROOT):
 root=Path(root);ch={'schema':1,'shots':{}};reels={}
 for i,s in [(5,'d'),(6,'v')]:
  a,p=stage(s);emit(ch,reels,f'E04.S05.P{i:02}','','e04_duty',8,a,p,CAMS[i]);list(reels.values())[-1]['baked']=True
 for path,c in reels.items():(root/path).write_text(json.dumps(c,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n')
 merge(root,'E04',ch,ch['shots'])
if __name__=='__main__':create()
