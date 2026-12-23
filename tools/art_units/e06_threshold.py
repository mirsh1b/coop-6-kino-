"""E06.S04 common threshold (23–33 s), ordinary R3 continuity. Timing is local
0–10 s. Doors, real folding stretcher and its escorts clear the damp entrance
before the last curled mat strip is pressed down. Each camera keeps its own information."""
from pathlib import Path
from math import sin,cos,pi,radians,degrees,hypot,atan2
from e06_two_carriers import equipment, movements, cameras, WHEELS
from e06_relief_square import ROOT,V,printed,drizzle
from e02_street_reels import MODELS,rig,hand,tr,write
from e04_balance import bake
from e04_reels import at
from e06_relief_walk import bounded_linear
from merge_unit import write as merge

D=10
T=sorted({i*.125 for i in range(81)}|{7.35,8.15,8.8,9.18})
def kit(side):
 m=equipment();n='transfer_litter'
 for c,col,rough,metal in [('cotcloth','738889',.96,0),('cothem','96a7a5',.90,0),('pillow','b8b2a1',.98,0),('maple','a59479',.83,0),('safetyedge','ab976e',.69,.13),('diode_on','a8c59d',.32,.11),('leatherette','575e59',.89,0)]:m.mat(c,col,rough,metal)
 for j in [-1,1]:
  x=.245*j;m.tube(n,'rail',(x,-.73,.769),(x,.73,.769),.018,14)
  for y in [-.67,.67]:m.tube(n,'rubber',(x,y-.068,.769),(x,y+.068,.769),.024,14)
  for y in [-.48,.48]:
   m.tube(n,'steel',(x,y,.724),(x,-.45*y,.175),.019);m.tube(n,'rim',(x,.45*y,.176),(x,-y,.724),.014)
  m.tube(n,'rail',(x,-.54,.168),(x,.54,.168),.021)
 for j in range(12):
  y=-.55+j*.093;yy=y+.093
  for i in range(8):
   x=-.245+i*.06125;xx=x+.06125
   def p(x,y):return x,y,.764-.052*(1-(x/.245)**2)+.004*sin(23*y+3*x)
   m.quad(n,'cothem' if i in (0,7) else 'cotcloth',p(x,y),p(xx,y),p(xx,yy),p(x,yy))
 for j in range(8):
  y=.19+j*.032;yy=y+.032
  for i in range(12):
   x=-.180+i*.030;xx=x+.030
   def p(x,y):return x,y,.756+.054*(1-(abs(x)/.193)**3)*(1-(abs(y-.315)/.14)**4)
   m.quad(n,'pillow',p(x,y),p(xx,y),p(xx,yy),p(x,yy))
 for j in [-1,1]:
  for k in [-1,1]:
   n2=f'litter_w_{int(j>0)}{int(k>0)}';m.tube(n2,'rubber',(-.024,0,0),(.024,0,0),.079,18);m.tube(n2,'rim',(-.026,0,0),(.026,0,0),.039,16)
   m.box(n,'steel',(j*.245,k*.52,.122),(.040,.024,.098))
 # Left-hand leaf hinges at the right side doorway; fully open leaf folds along jamb, leaving the full lane free.
 n='shelter_inner_leaf';m.box(n,'enamel',(.351,0,1.255),(.70,.038,2.50));m.box(n,'glass',(.35,-.021,1.57),(.57,.011,1.29));m.box(n,'skincream',(.35,-.022,.471),(.576,.013,.78));m.box(n,'steel',(.57,-.085,.99),(.129,.038,.020))
 # Wet ribbed mat with a separate curling corner whose strip angle is driven physically.
 m.box('wet_pad_fixed','rubber',(3.46,5.87,.012),(.98,.56,.019))
 for j in range(18):m.box('wet_pad_fixed','rail',(3.0+j*.053,5.87,.023),(.012,.51,.003))
 for k in range(5):
  name='wet_pad_tip_'+str(k);m.box(name,'rubber',(-.015,0,0),(.030,.54,.020))
  m.box(name,'rail',(-.019,0,.011),(.005,.51,.003))
 # Locking rack with two separate lined docks. Each small body camera is picked up by its own grip.
 n='shelter_camera_rack';m.box(n,'black',(1.18,5.70,.761),(.57,.29,.04))
 for x in [.952,1.409]:
  for y in [5.59,5.81]:m.tube(n,'rail',(x,y,.026),(x,y,.741),.018,8)
 for x in [1.01,1.33]:
  m.box(n,'leatherette',(x,5.69,.804),(.140,.117,.054));m.box(n,'steel',(x,5.744,.84),(.14,.013,.116))
 for i in range(2):
  n=f'dock_cam_{i+1}';m.box(n,'black',(0,0,0),(.066,.043,.095));m.tube(n,'rail',(0,-.021,.024),(0,-.028,.024),.017,12);m.tube(n,'glass',(0,-.029,.024),(0,-.032,.024),.012,12);m.box(n,'rubber',(0,-.024,-.024),(.046,.008,.014))
 # Physical cues remain role-local. Denis's clock is a real 20:16 stamped unit face, not a second editable choice or a foreign cue.
 if side=='d':
  printed(m,'d_timeface',[('20:16',86,162)],(192,202,182),(49,62,60),size=(480,300))
  m.quad('d_timeface','d_timeface',(.916,5.537,.766),(1.110,5.537,.766),(1.110,5.537,.859),(.916,5.537,.859),[(0,1),(1,1),(1,0),(0,0)])
 else:
  m.box('v_batt_base','black',(1.38,5.574,.850),(.121,.068,.14));m.box('v_batt_lamp','diode_on',(0,0,0),(.024,.006,.010))
 return m

def produce():
 source,old=movements();roots={r:tuple(v['root'][-1][1:]) for r,v in source.items()}
 paths={
 'gleb':[(0,*roots['gleb']),(.65,.46,4.42,99),(1.88,1.37,4.48,87),(2.7,1.85,4.74,115),(3.55,2.52,5.25,124),(4.20,2.89,5.73,153),(5.10,2.93,6.17,-165),(5.65,2.88,6.48,-138),(8.2,2.89,6.46,-133),(10,2.89,6.45,-130)],
 'marina':[(0,*roots['marina']),(.7,.41,5.75,40),(2.3,1.12,6.08,101),(3.60,1.83,5.54,89),(4.7,2.23,6.16,79),(5.9,2.46,6.06,71),(7.2,2.77,5.77,82),(8.3,2.81,5.78,91),(10,2.82,5.79,92)],
 'vera':[(0,*roots['vera']),(1.2,-1.84,5.57,106),(2.7,-.90,5.86,94),(4.4,.15,5.79,67),(5.8,.80,5.46,128),(6.8,1.07,5.31,160),(8.7,1.20,5.32,177),(10,1.32,5.31,179)],
 'denis':[(0,*roots['denis']),(1.3,-1.68,4.07,94),(3.2,-.63,3.98,98),(4.7,-.26,4.09,99),(6.1,-.15,4.30,103),(7.7,-.16,4.60,111),(8.8,-.19,4.83,109),(10,-.19,5.06,120)],
 'older':[(0,*roots['older']),(2.0,-2.36,3.98,49),(4.7,-1.43,3.44,65),(7.1,-.60,3.03,66),(10,.38,2.46,52)],
 'archivist':[(0,*roots['archivist']),(2,-3.56,4.85,52),(4.7,-2.50,4.55,53),(7.2,-1.72,3.81,52),(10,-.75,3.36,68)]
 }
 move=[(0,3.45,6.47),(2.0,3.45,6.47),(3.4,3.46,6.38),(4.7,3.47,6.04),(5.9,3.45,5.61),(7.3,3.39,4.97),(8.5,3.34,4.60),(10,3.31,4.38)]
 a={};p={n:tr((0,*d['transform'][-1][1:7]),(10,*d['transform'][-1][1:7])) for n,d in old.items() if n.startswith('handoff_')}
 p.update(drizzle(156,10))
 for i in range(3):p['shelter_canopy_'+str(i+1)]={'morph':{'spread':[[0,1],[10,1]]}};p['shelter_runner_'+str(i+1)]=tr((0,1.24+.90*i,1.43+.20*i,1.65),(10,1.24+.90*i,1.43+.2*i,1.65))
 # Starting ajar clear of the previous shot, the spring leaf is caught against the left jamb.
 leaves=[(0,68),(1,69),(2.6,75),(4.6,86),(5.5,91),(8,91),(9.2,86),(10,82)]
 obj={};hs={};roll=0;last=None
 for t in T:
  x,y=at(move,t);roll+=hypot(x-last[0],y-last[1]) if last else 0;last=(x,y);obj.setdefault('transfer_litter',[]).append((t,x,y,0));
  for j in [-1,1]:
   for k in [-1,1]:obj.setdefault(f'litter_w_{int(j>0)}{int(k>0)}',[]).append((t,x+j*.245,y+k*.52,.079,degrees(roll/.079),0,0))
  phi=at(leaves,t)[0];obj.setdefault('shelter_inner_leaf',[]).append((t,2.68,6.25,0,0,0,phi))
  for k,(who,d) in enumerate([('worker',-1),('portera',1)]):
   paths.setdefault(who,[]).append((t,x,y+d*.87,3 if d<0 else -2))
   # Front bearer walks facing outwards and holds the two front ends just behind his hips; the rear bearer pushes both from the portal.
   for h,f in [('l',1),('r',-1)]:
    hs.setdefault((who,h),[]).append([t,x+f*.245,y+d*.691,.783,1])
  # Cloth tip unrolls after the rear wheels have completely left the threshold; footprint is calibrated at x2.93, y5.8.
  mag=at([(0,1),(7.35,1),(8.15,.85),(8.8,.28),(9.18,0),(10,0)],t)[0];edge=[2.979,5.87,.025]
  for k in range(5):
   angle=(7+k*11)*mag;obj.setdefault('wet_pad_tip_'+str(k),[]).append((t,*edge,0,angle,0));edge=[edge[0]-.030*cos(radians(angle)),edge[1],edge[2]+.030*sin(radians(angle))]
  # Body-cams leave the two docks separately, without swapping records; grip holds their sidewalls.
  for k in range(2):
   dock=(1.01 if k==0 else 1.33,5.69,.881);finish=(1.20 if not k else 1.44,5.53,1.164 if not k else 1.055);open_t=6.9+.9*k
   tx,ty,tz=at([(0,*dock),(open_t,*dock),(open_t+.56,*(dock[0],dock[1]-.02,1.015)),(open_t+1.25,*finish),(10,*finish)],t);obj.setdefault(f'dock_cam_{k+1}',[]).append((t,tx,ty,tz))
   weight=at([(0,0),(open_t-.80,0),(open_t-.08,1),(10,1)],t)[0];h='l' if k==0 else 'r';hs.setdefault(('vera',h),[]).append([t,tx+(.030 if k else -.030),ty-.009,tz-.005,weight])
  ar=radians(phi);cx=2.68+.57*cos(ar)+.085*sin(ar);cy=6.25+.57*sin(ar)-.085*cos(ar)
  hs.setdefault(('gleb','l'),[]).append([t,cx,cy,.994,at([(0,0),(4.3,0),(5.55,1),(9.4,1),(10,.84)],t)[0]])
 for r,path in paths.items():
  prev=source.get(r,{});prior=lambda key,default:prev.get(key,[[0,*default]])[-1][1:]
  neck=[(0,*prior('neck',(4,1,0))),(1.4,5,3,0),(3.3,7,-4,0),(5.3,9,10,0),(7.2,14,-4,0),(8.7,18,3,0),(10,7,2,0)]
  ai=a[r]=rig(path,neck)
  ai['spine']=[[0,*prior('spine',(0,0,0))],[1,1,0,0],[4,2,0,0],[7,4,0,0],[10,2,0,0]]
  ai['drop']=[[0,*prior('drop',(0,))],[.85,-.03],[1.35,0],[10,0]]
  if r=='vera':ai['drop']=[[0,*prior('drop',(0,))],[4.3,0],[5.80,-.13],[8.4,-.14],[9.2,-.10],[10,-.07]]
  if r=='gleb':ai['drop']=[[0,*prior('drop',(0,))],[.85,-.03],[1.35,0],[4.5,0],[5.55,-.160],[10,-.160]]
  if r in ['worker','portera']:
   ai['drop']=[[0,-.18],[10,-.18]];ai['spine']=[[0,8,0,0],[3,9,0,0],[6.3,13,0,0],[9,9,0,0],[10,8,0,0]]
  for (who,h),seq in hs.items():
   if who==r:
    prev_h=prev.get('hands',{}).get(h)
    if prev_h:
     v=prev_h['keys'][-1][1:];seq=[[0,*v],*[row if row[0]>1.35 else [row[0],*v[:3],v[3]*(1-at([(0,0),(.65,0),(1.35,1)],row[0])[0])] for row in seq[1:]]]
    hand(ai,h,seq,[[q[0],.57*q[4]] for q in seq]);ai['hands'][h]['pad']='palm_locked'
  for h,old_h in prev.get('hands',{}).items():
   if h not in ai.get('hands',{}):
    xx,yy,zz,w=old_h['keys'][-1][1:];hand(ai,h,[[0,xx,yy,zz,w],[.52,xx,yy,zz,w],[1.18,xx,yy,zz,0],[10,xx,yy,zz,0]],[[0,old_h['grip'][-1][1]],[1.18,.03],[10,.03]]);ai['hands'][h]['pad']=old_h.get('pad','palm')
  oldfeet={h:tuple(a[-1][1:]) for h,a in prev.get('feet',{}).items()};bake(ai,10,oldfeet or None)
  for h,track in ai['feet'].items():ai['feet'][h]=bounded_linear(track)
 # Marina settles a curled strip with a real foot after it is clear. Override only its contact interval, never key a jump at 23s.
 f=a['marina']['feet']['l'];fstart=at(f,7.15);fend=at(f,9.75);a['marina']['feet']['l']=[*[q for q in f if q[0]<7.15],[7.15,*fstart],[7.55,2.87,5.80,.16],[8.03,2.91,5.83,.174],[8.62,2.92,5.83,.134],[9.18,2.92,5.83,.101],[9.50,2.90,5.82,.122],[9.75,*fend],*[q for q in f if q[0]>9.75]]
 p.update({k:tr(*v) for k,v in obj.items()});return a,p

def lens(s,a,p,last):
 r='denis' if s=='d' else 'vera';line=[(0,*last[4:]),(1.7,3.43,6.35,.90,21),(3.8,3.38,6.03,.79,24),(5.7,3.47,5.85,.94,25),(7.2,2.97,5.84,.22,22),(8.8,1.013,5.537,.813,30),(10,1.013,5.537,.813,43)] if s=='d' else [(0,*last[4:]),(1.4,2.65,6.35,1.13,22),(3.45,3.64,6.00,.79,24),(5.65,1.01,5.69,.89,23),(6.9,1.013,5.69,.913,25),(8.1,1.33,5.69,.93,24),(9.15,1.38,5.535,.88,25),(10,1.38,5.535,.88,27)]
 out=[]
 for t in sorted(set(T)|{q[0] for q in line}):
  if not t:out.append([0,*last[1:]]);continue
  x,y,yaw=at(a[r]['root'],t);tx,ty,tz,l=at(line,t);d=max(.001,hypot(tx-x,ty-y));eye=.235;z=(1.552 if s=='d' else 1.515)+.009*sin(t*2.35);out.append([t,x+eye*(tx-x)/d,y+eye*(ty-y)/d,z,tx,ty,tz,l])
 # This joining pan used to interpolate two opposite Cartesian look points
 # through the wearer. For a few frames the camera looked into its own sleeve
 # or at the floor. Turn continuously in yaw/pitch around the wearer instead.
 # Both physical edit poses and every frame after the first beat remain exact.
 end=line[1][0];first=out[0];finish=next(k for k in out if abs(k[0]-end)<1e-8)
 def angles(k):
  dx,dy,dz=(k[j+4]-k[j+1]for j in range(3));h=hypot(dx,dy)
  return atan2(dy,dx),atan2(dz,h),hypot(h,dz)
 a0,b0,r0=angles(first);a1,b1,r1=angles(finish);arc=(a1-a0)%(2*pi) # sweep toward the open apron, not the wall
 for k in out:
  t=k[0]
  if not 0<t<end:continue
  u=t/end;u=u*u*(3-2*u);yaw=a0+arc*u;pitch=b0+(b1-b0)*u;distance=r0+(r1-r0)*u
  x,y,_=at(a[r]['root'],t);clear=.235+.095*sin(pi*u)**2
  k[1]=x+clear*cos(yaw);k[2]=y+clear*sin(yaw)
  k[4:7]=[k[1]+distance*cos(pitch)*cos(yaw),k[2]+distance*cos(pitch)*sin(yaw),k[3]+distance*sin(pitch)]
 return out
def create(root=ROOT):
 root=Path(root);gr={};a,p=produce()
 for s,r,n in [('d','denis',7),('v','vera',8)]:
  import json
  old=json.loads((root/(V+f'clips/ce06s04p{n-2:02}.json')).read_bytes());mod=V+f'e06_threshold_{s}.glb';kit(s).emit(root/mod);pp=p.copy()
  if s=='v':pp['v_batt_lamp']={**tr((0,1.38,5.535,.88),(10,1.38,5.535,.88)),'visible':[[0,0],[8.5,0],[8.52,1],[8.76,1],[8.78,0],[9.11,0],[9.13,1],[9.41,1],[9.43,0],[9.75,0],[9.77,1],[10,1]]}
  clip=V+f'clips/ce06s04p{n:02}.json';write(root/clip,dict(version=1,clock='shot',baked=True,duration=D,camera=lens(s,a,p,old['camera'][-1]),actors=a,props=pp))
  gr[f'E06.S04.P{n:02}']=dict(set='courtyard',setup='measured',model=V+'e06_shelter.glb',dressing={'model':mod},cast=[dict(role=q,model=V+MODELS[q]+'.glb') for q in a],clip=clip)
 merge(root,'E06',dict(schema=1,shots=gr),gr)
if __name__=='__main__':create()
