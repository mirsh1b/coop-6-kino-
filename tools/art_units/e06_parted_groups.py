"""E06.S02, 0..18: two parties take opposite lanes, pause, then turn back.
The ordinary arrival and the next cut keep precisely the same contact marks.
Use the previous role's actual dressing; never copy the opposite role's props.
"""
from pathlib import Path
from copy import deepcopy
from math import sin,cos,pi,radians
import json
from e04_balance import vector,bake
from e04_reels import at
from merge_unit import write as merge
from e06_assign_parted_groom import assign as assign_parted_groom
ROOT=Path(__file__).resolve().parents[2]
PATH={
 'older':[(2.1,3.54,5.04,99),(4.5,4.32,5.48,147),(6.1,4.34,5.88,166),(7.2,4.26,6.03,-94),(8.2,4.02,6.03,-79),(9.9,3.31,5.96,-74),(12.2,2.52,5.76,-79),(14.6,1.79,5.73,-98),(16.4,1.74,5.86,80)],
 'archivist':[(1.8,2.43,4.65,98),(4.4,3.74,4.84,117),(6.4,3.84,5.34,172),(7.5,3.72,5.43,-97),(8.9,2.77,5.42,-82),(10.3,1.78,5.50,-82),(11.9,1.29,5.59,-85),(14.6,1.22,5.59,-98),(16.6,1.25,5.62,170)],
 'porterc':[(2,-3.98,5.85,-19),(4.2,-4.75,5.35,-64),(6.3,-4.88,5.22,-31),(7.8,-4.78,5.16,77),(9.4,-3.70,5.09,85),(11.3,-2.16,5.02,88),(13.5,-.87,5.11,103),(15.5,.20,5.38,107),(16.95,.96,5.30,110),(17.55,1.35,5.28,110)],
 'porterd':[(2.1,-3.25,6.04,-22),(4.1,-3.95,5.83,-55),(6.4,-4.37,5.72,-58),(7.7,-4.24,5.68,70),(9.5,-3.38,5.66,84),(11.4,-2.12,5.64,91),(13.6,-.98,5.73,104),(15.5,.10,5.79,93),(16.9,.86,5.86,92)]}
def roundrow(row):return [round(float(x),6) for x in row]
def move(rows,old,new,prop=False):
 out=[]
 for row in rows:
  t,x,y,*extra=row
  if t in (0,18):out.append(row);continue
  ox,oy,oyaw=vector(old,t);nx,ny,nyaw=vector(new,t);yaw=(nyaw-oyaw+180)%360-180;a=radians(yaw);dx,dy=x-ox,y-oy
  if prop:extra[3]=nyaw
  out.append(roundrow([t,nx+dx*cos(a)-dy*sin(a),ny+dx*sin(a)+dy*cos(a),*extra]))
 return out
def settle(feet,old):
 for side,st in [('l',17.03),('r',17.49)]:
  prev=at(feet[side],st);goal=old[side][-1][1:];rows=[r for r in feet[side] if r[0]<st]
  for n in range(13):
   p=n/12;f=p*p*(3-2*p);v=[a+(b-a)*f for a,b in zip(prev,goal)];v[2]+=.047*sin(pi*p)**1.35;rows.append(roundrow([st+.39*p,*v]))
  feet[side]=rows+[old[side][-1]]
def lens(src,direct):
 # Subject-driven pan from two real eye anchors, with different holds and
 # pivots; eye position is the production camera on this concrete seat.
 # Targets deliberately frame the opposite routes, rather than a single
 # master camera with left/right offsets.
 aim=([(0,*src[0][4:]),(1.7,-3.4,6.05,1.12,34),(4.9,-4.6,5.38,1.17,37),
       (6.7,-4.72,5.28,1.22,35),(8.8,-3.99,5.15,1.25,35),(12.1,-1.62,5.03,1.20,32),(15.4,.61,5.47,1.18,30),(18,*src[-1][4:])]
      if direct else [(0,*src[0][4:]),(2.5,3.45,5.08,1.17,33),(5.4,4.21,5.56,1.23,34),(7,4.25,5.84,1.28,32),(9.4,3.37,5.63,1.18,32),
       (12.1,2.46,5.52,1.18,34),(15.2,1.68,5.6,1.21,32),(18,*src[-1][4:])])
 return [roundrow([t,*at(src,t)[:3],*at(aim,t)]) if 0<t<18 else (src[0] if t==0 else src[-1]) for t in sorted({i/4 for i in range(73)}|{r[0] for r in aim})]
def rebase_chest_lens(rows, body, start=0):
 # A bodycam cannot see through its wearer's jaw when the shot pans across
 # the other lane. Keep the rig, live actors and every prop: rotate only the
 # chest-mount offset toward the recorded optical axis, with seamless ends.
 from math import hypot
 out=[]
 for row in rows:
  t,x,y,h,tx,ty,tz,f=row
  u=max(0,min(1,(t-start)/.85,(18-t)/.8));u=u*u*(3-2*u)
  if u==0:out.append(row);continue
  bx,by,_=vector(body,t);dx,dy=tx-bx,ty-by;length=hypot(dx,dy) or 1
  dx/=length;dy/=length
  # Body-axis radius is calibrated on the actual animated High cast. Slight
  # right-side bias keeps the chest unit out of the walking companion's lane.
  xi=bx+.29*dx+.055*dy;yi=by+.29*dy-.055*dx
  # The worker exits across the first glance; pivot before passing his sleeve.
  early=sin(pi*min(1,t/1.5))**2;xi-=.11*early;tx-=2.2*early
  out.append(roundrow([t,x+(xi-x)*u,y+(yi-y)*u,h-.045*u,tx,ty,tz,f]))
 return out
def hold_working_pair(rows):
 # Late glance follows the hand-off, not the walking officer's belt. A short
 # deliberate turn then lands EXACTLY on the next shot's established mark.
 # The wider bodycam field keeps a human face and carried parcel together.
 base=rows[-1][4:];pivots=[(13.0,2.18,5.61,1.28,31),(14.6,1.70,5.72,1.32,28),
                          (15.8,1.70,5.77,1.32,25.5),(16.65,1.62,5.78,1.32,25.5),
                          (17.02,1.58,5.72,1.31,25.5),(17.42,1.35,5.07,1.16,26),
                          (17.72,1.21,4.14,.86,26.5),(18,*base)]
 out=[]
 for row in rows:
  t,*_=row
  if t<=12 or t>=18:out.append(row);continue
  weight=min(1.,t-12);weight=weight*weight*(3-2*weight)
  point=at(pivots,max(13,t))
  out.append(roundrow(row[:4]+[a+(b-a)*weight for a,b in zip(row[4:],point)]))
 return out

def compile_clip(src,direct):
 d=deepcopy(src)
 for n,(role,keys) in enumerate(PATH.items()):
  aa=d['actors'][role];old=deepcopy(aa);root=[old['root'][0],*keys,old['root'][-1]];aa['root']=root
  feet=aa.pop('feet');bake(aa,18,{k:tuple(v[0][1:]) for k,v in feet.items()});settle(aa['feet'],feet)
  neck=old['neck'];sg=1 if n<2 else -1
  aa['neck']=[neck[0],[2+n*.26,5,8*sg,2],[5.3+n*.19,7,17*sg,-1],[6.68+n*.24,1,-29*sg,1],[9.1+n*.18,5,-11*sg,-2],[13.2+n*.23,6,6*sg,1],neck[-1]]
  for hand in aa.get('hands',{}).values():hand['keys']=move(hand['keys'],old['root'],root)
  if n<2:
   name=('wool_bundle_a','wool_bundle_b')[n];q=d['props'][name];q['transform']=move(q['transform'],old['root'],root,True)
 # The assistant takes the outside lane rather than walking across the
 # wearer's near field. Both lenses see exactly the same new plants.
 aa=d['actors']['timur'];old=deepcopy(aa);extra=[(0,0,0),(.50,-.22,-.23),(1.2,-.55,-.58),(3,-.67,-.75),(6.5,-.55,-.78),(9,-.60,-.81),(13,-.65,-.75),(15.5,-.62,-.68),(17.1,-.28,-.35),(18,0,0)]
 times=sorted({t for t,*_ in aa['root']}|{t for t,*_ in extra});rows=[]
 for t in times:
  x,y,yaw=vector(old['root'],t);dx,dy=at(extra,t);rows.append(roundrow([t,x+dx,y+dy,yaw]))
 aa['root']=rows;feet=aa.pop('feet');bake(aa,18,{k:tuple(v[0][1:]) for k,v in feet.items()});settle(aa['feet'],feet)
 d['camera']=lens(src['camera'],direct)
 if direct:d['camera']=rebase_chest_lens(d['camera'],d['actors']['denis']['root'])
 else:d['camera']=hold_working_pair(rebase_chest_lens(d['camera'],d['actors']['vera']['root'],14.5))
 return d
def create(root=ROOT,source_root=None):
 source_root=Path(source_root or root);root=Path(root);gr=json.loads((source_root/'art/units/E06.json').read_text())['shots'];out={}
 for before,after in [('01','03'),('02','04')]:
  g=gr['E06.S02.P'+before];d=compile_clip(json.loads((source_root/g['clip']).read_text()),before=='01')
  path='assets/visual/clips/ce06s02p'+after+'.json';(root/path).parent.mkdir(parents=True,exist_ok=True)
  (root/path).write_text(json.dumps(d,separators=(',',':'),allow_nan=False)+'\n');unit={k:v for k,v in g.items() if k!='clip'};out['E06.S02.P'+after]=assign_parted_groom(dict(unit,variantOnly=True,performances={'R2':{'clip':path}}))
 merge(root,'E06',dict(schema=1,shots=out),out)
if __name__=='__main__':
 import sys
 create(*sys.argv[1:])
