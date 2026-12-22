"""One continuous civilian evacuation, E08.T01, ordinary safe route only.
Shared choreography, separate mounted lenses, separate per-window media tickets.
No unchosen outcome, private worksheet, tactics, sound or signatures in this visual take.
"""
from pathlib import Path
import argparse,struct,json
from math import sin,cos,pi,radians,degrees,hypot,atan2
from copy import deepcopy
from e08_night_court import ROOT,V,rolling,game,align,js,DOORS
from e08_court_reels import spin,perform as incoming
from e05_s04_transfer_open import stance,hands,write
from e04_reels import at
from e04_balance import bake
from e04_final_tracks import xform
from e02_street_reels import MODELS
from fit_actor07_e08_fringe import fit as fit_fringe,MODEL as TAKE_ACTOR
from e08_arm_handoff import steer as steer_free_handoff_arm, unwrap_page
D,VV,T,A,N,B,C,W,J='denis','vera','timur','asya','nina','adulta','adultb','worker','major'
SCOPE=[('Npre_Tpre',0,45),('Nsafe_Tpre',45,90),('Nsafe_Tsafe',90,135)]
# Keep the handover on the open side of the carriers instead of between
# a foreground canopy post and their bodies. World metres, same story beats.
HANDOFF_SHIFT=[(52.5,0,0,0),(55,-.02,-.13,.015),
               (57,-.06,-.25,.017),(61.5,-.04,-.15,.012),(64.8,0,0,0)]

O=(0,0,0)
PATHS={
 D:[(4.0,-1.47,4.50,76),(9.0,-1.51,4.73,44),(15,-1.64,4.72,-81),(22,-1.57,4.64,-71),(29,-1.53,4.43,-96),(38,-1.32,4.49,-87),(45,-1.29,4.53,-90),(49,-1.25,4.53,-97),(55,-1.13,4.60,145),(61,-1.41,4.78,-110),(69,-1.65,4.74,-92),(78,-1.52,4.45,-80),(85,-1.63,4.46,-91),(90,-1.65,4.47,-91),(95,-1.67,4.53,-92),(101,-1.52,4.66,-122),(109,-1.11,4.83,71),(118,-1.18,4.54,104),(122,-1.43,4.32,103),(126,-1.40,4.31,90),(131,-1.20,4.52,84),(135,-1.20,4.52,84)],
 VV:[(4,1.37,4.13,-121),(10,1.31,4.13,-108),(15,1.34,4.38,91),(22,1.39,4.52,103),(29,1.23,4.62,120),(37,1.02,4.67,111),(45,.96,4.62,113),(50,.94,4.61,109),(55,1.12,4.34,120),(61,1.26,4.08,105),(68,1.34,3.90,107),(76,1.45,3.69,103),(82,1.49,3.42,-54),(90,1.61,3.40,-61),(96,1.54,3.46,-68),(102,1.51,3.59,-104),(109,1.46,3.51,-102),(116,1.43,3.62,-108),(121,1.42,3.77,-113),(127,1.37,4.08,-107),(131,1.35,4.07,-104),(135,1.35,4.07,-104)],
 T:[(1.7,-2.30,4.25,15),(3.4,-2.43,4.13,17),(5,-2.55,4.21,-60),(10,-2.42,4.45,142),(14,-2.75,4.52,151),(17,-3.04,4.69,158),(22,-3.16,4.83,156),(29,-3.21,5.10,169),(36,-3.17,5.13,156),(45,-3.13,5.105,110),(50,-3.16,5.13,85),(58,-3.11,5.16,98),(62,-3.04,5.04,74),(66,-2.95,4.89,37),(70,-2.95,4.63,20),(76,-2.87,4.36,47),(82,-2.68,4.15,59),(86,-2.54,3.88,71),(90,-2.54,3.88,71),(94,-2.53,3.86,85),(99,-2.50,4.07,137),(103,-2.47,4.42,150),(108,-2.34,4.66,105),(113,-1.94,4.86,98),(119,-1.51,5.06,94),(123,-.98,5.12,83),(129,-.50,4.82,106),(133,-.43,4.68,111),(135,-.43,4.68,111)],
 A:[(3.35,3.35,3.94,-47),(9.2,3.57,4.08,-68),(14.6,3.71,4.21,-108),(20.3,3.66,4.48,-123),(25.1,3.65,4.64,-133),(31.8,3.80,4.67,-134),(37.4,3.76,4.73,-100),(45,3.85,4.74,-101),(49,4.04,4.86,-106),(54,4.11,4.92,-111),(60,4.10,4.84,-102),(66,3.98,3.87,-98),(70,3.54,3.86,-93),(73,2.95,3.82,-83),(79,2.95,3.49,-88),(85,2.66,3.51,-91),(90,2.49,3.53,-88),(96,2.42,3.60,-90),(102,2.41,3.64,-99),(108,2.39,3.36,-106),(112,1.91,3.12,-101),(118,1.18,3.23,-119),(122,.82,3.68,-116),(128,.69,4.18,-122),(132,.54,4.31,-113),(135,.54,4.31,-113)],
 N:[(3.8,2.74,4.20,158),(8.2,2.77,4.51,160),(13.8,2.84,4.79,174),(19,3.07,4.994,174),(24.5,3.12,5.096,162),(32,3.17,5.126,166),(38,3.18,5.123,159),(45,3.17,5.120,23),(48,3.10,4.99,2),(51.2,3.08,4.82,10),(54.6,3.021,4.55,17),(58.2,3.00,4.23,8),(63.4,2.78,4.22,-83),(69,2.58,4.22,-83),(75.2,2.40,4.08,-79),(82,2.25,4.14,-111),(90,2.19,4.33,142),(98,2.17,4.43,163),(106,2.21,4.59,154),(111,2.22,4.67,90),(117,2.22,4.86,-20),(122,2.19,4.64,-68),(126,2.11,4.14,-48),(129,2.03,3.61,-41),(132,1.56,3.48,-82),(134,1.19,3.54,-97),(135,1.19,3.54,-97)],
 J:[(9.4,1.56,4.91,-30),(17,1.42,5.06,-45),(28,1.36,5.14,-22),(38,1.33,5.13,-18),(45,1.30,5.11,-19),(51,1.29,5.06,-43),(60,1.51,5.02,-40),(73,1.55,5.12,-29),(88,1.52,5.19,-34),(96,1.49,5.16,-46),(111,1.39,5.12,-28),(126,1.29,5.08,-25),(135,1.29,5.08,-25)],
 W:[(7,1.626,2.38,28),(16,1.50,2.44,21),(26,1.32,2.51,14),(32,1.18,2.56,8),(45,1.15,2.62,5),(54,1.12,2.62,3),(66,1.03,2.58,1),(82,.81,2.60,-13),(94,.66,2.58,-11),(110,.56,2.59,20),(123,.54,2.52,34),(135,.54,2.52,34)],
 B:[(4.3,-4.99,3.66,-114),(10,-4.54,3.82,-110),(17,-4.13,4.05,-114),(28,-3.95,4.08,-121),(38,-3.86,4.22,-138),(45,-3.81,4.42,-144),(54,-3.79,4.56,-151),(60,-3.87,4.69,-160),(69,-3.77,4.70,-160),(76,-3.78,4.83,-155),(85,-3.78,5.04,-157),(90,-3.76,5.066,-163),(99,-3.59,5.177,-121),(105,-3.11,5.333,3),(109,-3.05,5.13,2),(114,-2.99,4.70,22),(119,-2.57,4.52,88),(124,-2.23,3.96,86),(129,-1.77,3.60,74),(132,-.68,3.45,79),(135,-.05,3.45,12)],
 C:[(7,4.42,2.48,-144),(17,4.16,2.92,-140),(26,3.89,3.39,-135),(35,3.63,3.89,-156),(45,3.66,4.13,-154),(52,3.61,4.28,-116),(55,3.60,4.30,-108),(59,3.48,4.00,-99),(63,3.60,3.67,-83),(71,3.51,3.32,-97),(83,3.32,3.21,-132),(99,3.11,3.23,-125),(111,2.90,3.20,-128),(123,2.68,2.98,-128),(131,2.31,2.84,-132),(135,2.31,2.84,-132)]}
# A short step along the open side of the handover, without changing the
# outgoing blocking. Foot targets are joined on a landing, not slid on paving.
TRANSFER_ROOT={55:(3.46,4.05),59:(3.44,3.89)}
REJOIN={'l':(62.3,62.733333,62.4),'r':(61.833333,62.266667,62.866667)}
META1={T:[(1.5,6,9,0),(7.5,4,-8,0),(18.3,12,5,1),(26,3,9,-2),(36,12,-11,0),(42,8,7,0),(45,12,6,1)],A:[(4,4,-11,0),(9,9,10,1),(16.4,6,-3,0),(28,14,9,0),(36.7,10,-16,1),(45,12,6,1)],N:[(2,7,-4,0),(10,14,2,1),(17,19,-6,0),(26,4,-12,1),(34,21,6,0),(41.1,16,-7,0),(45,14,9,0)]}
def roundrows(rows):
 return [[round(x,6) for x in q] for q in rows]
def tail(v):
 return [0,*v[-1][1:]]
def anglepath(p):
 out=[]
 for t,x,y,a in p:
  if out:a=out[-1][3]+(a-out[-1][3]+180)%360-180
  out.append([t,x,y,a])
 return out
def hground(x,y):
 for dx,dy in DOORS.values():
  if abs(x-dx)<.724:
   if y>=dy+.443:return .184
   for i in [3,2,1,0]:
    if y>=dy-.331+i*.212:return (i+1)*.046
 return 0
def level(x,y): # pelvis follows the short rise smoothly between known physical treads
 return max((min(.184,max(0,(y-dy+.332)*.23)) for dx,dy in DOORS.values() if abs(x-dx)<.72),default=0)
def rejoin_feet(a, stock_root, start):
 stock=bake({'root':stock_root},135,start)
 for side,(lift,land,match) in REJOIN.items():
  local=a['feet'][side]; original=stock[side]
  goal=next(q[1:] for q in original if q[0]==match)
  assert goal[2]==.074
  landing=next(q[1:] for q in local if q[0]==land)
  assert landing[2]==.074 and any(q[0]==lift and q[3]==.074 for q in local)
  approach=[]
  for t,x,y,z in local:
   if t>land:break
   f=max(0,min(1,(t-lift)/(land-lift)));f=f*f*(3-2*f)
   approach.append([t,round(x+(goal[0]-landing[0])*f,5),
                    round(y+(goal[1]-landing[1])*f,5),z])
  a['feet'][side]=approach+[q for q in original if q[0]>max(land,match)]

def shape_a(a,prev,r,i,stock_root):
 a['costume']=prev.get('costume','everyday') if r in (B,C,W) else None
 if a['costume'] is None:del a['costume']
 start={s:tuple(rr[-1][1:]) for s,rr in prev['feet'].items()}
 bake(a,135,start)
 if r==C:rejoin_feet(a,stock_root,start)
 feet={}
 for s,v in a['feet'].items():
  feet[s]=[v[0]]+[[t,x,y,round(z+hground(x,y),6)] for t,x,y,z in v[1:]]
 a['feet']=feet
 k=sorted({x[0] for x in a['root']}|{t for t in (44.7,45,45.3,89.7,90,90.3)})
 a['elevation']=roundrows([(t,level(*at(a['root'],t)[:2])) for t in k])
def body(old):
 a={}
 for i,(r,prev) in enumerate(old.items()):
  stock=anglepath([tail(prev['root'])]+PATHS[r]);root=stock
  if r==C:root=[[t,*TRANSFER_ROOT.get(t,(x,y)),a] for t,x,y,a in stock]
  neck=[tail(prev['neck']),*META1.get(r,[(4,2,5-i,1),(13,8,-9+i,.5),(23,3,7,0),(30,14,-4,1),(38,6,-4,-1),(45,8,2-i,0)]),
   (49,10,7-i,1),(53,18,-8+i,0),(57,21,5-i,1),(61,14,5,0),(67,9,-8,1),(71,4,10-i,0),(76,8,3,-1),(83,6,11-i,0),(90,8,-6+i,1),
   (94,8,1-i,0),(100,7,-7+i,-1),(106,12,7,0),(111,10,-7,0),(116,13,9-i,0),(121,7,2,1),(127,11,4-i,0),(132,6,-2,0),(135,4,1-i,0)]
  spine=[tail(prev['spine']),(4,5,1,0),(16,4,2,0),(20,9,1,0),(25,4,-2,1),(33,8,1,0),(39,7,0,-1),(45,6,1,0),(49,7,-2,0),(55,9,1,1),(58,11,0,0),(60,5,-2,0),(72,3,3,1),(80,6,-3,0),(90,5,-1,0),(94,5,-3,0),(98,7,1,1),(108,5,0,0),(113,6,2,0),(119,8,-1,1),(130,4,1,0),(135,4,0,0)]
  drop=[(0,0),(13,-.023),(22,-.019),(44,-.027),(45,-.027),(49,-.021),(55,-.043),(59,-.036),(67,-.013),(73,-.018),(90,-.027),(95,-.023),(109,-.007),(120,-.028),(135,0)]
  a[r]=stance(r,root,neck,spine,drop);shape_a(a[r],prev,r,i,stock)
 return a
def dpt(a,r,t,u,v,z):
 x,y,yaw=at(a[r]['root'],t);px,py=spin(x,y,yaw,u,v);return(px,py,z+at(a[r]['elevation'],t)[0],yaw)
def local_world(p,u,v,z):
 x,y,h,rx,ry,rz,*_=p;cx,cy=spin(x,y,rz,u,v*cos(radians(rx))-z*sin(radians(rx)))
 return cx,cy,h+v*sin(radians(rx))+z*cos(radians(rx))
def prop(x,y,z,rx=0,ry=0,rz=0):
 return x,y,z,rx,ry,rz
def lampkit(root):
 w=rolling('x')
 for q in ['night_window_w','night_window_e']:del w.mesh[q]
 # A real blank backing, angular plaque and its thin stamped layer share a neutral physical substrate.
 w.mat('subframe','445456',.65,.18);w.mat('raised','a5a892',.82,0);w.mat('oxidized','60594b',.85,0)
 name='take_old_sign';x,y,z=-2.622,5.212,1.322
 w.box(name,'subframe',(x,y+.015,z),(.259,.044,.162));w.box(name,'raised',(x,y-.012,z),(.240,.013,.141))
 for i in range(13):
  xx=x-.106+i*.016;w.box(name,'oxidized',(xx,y-.020,z-.046+(.012*sin(i*1.41))),(.013,.002,.003))
 for k in (-1,1):w.tube(name,'subframe',(x+k*.095,y-.019,z+.049),(x+k*.095,y-.025,z+.049),.004,10)
 # Dry tripod to set Asya's active light down after the last person has crossed;
 # emitter follows that exact lamp, without ever restoring the windows.
 name='take_lamp_dock';x,y=-.021,4.00
 w.tube(name,'subframe',(x,y,.012),(x,y,.99),.011,12)
 for dx,dy in ((.09,.063),(-.079,.066),(-.009,-.092)):w.tube(name,'subframe',(x,y,.167),(x+dx,y+dy,.012),.0091,8)
 # A weathered, flush threshold insert and writing pencil are everyday visible
 # set furniture in all takes. The pencil starts on the actual moving sheet.
 w.mat('pencilwood','c3ac75',.80,0);w.mat('pencillack','857445',.54,.02);w.mat('graphite','44424b',.46,.12)
 w.mat('silltimber','625749',.91,0);w.mat('sillgrain','797165',.88,0);w.mat('sillrim','3e3930',.85,.06)
 n='take_sill_board';sx,sy=3.19,4.775
 w.box(n,'silltimber',(sx,sy,.009),(.537,.196,.016))
 for i in range(7):
  yy=sy-.077+i*.023
  w.tube(n,'sillgrain',(sx-.254+(.034 if i%2 else 0),yy,.017),(sx+.20+(i%3)*.016,yy+(i%3-1)*.006,.017),.0014,6)
 for dx in (-.239,.239):
  w.tube(n,'sillrim',(sx+dx,sy+.070,.0155),(sx+dx,sy+.070,.018),.005,8)
 n='take_graphite';x,y,z=-.052,-.014,.007
 w.tube(n,'pencillack',(x,y,z),(x+.116,y+.016,z),.0044,6)
 w.tube(n,'pencilwood',(x+.116,y+.016,z),(x+.127,y+.0175,z),.0044,6,.0012)
 w.tube(n,'graphite',(x+.127,y+.0175,z),(x+.130,y+.018,z),.0012,6,.0003)
 # A small folded seam fragment. It is not shared dressing and must never
 # appear on outcomes whose performances do not request the physical node.
 w.mat('jacket_edge','39454a',.91,.02);w.mat('jacket_weft','657074',.86,0)
 n='take_cloth_edge'
 for i in range(7):
  for j in range(5):
   def edge(ii,jj):
    u=ii/7;v=jj/5
    return ((u-.5)*.069+.011*sin(v*pi),-.012+v*.061,.010*sin(pi*u)*sin(v*pi)-.031*v-.006*sin(pi*u*2)*v)
   w.quad(n,'jacket_edge',edge(i,j),edge(i+1,j),edge(i+1,j+1),edge(i,j+1))
   w.quad(n,'jacket_edge',edge(i,j+1),edge(i+1,j+1),edge(i+1,j),edge(i,j))
 for j in range(5):w.tube(n,'jacket_weft',edge(1,j),edge(1,j+1),.001,7)
 for i in range(7):
  x,y,z=edge(i+1,5)
  w.tube(n,'jacket_weft',(x,y,z),(x+.002*sin(i),y+.004+i%3*.002,z-.002),.00075,6)
 path=root/(V+'e08_take_props.glb');w.emit(path)
 raw=path.read_bytes();n=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+n]);b=raw[20+n:]
 next(x for x in g['nodes'] if x['name']=='take_cloth_edge')['extras']={'stageGrantOnly':True}
 page=next(x for x in g['nodes'] if x['name']=='night_nina_page')
 pencil=next(i for i,x in enumerate(g['nodes']) if x['name']=='take_graphite')
 page.setdefault('children',[]).append(pencil);g['scenes'][g['scene']]['nodes'].remove(pencil)
 lights=[dict(type='spot',color=[.70,.83,.97],intensity=12.8,range=4.7,spot={'innerConeAngle':.238,'outerConeAngle':.564})]
 k=len(g['nodes']);parent=next(x for x in g['nodes'] if x['name']=='night_hand_lamp');parent['children']=[k]
 # glTF -Z along Blender +Y; rotate 180 degrees vertically to point down local -Y toward the scene.
 g['nodes'].append(dict(name='night_hand_lamp_emitter',translation=game((0,-.099,0)),rotation=[0,1,0,0],extensions={'KHR_lights_punctual':{'light':0}}))
 g['extensionsUsed']=['KHR_lights_punctual'];g['extensions']={'KHR_lights_punctual':{'lights':lights}}
 j=align(js(g),b' ');path.write_bytes(struct.pack('<III',0x46546c67,2,20+len(j)+len(b))+struct.pack('<II',len(j),0x4e4f534a)+j+b)
 from e08_plaque_support import fit as mount_west_plaque
 mount_west_plaque(path,path)

def score(a,old,p0):
 times=sorted({j*.30 for j in range(451)}|{0,26,45,50,53,54,55,56,56.9,57.6,58.4,59.1,60,90,109,127,135})
 p={};page={};lamp={};chair={};wheels={q:{} for q in ('fl','fr','rl','rr')};handsN=[];handsC=[];handsA=[];handsW={s:[] for s in 'lr'}
 def carry(r,t,u,v,h,pitch):x,y,z,rz=dpt(a,r,t,u,v,h);return prop(x,y,z,pitch,0,rz)
 chairseed=p0['night_empty_chair']['transform'][-1][1:]
 spins={q:p0['night_side_'+q]['transform'][-1][4] for q in wheels}
 last=None
 # Lamp and trolley are physically identical to the last frame of S01, only the light cut differs.
 for t in times:
  if t==0:
   pg=p0['night_nina_page']['transform'][-1][1:];lp=p0['night_hand_lamp']['transform'][-1][1:];cp=chairseed
  else:
   n=carry(N,t,.185,-.275,at([(0,1.10),(22,1.16),(41,1.18),(45,1.15),(50,1.10),(55,1.113),(60,1.107),(135,1.107)],t)[0],-18)
   c=carry(C,t,-.164,-.257,at([(0,1.09),(57,1.093),(61,1.077),(122,1.08),(135,1.074)],t)[0],-19)
   f=at([(0,0),(56,0),(58.4,1),(135,1)],t)[0]
   pg=tuple(x+(y-x)*f for x,y in zip(n,c))
   if t>56 and t<58.4:pg=(pg[0],pg[1],pg[2]+.019*sin(f*pi),pg[3],pg[4],n[5]+((c[5]-n[5]+180)%360-180)*f)
   dx,dy,dz=at(HANDOFF_SHIFT,t)
   pg=(pg[0]+dx,pg[1]+dy,pg[2]+dz,*pg[3:])
   j=at([(0,6),(15,11),(31,17),(45,15),(54,6),(63,-2),(72,14),(84,24),(90,19),(105,10),(114,7),(123,8),(130,20),(135,20)],t)[0]
   lp=carry(A,t,-.219,-.29,at([(0,1.11),(14,1.26),(24,1.33),(40,1.23),(50,1.14),(77,1.23),(90,1.24),(104,1.156),(117,1.15),(128,1.096),(135,1.096)],t)[0],j)
   x,y,_,rz=dpt(a,W,t,0,-.696,0)
   cp=prop(x,y,0,0,0,rz)
  page[t]=pg;lamp[t]=lp;chair[t]=cp
  px,py,pz=local_world(pg,.052,.044,-.004);cx,cy,cz=local_world(pg,.061,-.028,-.004)
  # Only the one neutral paper transfers. Recipient and carrier come to different real solid edges.
  w1=at([(0,1),(55.3,1),(57.6,1),(58.22,0),(135,0)],t)[0]
  w2=at([(0,0),(54.8,0),(56.4,1),(135,1)],t)[0]
  if t>=58.4:px,py,pz,_=dpt(a,N,t,.18,-.21,1.064)
  if t<54.8:cx,cy,cz,_=dpt(a,C,t,-.166,-.22,1.027)
  handsN.append((t,px,py,pz,w1,.42 if t<57.65 else .23));handsC.append((t,cx,cy,cz,w2,.38 if t>55 else .16))
  handsA.append((t,lp[0],lp[1],lp[2]-.021,1,.54))
  for s,dx in [('l',.259),('r',-.259)]:
   wx,wy,_=local_world(cp,dx,.303,.99);handsW[s].append((t,wx,wy,.99,1,.50))
  if last:
   dl=hypot(cp[0]-last[0],cp[1]-last[1]);
  else:dl=0
  last=cp
  for s,dx,dy,rad in [('fl',.26,-.247,.083),('fr',-.26,-.247,.083),('rl',.26,.235,.132),('rr',-.26,.235,.132)]:
   if t==0:wheels[s][t]=p0['night_side_'+s]['transform'][-1][1:];continue
   spins[s]-=degrees(dl/rad)
   wx,wy,wz=local_world(cp,dx,dy,rad);wheels[s][t]=prop(wx,wy,wz,spins[s],0,cp[5])
 for r,s,pts in [(N,'l',handsN),(C,'r',handsC),(A,'r',handsA),(W,'l',handsW['l']),(W,'r',handsW['r'])]:
  if s in old[r].get('hands',{}):
   h=old[r]['hands'][s];pts[0]=(0,*h['keys'][-1][1:],h['grip'][-1][1])
  hands(a[r],s,roundrows(pts))
 for n,peg in [('night_nina_page',page),('night_hand_lamp',lamp),('night_empty_chair',chair),*[(f'night_side_{s}',q)for s,q in wheels.items()]]:
  p[n]=xform(O,*roundrows((t,*v) for t,v in peg.items()))
 # Independent signals and physical turn reactions, never selecting an answer in the shot.
 for r,side,yy in ((D,'l',.167),(VV,'r',-.152),(T,'r',-.17),(J,'r',-.169),(B,'l',.17),(C,'l',.164)):
  keys=[(0,*dpt(a,r,0,yy,-.12,.99)[:3],.22,.13)]
  seq=[(6,.12,1.116,.44),(16,.24,1.172,.62),(23,.20,1.109,.45),(29,.27,1.166,.66),(38,.14,1.10,.34),(45,.13,1.077,.41),(50,.17,1.161,.49),(55,.20,1.138,.65),(61,.22,1.091,.52),(69,.15,1.106,.42),(75,.12,1.08,.32),(81,.19,1.172,.58),(90,.15,1.069,.40),(94,.19,1.102,.52),(104,.21,1.152,.62),(110,.21,1.181,.55),(115,.17,1.144,.48),(122,.24,1.123,.54),(128,.17,1.09,.45),(135,.134,1.042,.32)]
  for t,g,z,b in seq:
   px,py,pz,_=dpt(a,r,t,yy,-g,z-(.026 if r==VV else 0));keys.append((t,px,py,pz,b,.17+b*.16))
  hands(a[r],side,roundrows(keys))
 steer_free_handoff_arm(a[C])
 unwrap_page(p['night_nina_page']['transform'])
 return p
def camera(a,p,ch):
 r=T if ch=='m' else A
 # Independently choreographed gaze vectors, anchored physically forward on that carrier.
 focus={
  'm':[(0,-3.17,4.82,1.50,24),(5,-3.35,4.78,1.08,23),(9,-2.94,4.84,1.32,26),(14,-2.65,5.04,1.25,25),
    (20,-2.66,5.22,1.32,28),(26,-2.51,5.40,1.34,27),(34,-2.12,4.85,1.34,25),(40,-1.56,4.65,1.46,24),(45,-1.56,4.63,1.51,24),
    (50,-1.70,4.66,1.38,26),(54,2.80,4.54,1.33,22),(58,2.98,4.28,1.16,22),(64,2.65,4.08,1.31,24),(69,-2.61,5.212,1.322,30),(74,-2.62,5.212,1.32,29),(79,-2.34,4.99,1.05,24),(85,-1.65,4.50,1.37,27),(90,-1.29,4.55,1.33,24),
    (96,-1.74,4.43,1.45,25),(103,-3.27,5.19,1.42,28),(109,-3.06,5.08,1.53,27),(114,-2.93,4.63,1.45,27),(119,-2.52,4.50,1.54,25),(125,-2.01,3.84,1.46,25),(129,-.85,3.52,1.32,26),(135,.31,3.50,1.37,25)],
  'r':[(0,3.25,4.96,1.19,24),(4,3.26,4.91,1.26,25),(10,3.22,4.91,1.28,25),(15,3.16,5.11,1.29,24),(20,3.15,5.09,1.55,25),
    (27,3.15,5.35,1.58,24),(33,3.19,5.19,1.57,25),(40,3.20,5.10,1.54,25),(45,3.14,5.12,1.30,25),(50,3.08,4.86,1.36,26),
    (54,3.19,4.38,1.24,25),(56,3.27,4.44,1.16,25),(59,3.36,4.26,1.15,25),(64,3.08,3.85,1.34,26),(70,2.71,4.28,1.38,23),(78,1.42,4.15,1.31,25),(84,1.88,4.13,1.38,23),(90,1.64,4.03,1.32,24),
    (96,1.59,4.47,1.38,24),(103,-1.09,4.79,1.41,25),(109,-2.74,4.86,1.52,27),(114,-2.91,4.62,1.43,26),(119,-2.49,4.39,1.49,25),(125,-1.43,3.74,1.42,25),(130,-.48,3.47,1.27,24),(135,-.11,3.47,1.36,24)]}[ch]
 height=1.505 if ch=='r' else 1.552
 ts=sorted({j*.30 for j in range(451)}|{45,90,109,127,135}|{q[0] for q in focus})
 for t in ts:
  x,y,yaw=at(a[r]['root'],t);tx,ty,tz,mm=at(focus,t);q=hypot(tx-x,ty-y)
  _,_,bend=at(a[r]['neck'],t)
  # Shallow physical breath and small roll. No video cut, teleport, cross-eye or path switch at scene boundaries.
  if q<.38:tx,ty=spin(x,y,yaw,0,-.56);q=hypot(tx-x,ty-y)
  shift=.287 if ch=='m' else .282
  z=height+at(a[r]['elevation'],t)[0]+at(a[r]['drop'],t)[0]*.15
  yield [t,x+shift*(tx-x)/q,y+shift*(ty-y)/q,z,tx,ty,tz,mm]
def sliceall(v,lo,hi,linear=False):
 if isinstance(v,dict):return {k:sliceall(q,lo,hi,linear or k in ('hands','feet','drop','elevation')) for k,q in v.items()}
 if not isinstance(v,list):return v
 def boundary(t):
  if linear:
   for a,b in zip(v,v[1:]):
    if a[0]<=t<=b[0]:
     f=(t-a[0])/(b[0]-a[0]);return [round(x+(y-x)*f,6) for x,y in zip(a[1:],b[1:])]
  return at(v,t)
 return [[lo,*boundary(lo)],*[q for q in v if lo<q[0]<hi],[hi,*boundary(hi)]]
def bake_take(root=ROOT,activate=False,parts=None):
 root=Path(root);lampkit(root)
 fit_fringe(root/(V+'actor07.glb'),root/TAKE_ACTOR)
 from e08_take_surface import finish as finish_take_surface
 finish_take_surface(root/TAKE_ACTOR,root/TAKE_ACTOR)
 old,p0=incoming();a=body(old);p=score(a,old,p0);rr={}
 for ch in 'mr':
  sid='E08.T01.'+ch.upper()
  cast=[{'role':r,'model':TAKE_ACTOR if r==T else V+MODELS[r]+'.glb'} for r in a]
  record={'set':'blackout_court','setup':'measured','model':V+'e08_night_court.glb','dressing':{'model':V+'e08_take_props.glb'},'cast':cast,'variantOnly':True,'performances':{}}
  c=list(camera(a,p,ch))
  for idx,(variant,lo,hi) in enumerate(SCOPE,1):
   if parts and idx not in parts:continue
   name=V+f'clips/e08_t01_{ch}_{idx}.json'
   plan={'version':1,'clock':'take','baked':True,'duration':135,
     'camera':roundrows(sliceall(c,lo,hi)),'actors':sliceall(a,lo,hi),'props':sliceall(p,lo,hi)}
   write(root/name,plan)
   record['performances'][variant]={'clip':name}
  rr[sid]=record
 if activate:
  source=root/'art/catalog.json';b=json.loads(source.read_text())
  for n,m in rr.items():
   if n in b['shots']:
    prev=b['shots'][n]['performances']
    b['shots'][n]={**m,'performances':{**prev,**m['performances']}}
   else:b['shots'][n]=m
  write(source,b)
 return rr
if __name__=='__main__':
 arg=argparse.ArgumentParser();arg.add_argument('--root',type=Path,default=ROOT);arg.add_argument('--activate',action='store_true');arg.add_argument('--parts',nargs='*',type=int);q=arg.parse_args();bake_take(q.root,q.activate,q.parts)
