"""One physical 35-second performance, projected through four primary and one role-gated views."""
from pathlib import Path
from math import hypot,sin,cos,pi,radians,degrees
from e02_street_reels import MODELS,rig,tr,hand,write
from e04_balance import bake,simplify
from e04_reels import at,window
from e06_relief_walk import bounded_linear
from e08_night_court import ROOT,V,DOORS,POST,NAV,SEAM,build_static
from merge_unit import write as merge
D=35
H=[(0,.99),(3.25,.99),(8.2,.98),(12,1.11),(14,1.225),(17.435,1.28),(22,1.29),(26.5,1.21),(31,1.10),(D,1.10)]
ROUTES={
 'denis':[(0,-4.89,2.36,131),(2.4,-4.66,2.49,132),(4.1,-4.47,2.56,133),(6.1,-4.27,2.72,133),(9.3,-4.12,3.08,134),(13,-3.93,3.32,138),(16.0,-3.68,3.27,119),(20,-3.26,3.09,96),(24.5,-2.50,3.67,105),(28,-1.89,4.38,91),(31.5,-1.51,4.55,83),(D,-1.51,4.55,83)],
 'vera':[(0,5.63,1.32,-111),(2.4,5.37,1.46,-121),(4.4,5.13,1.59,-119),(6.6,4.87,1.78,-128),(10.2,4.61,1.94,-112),(13,4.48,2.10,-119),(16,4.18,2.32,-118),(19.3,3.69,2.62,-107),(24.2,2.84,3.08,-111),(28,1.95,3.62,-121),(31.5,1.38,4.14,-116),(D,1.38,4.14,-116)],
 'timur':[(0,-3.48,5.70,0),(2,-3.52,5.24,-3),(4,-3.49,4.66,-17),(6,-3.61,4.30,19),(9,-3.74,4.07,29),(13,-3.76,4.07,32),(17.435,-3.49,4.22,43),(20.3,-3.23,4.13,98),(23,-3.09,3.95,33),(28,-2.65,4.23,78),(31.5,-2.28,4.34,17),(D,-2.28,4.34,17)],
 'asya':[(0,4.28,2.30,-18),(2.4,4.09,2.14,-31),(5.6,3.83,2.42,-164),(8.3,3.84,2.59,-166),(11.3,3.94,2.74,-160),(13,4.04,2.72,126),(17.435,4.18,2.81,122),(20.3,4.29,2.82,107),(24,4.23,2.89,78),(27,3.77,3.28,-62),(30,3.48,3.64,-63),(D,3.26,3.80,-61)],
 'nina':[(0,4.43,3.29,-18),(2.3,4.40,3.20,-8),(5.3,4.39,3.08,3),(8.8,4.30,2.96,9),(10.9,4.17,2.97,18),(13.0,4.11,3.10,25),(17.435,3.92,3.29,-11),(21.3,3.90,3.28,-13),(25.3,3.52,3.53,-85),(30,3.07,3.86,-96),(D,2.84,4.00,-99)],
 'major':[(0,2.98,5.75,-1),(2.7,2.98,5.24,-4),(5.2,2.93,4.66,-11),(8,2.78,4.22,-12),(11.3,2.76,4.01,18),(13,2.79,4.03,17),(17,2.64,4.04,-22),(20,2.51,4.19,-42),(24.5,2.18,4.53,-44),(29,1.86,4.76,-34),(D,1.72,4.89,-25)],
 'adulta':[(0,-3.04,6.42,-3),(1.2,-3.04,6.40,-4),(3.1,-3.02,5.75,7),(4.8,-3.01,5.22,6),(6.3,-2.97,4.78,11),(8.9,-2.84,4.34,17),(11.3,-2.75,3.92,-32),(15.1,-2.98,3.64,-32),(20,-3.31,3.56,-64),(25,-4.19,3.36,-73),(30,-4.89,3.43,-96),(D,-5.27,3.56,-115)],
 'adultb':[(0,3.39,6.41,7),(1.8,3.39,6.29,1),(3.9,3.40,5.70,9),(6.1,3.38,5.21,6),(8.1,3.37,4.79,15),(10.0,3.40,4.35,16),(12.3,3.39,3.90,19),(15,3.41,3.42,17),(19,3.53,2.96,27),(22.5,3.77,2.55,28),(27,4.41,2.37,72),(D,4.62,2.27,86)],
 'worker':[(0,.52,3.76,1),(1.5,.51,3.76,-2),(4.1,.60,3.62,0),(6.6,.64,3.50,0),(8.2,.64,3.49,0),(9.3,.64,3.49,0),(11.1,.68,3.39,0),(13,.75,3.15,-3),(16,.85,2.95,0),(20,1.37,2.52,24),(24.1,1.61,2.33,30),(D,1.63,2.36,30)]}
def _look_past_gate(t):
 # A short raised shoulder when the reader comes alongside the two mounted
 # notices; full original shot seams on both ends.
 a=max(0,min(1,(t-13.15)/1.20,(18.00-t)/1.40))
 return a*a*(3-2*a)

def _lamp_station(route):
 # Step aside, still lighting the sheet from its original side. Bake the new
 # planted steps and all hand/prop transforms together before either camera.
 times=sorted({*(p[0] for p in route),13.15,13.50,13.90,14.35,15.1,15.8,16.3,16.60,17.00,17.60,18.0})
 return [[t,round(at(route,t)[0]-.32*_look_past_gate(t),6),*at(route,t)[1:]] for t in times]

def spin(x,y,a,u,v):
 a=radians(a);return x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a)
def _height(x,y):
 for k,(px,py) in DOORS.items():
  if abs(x-px)>.726:continue
  if y>=5.832:return .184
  for i in [3,2,1,0]:
   if y>=py-.22+i*.212-.111:return .046*(i+1)
 return 0
def _bake(a):
 bake(a,D)
 for s,q in a['feet'].items():
  out=[]
  for t,x,y,z in q:out.append([t,x,y,round(z+_height(x,y),6)])
  a['feet'][s]=out
 root=a['root'];a['elevation']=[[t,_height(x,y)] for t,x,y,_ in root]
def _restore_lamp_footprints(actor):
 # The short sidestep rejoins two previously authored marks independently:
 # the left during its ordinary landing, the right via a 24-mm weight shift
 # while the left is planted. No moving a planted sole or snap at the exit.
 old={'root':ROUTES['asya']};_bake(old)
 side='l';t0,t1=18.733333,19.166667;new=actor['feet'][side];prior=old['feet'][side]
 a=at(new,t0);b=at(prior,t0);d=[u-v for u,v in zip(a,b)]
 landed=[q for q in new if q[0]<t0]
 for q in prior:
  t=q[0]
  if t<t0:continue
  if t>=t1:landed.append(q);continue
  f=(t-t0)/(t1-t0);w=1-f*f*(3-2*f)
  landed.append([t,*[round(x+w*y,5) for x,y in zip(q[1:],d)]])
 actor['feet'][side]=landed
 side='r';t0,t1=19.3,19.7;new=actor['feet'][side];prior=old['feet'][side]
 a,b=at(new,t0),at(prior,t1);landed=[q for q in new if q[0]<t0]
 for i in range(9):
  f=i/8;u=f*f*(3-2*f);v=[x+(y-x)*u for x,y in zip(a,b)];v[2]+=.008*sin(pi*f)
  landed.append([round(t0+(t1-t0)*f,6),*[round(x,5) for x in v]])
 actor['feet'][side]=landed+[q for q in prior if q[0]>t1]

def point(actor,t,u,v,z):
 x,y,a=at(actor['root'],t);px,py=spin(x,y,a,u,v);return [px,py,z]
def grip(a,s,h,w):
 hand(a,s,h,w);a['hands'][s]['pad']='palm_locked'
def trk(rows):return [[round(x,6) for x in q] for q in rows]
T=sorted({i/4 for i in range(141)}|{5.63,5.68,8.45,8.52,9.331,13,17.435,31.6})
def perform():
 a={};p={}
 for i,(r,route) in enumerate(ROUTES.items()):
  if r=='asya':route=_lamp_station(route)
  a[r]=rig(route,[(0,0,i%9-5,0),(2.2+i*.055,3,-8+i%6,1),(4.5+i*.059,7,8-i%8,-1),(7.7+i*.06,8,-2+i%9,0),(9.331,12,4-i%10,0),(13,5,-4+i%7,1),(17.435,4,10-i%9,-1),(20.3+i*.06,7,4-i%9,1),(24.25,4,-7+i%8,0),(28,5,7-i%11,0),(D,3,0,0)],[(0,1,0,0),(5,5,1,0),(9.3,6,0,-1),(13,3,0,1),(18,4,-1,0),(24.1,4,0,0),(D,2,0,0)])
  if r in ('adulta','adultb','worker'):a[r]['costume']='everyday'
  _bake(a[r])
  if r=='asya':_restore_lamp_footprints(a[r])
 chairs={'night_empty_chair':[]};hold={'l':[],'r':[]};theta=0;last=None
 for t in T:
  x,y,yaw=at(a['worker']['root'],t);cx,cy=spin(x,y,yaw,0,-.696);theta+=hypot(cx-last[0],cy-last[1]) if last else 0;last=(cx,cy)
  pitch=at([(0,0),(6.58,0),(6.85,-1.45),(7.13,-2.6),(8.02,-1.15),(8.6,-1.1),(9.55,-.9),(10.2,1.6),(10.6,.7),(11.2,0),(D,0)],t)[0]
  zz=.014*abs(sin(radians(pitch)));chairs['night_empty_chair'].append([t,cx,cy,zz,pitch,0,yaw])
  for s,xg in [('l',.259),('r',-.259)]:
   hx,hy=spin(cx,cy,yaw,xg,.303);hold[s].append([t,hx,hy,.99+zz,at([(0,1),(11,1),(20,1),(24.1,1),(D,1)],t)[0]])
  for s,xg,dy,rad in [('fl',.26,-.247,.083),('fr',-.26,-.247,.083),('rl',.26,.235,.132),('rr',-.26,.235,.132)]:
   wx,wy=spin(cx,cy,yaw,xg,dy);chairs.setdefault('night_side_'+s,[]).append([t,wx,wy,max(rad,rad+zz+dy*sin(radians(pitch))),-degrees(theta/rad),0,yaw])
 for k,q in chairs.items():p[k]=tr(*trk(q))
 for s,h in hold.items():grip(a['worker'],s,trk(h),[[0,.46],[4.4,.50],[6.85,.59],[10.2,.62],[11.3,.55],[D,.47]])
 # Nina never lowers the base of either paper face below 0.96 m.
 pages=[];hands=[];lamp=[];lightHand=[];direction=[]
 for t in T:
  x,y,e=at(a['nina']['root'],t);z=at(H,t)[0];xx,yy=spin(x,y,e,.185,-.275);tilt=at([(0,-13),(9.331,-19),(13,-27),(17.435,-23),(22,-31),(31,-18),(D,-18)],t)[0]
  pages.append([t,xx,yy,z,tilt,0,e]);px,py=spin(xx,yy,e,.047,.051);hands.append([t,px,py,z-.005,1])
  x,y,yaw=at(a['asya']['root'],t);lx,ly=spin(x,y,yaw,-.219,-.29);lz=at([(0,.96),(10,.98),(13,1),(15.3,1.20),(17.435,1.39),(20,1.44),(24,1.41),(31,1.16),(D,1.11)],t)[0]
  lamp.append([t,lx,ly,lz,6,0,yaw]);lightHand.append([t,lx,ly,lz-.021,1])
 p['night_nina_page']=tr(*trk(pages));grip(a['nina'],'l',trk(hands),[[0,.38],[17.435,.43],[D,.42]])
 p['night_hand_lamp']=tr(*trk(lamp));grip(a['asya'],'r',trk(lightHand),[[0,.52],[D,.54]])
 for k,t in [('night_window_w',5.67),('night_window_e',8.49)]:p[k]={'visible':[[0,1],[t-.029,1],[t+.014,0],[D,0]]}
 return a,p
def camera(a,p,s):
 f={
 'd':[(0,-2.08,5.65,2.94,27),(2.5,-3.14,5.50,1.24,28),(4.7,-2.08,5.64,2.86,27),(5.67,-2.08,5.64,2.86,27),(6.4,-2.08,5.64,2.67,27),(7.72,-3.51,3.54,.35,22),(9.331,-3.43,3.33,.31,22),(10.1,-3.44,3.35,.27,22),(11.7,-2.75,4.01,1.13,27),(13,-3.45,4.26,1.27,28),(15.8,-3.24,4.47,1.35,30),(17.435,-3.47,4.21,1.49,30),(21.2,-3.21,4.04,1.10,27),(24.6,-1.52,4.43,1.15,27),(29,-.12,4.79,1.33,25),(D,-.15,4.79,1.33,25)],
 'v':[(0,2.08,5.64,3.53,26),(2.6,3.40,5.91,1.14,26),(5.05,3.41,5.40,1.18,25),(7.6,2.08,5.64,3.51,25),(8.49,2.08,5.64,3.51,25),(9.331,4.31,3.01,1.16,28),(11.41,4.16,3.01,1.15,27),(13,4.08,3.05,1.10,26),(16,3.95,3.14,1.12,26),(17.435,3.94,3.28,1.24,26),(21,3.60,3.28,1.28,28),(24.5,2.87,3.58,1.18,26),(28,1.24,4.72,1.39,27),(32,.33,4.78,1.30,25),(D,.28,4.78,1.30,25)],
 'x':[(0,4.72,2.50,1.48,24),(13,4.51,2.50,1.48,24),(16,4.42,2.51,1.45,25),(17.435,4.41,2.52,1.49,26),(20,4.38,2.515,1.50,28),(22.6,4.41,2.51,1.48,28),(25,4.45,2.515,1.51,25),(28.7,4.30,2.51,1.39,26),(D,4.35,2.52,1.45,25)]}[s]
 role={'d':'denis','v':'vera','x':'asya'}[s];out=[]
 for t in sorted({i/2 for i in range(71)}|{q[0] for q in f}|{5.67,8.49,17.435}):
  x,y,_=at(a[role]['root'],t);tx,ty,tz,l=at(f,t);q=max(.00001,hypot(tx-x,ty-y));z={'d':1.556,'v':1.502,'x':1.504}[s]+.006*sin(t*1.72)
  if s=='d' and 15.75<=t<=19.75:
   tx,ty,_=at(a['timur']['root'],t);tz=1.56;l=25
  q=max(.00001,hypot(tx-x,ty-y))
  # Body-attached as authored, no free camera crossing the other doorway.
  offset=.19
  if s=='d':
   bend=at([(0,0),(6.45,0),(7.63,1),(10.25,1),(11.45,0),(D,0)],t)[0];offset+=.15*bend;z-=.157*bend
  reach=_look_past_gate(t) if s=='v' else 0
  out.append([round(v,5) for v in (t,x+offset*(tx-x)/q+.15*reach,y+offset*(ty-y)/q-.04*reach,z+.20*reach,tx,ty,tz,l)])
 return out
def make(root=ROOT,static=True):
 root=Path(root);gr={};a,p=perform()
 if static:build_static(root)
 for s in 'dvx':
  props=p.copy()
  if s=='v':props['night_nina_graph']=p['night_nina_page']
  # The backup is safe when no other character camera exists: do not mint or expose a healthy Asya from appearance alone.
  cast=[dict(role=r,model=V+MODELS[r]+'.glb',**({'when':{'eq':['state.'+r,'healthy']}} if r in ('asya','timur','nina') else {})) for r in a]
  cam=camera(a,props,s)
  for n,b,e in ([('01',0,13),('03',13,D)] if s=='d' else [('02',0,13),('04',13,D)] if s=='v' else [('90',13,D)]):
   url=V+'clips/ce08s01p'+n+'.json';write(root/url,dict(version=1,clock='shot',baked=True,duration=e-b,camera=window(cam,b,e),actors=window(a,b,e),props=window(props,b,e)))
   gr['E08.S01.P'+n]=dict(set='blackout_court',setup='measured',model=V+'e08_night_court.glb',dressing={'model':V+'e08_court_reels_'+s+'.glb'},cast=cast,clip=url)
 merge(root,'E08',dict(schema=1,shots=gr),gr)
if __name__=='__main__':make()
