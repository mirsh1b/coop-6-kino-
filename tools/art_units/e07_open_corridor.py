"""E07.S05 H3 16–30s. Actual civic receiving corridor with an open transfer bay.
The healthy partners escort the last relief trolley. A single physical freed
body camera changes hands. The final camera and waiting lamp attendant match
the released aircraft insert; no aircraft is visible in this shot."""
from pathlib import Path
from math import sin,cos,pi,hypot,radians,degrees
import json
from e06_two_carriers import equipment, WHEELS
from e03_court_model import texture_from_set
from e06_relief_square import ROOT,V,printed
from e02_street_reels import MODELS,rig,hand,tr,write
from e04_balance import bake
from e04_reels import at
from e06_relief_walk import bounded_linear
from merge_unit import write as merge
D=14;TS=sorted({i/8 for i in range(113)}|{5.7,6.35,7.15,8.35,8.85,9.3,9.75,11.3,13.2});TR=[(0,-.12,-7.21),(1.6,-.49,-7.21),(3.4,-1.47,-7.19),(5.05,-2.14,-7.22),(5.78,-2.35,-7.22),(6.35,-2.38,-7.22),(14,-2.38,-7.22)]
def annex():
 m=equipment();m.mesh.pop('handoff_surface');m.mesh.pop('handoff_threshold');m.mesh['ward_cart']=m.mesh.pop('handoff_dolly')
 for name in list(WHEELS):m.mesh['ward_wheel_'+name]=m.mesh.pop('handoff_wheel_'+name)
 m.maps.update(wall_c=texture_from_set('plaster-albedo'),wood_c=texture_from_set('oak-albedo'))
 m.mat('hospital_render','bac8ba',.93,0,'wall_c');m.mat('linen_maple','afa18b',.76,0,'wood_c')
 for name,c,r,k in [('ceramic','b9bdae',.57,.14),('greenboard','749485',.75,.09),('mastic','899289',.90,0),('waiting','768e86',.94,0),('beige','c2b39b',.91,0),('matteglass','9baea9',.33,.25),('cream','c8c0ab',.91,0),('fluor','dfdebf',.4,.15),('floorgray','a0a9a4',.51,.10)]:m.mat(name,c,r,k)
 n='ward_threshold_built';B=lambda mat,p,d:m.box(n,mat,p,d)
 B('floorgray',(0,-7.70,-.06),(10.05,3.8,.12))
 for j in range(11):B('mastic',(-4.75+.95*j,-7.67,.002),(.007,3.68,.003))
 for j in range(5):B('mastic',(0,-9.41+.84*j,.0025),(10.03,.007,.003))
 B('hospital_render',(0,-9.57,1.45),(10.2,.15,2.9));B('hospital_render',(4.99,-7.70,1.45),(.16,3.8,2.9))
 # A genuinely open side bay, with a second layer of geometry and furniture beyond the doorway.
 for y,size in [(-8.99,1.18),(-6.34,1.09)]:
  B('hospital_render',(-4.96,y,1.45),(.18,size,2.9));B('greenboard',(-4.85,y,1.04),(.035,size,.153))
 B('hospital_render',(-4.96,-7.66,2.64),(.18,1.64,.52));B('ceramic',(-6.05,-7.66,-.05),(2.14,1.88,.10));B('greenboard',(-7.09,-7.66,1.20),(.15,1.91,2.40));B('linen_maple',(-6.67,-7.68,.73),(.60,1.28,.071))
 for x in [-6.88,-6.48]:
  for y in [-8.18,-7.17]:B('rail',(x,y,.34),(.047,.047,.68))
 for i in range(3):B('beige',(-6.73,-8+i*.27,.863),(.29,.215,.126));B('cream',(-6.73,-8+i*.27,.938),(.304,.227,.028))
 # Front corridor opens into the established windowed depot. The ceiling & jambs are behind BOTH terminal eyes.
 for x in [-4.02,4.02]:B('hospital_render',(x,-5.98,1.42),(2.04,.17,2.84))
 B('greenboard',(0,-5.98,2.70),(6.01,.17,.28));B('hospital_render',(0,-7.73,2.94),(10.14,3.62,.19))
 for y in [-8.74,-6.75]:
  B('steel',(.2,y,2.814),(1.06,.22,.036));B('fluor',(.2,y,2.786),(1.0,.172,.022))
 for x in [-2.64,-1.82,-1.02,2.43]:
  B('waiting',(x,-9.12,.460),(.57,.46,.085));B('waiting',(x,-9.331,.712),(.58,.068,.51));B('rail',(x,-9.14,.229),(.057,.062,.416));B('black',(x,-9.14,.038),(.39,.30,.064))
 B('linen_maple',(3.53,-6.57,.994),(1.52,.62,.068))
 for x in [2.91,4.14]:
  for y in [-6.34,-6.8]:B('rail',(x,y,.49),(.047,.047,.97))
 B('greenboard',(3.56,-6.45,1.074),(1.26,.27,.11))
 printed(m,'ward_public_sign',[('ПРИЁМНЫЙ КОРИДОР',48,151)],(68,86,76),(211,215,193));m.quad(n,'ward_public_sign',(-4.835,-8.86,1.44),(-4.835,-8.19,1.44),(-4.835,-8.19,1.67),(-4.835,-8.86,1.67),[(0,1),(1,1),(1,0),(0,0)])
 # No visible bandage on either hero on the healthy route. The camera has a proper sprung clip over a textured rubber back.
 n='freed_ward_camera';m.box(n,'rubber',(0,0,0),(.092,.044,.104));m.box(n,'steel',(0,.026,-.009),(.049,.009,.071));m.tube(n,'black',(0,-.023,.024),(0,-.032,.024),.023,18);m.tube(n,'glass',(0,-.033,.024),(0,-.036,.024),.016,16);m.box(n,'amber',(.031,-.025,-.031),(.009,.005,.006));return m
def movement(air):
 p={};a={};hs={};w=lambda r,h,t,v,f:hs.setdefault((r,h),[]).append([t,*v,f]);last=None;roll=0
 held=[(0,1),(5.7,1),(6.35,.8),(7.15,0),(14,0)]
 p1=[(0,-.32,-7.88,143),(5.7,-2.54,-7.89,142),(6.35,-2.58,-7.90,143),(7.15,-1.82,-7.91,91),(8.35,-1.43,-7.52,159),(9.75,-1.37,-6.55,175),(11.3,-1.21,-5.61,177),(13.2,-1.09,-4.98,178),(14,-1.08,-4.70,171)]
 p2=[(0,.09,-6.55,33),(5.7,-2.12,-6.55,31),(6.35,-2.17,-6.55,31),(7.15,-1.72,-6.43,91),(8.35,-.96,-6.20,140),(8.85,-.84,-6.16,162),(9.3,-.83,-6.15,164),(9.75,-.53,-6.07,115),(11.3,.19,-5.67,130),(13.2,.73,-4.85,153),(14,.99,-4.30,167)]
 asya=[(0,-.12,-5.61,-61),(3,-.25,-5.56,-62),(5.7,-.39,-5.54,-39),(7.15,-.68,-5.54,-13),(8.35,-.76,-5.48,-9),(9.3,-.76,-5.47,-4),(9.75,-.85,-5.45,-51),(11.3,-2.02,-5.86,-57),(13.2,-3.18,-6.62,-42),(14,-3.66,-6.93,-42)]
 roots={'denis':[],'vera':[],'asya':asya}
 for t in TS:
  x,y=at(TR,t);roll-=hypot(x-last[0],y-last[1]) if last else 0;last=(x,y);p.setdefault('ward_cart',[]).append((t,x,y,0))
  for n,(dx,dy) in WHEELS.items():p.setdefault('ward_wheel_'+n,[]).append((t,x+dx,y+dy,.085,0,degrees(roll/.085),0))
  for r,track,dx,dy,yaw,h,g in [('denis',p1,-.20,-.669,143,'r',-.235),('vera',p2,.21,.663,33,'l',.285)]:
   px,py,angle=at(track,t) if t>6.35 else (x+dx,y+dy,yaw);roots[r].append((t,px,py,angle));w(r,h,t,[x+g,y+(-.317 if r=='denis' else .317),1.056],at(held,t)[0])
  ax,ay,ayaw=at(asya,t);vx,vy,vyaw=roots['vera'][-1][1:];swing=at([(0,0),(6.35,0),(8.35,1),(14,1)],t)[0];transfer=at([(0,0),(8.85,0),(9.75,1),(14,1)],t)[0]
  av=[ax-.165,ay-.15,1.10+.014*sin(t*1.1)];touch=[-.69,-5.81,1.17];end=[vx+.14*cos(radians(vyaw))+.23*sin(radians(vyaw)),vy+.14*sin(radians(vyaw))-.23*cos(radians(vyaw)),1.12+.011*sin(t*1.15)]
  q=[v+(g-v)*swing for v,g in zip(av,touch)];q=[v+(g-v)*transfer for v,g in zip(q,end)];p.setdefault('freed_ward_camera',[]).append((t,*q))
  w('asya','r',t,[q[0]-.041,q[1]+.007,q[2]+.021],at([(0,1),(8.85,1),(9.3,.68),(9.75,0),(14,0)],t)[0]);w('vera','r',t,[q[0]+.041,q[1]-.010,q[2]-.019],at([(0,0),(7.15,0),(8.35,1),(14,1)],t)[0])
 for r,path in roots.items():
  act=a[r]=rig(path,[(0,8,-4,0),(2.4,11,8,1),(4.9,7,-4,0),(6.35,9,7,0),(7.2,3,-8,0),(8.5,12,8,0),(10.2,6,3,0),(11.6,3,8,0),(13.2,1,-2,0),(14,2,-1,0)],drop=[(0,-.058),(4,-.067),(6.35,-.050),(7.4,-.032),(8.6,-.057),(9.75,-.040),(12,-.008),(14,-.045)])
  for (who,h),v in hs.items():
   if who==r:hand(act,h,v,[[q[0],q[4]*.55] for q in v]);act['hands'][h]['pad']='palm_locked'
  bake(act,14)
  for h,tab in act['feet'].items():act['feet'][h]=bounded_linear(tab)
 # The established practical/attendant remain on their start marks; the plane is invisible until the existing insert authorises its timed reveal.
 def retain(data):
  if isinstance(data,dict):return {k:retain(v) for k,v in data.items()}
  if isinstance(data,list) and data and isinstance(data[0],list):return [[0,*data[0][1:]],[14,*data[0][1:]]]
  return data
 a['adulta']=retain(air['actors']['adulta']);p={n:tr(*v) for n,v in p.items()};p.update({n:retain(z) for n,z in air['props'].items()});return a,p
def lens(r,a,p,exit):
 idx=r=='vera';lines=[(0,-.12,-7.21,.921,21),(2,-.68,-7.21,1.03,23),(4.1,-3.85,-7.6,1.20,21),(5.8,-4.7,-7.61,1.25,22),(7.3,-.78,-5.52,1.31,23),(8.65,-.69,-5.81,1.17,26),(9.3,-.69,-5.81,1.17,25),(10.4,-.73,-5.65,1.29,22),(11.8,-1.16,1.52,1.30,23),(13,.02,3.66,2.07,28),(14,*exit[4:])]
 out=[]
 for t in sorted(set(TS)|{q[0] for q in lines}):
  if t==14:out.append([14,*exit[1:]]);continue
  x,y,yaw=at(a[r]['root'],t);tx,ty,tz,l=at(lines,t)
  if idx and 8.35<=t<=9.3:tx,ty,tz=at(p['freed_ward_camera']['transform'],t)[:3]
  if not idx and t<3.8:cx,cy=at(TR,t);tx,ty,tz=cx-.235,cy-.317,1.056
  if idx and t<3.8:cx,cy=at(TR,t);tx,ty,tz=cx+.285,cy+.317,1.056
  d=max(.001,hypot(tx-x,ty-y));eye=.204;z=(1.515 if idx else 1.552)+.007*sin(t*1.52)+at([(0,-.028),(12,-.010),(14,-.113)],t)[0];out.append([t,x+eye*(tx-x)/d,y+eye*(ty-y)/d,z,tx,ty,tz,l])
 return out
def create(root=ROOT):
 root=Path(root);gr={};mod=V+'e07_open_ward.glb';annex().emit(root/mod)
 for n,r,z in [(7,'denis',9),(8,'vera',10)]:
  entry=json.loads((root/(V+f'clips/e07_s05_p{z:02}_transit.json')).read_bytes());a,p=movement(entry);clip=V+f'clips/ce07s05p{n:02}.json'
  write(root/clip,dict(version=1,clock='shot',baked=True,duration=D,camera=lens(r,a,p,entry['camera'][0]),actors=a,props=p));gr[f'E07.S05.P{n:02}']=dict(set='e07_airview',setup='measured',model=V+'e07_airview.glb',dressing={'model':mod},cast=[dict(role=q,model=V+MODELS[q]+'.glb') for q in a],clip=clip)
 merge(root,'E07',{'schema':1,'shots':gr},gr)
if __name__=='__main__':create()
