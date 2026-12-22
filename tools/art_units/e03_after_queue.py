"""E03.S04 opening 20-second alternate material. One actual map route, or just a local wall photo.
The photograph is rasterized offline from the game's original courtyard meshes; no external image,
face, back-gate clue or text overlay. Two new pencil strokes exist only in the witnessing role.
"""
from e03_court_entry import WORLD
from pathlib import Path
from io import BytesIO
from math import sin,cos,tan,radians,pi,sqrt,hypot
from PIL import Image,ImageDraw
import numpy as np
from e03_branch_gate import geometry as gate,moving as previous_move,private as previous_private
from e03_court_model import base as court_model
from e02_street_reels import ROOT,MODELS,rig,rows,tr,hand,write
from e04_balance import bake
from e04_reels import at
from merge_unit import write as merge
V='assets/visual/'

def wall_photo():
 # Render only what a camera on the PUBLIC side could see. No mark or lock from behind the wall.
 eye=np.array([-2.94,1.30,1.33]);aim=np.array([-2.58,2.77,1.17]);forward=aim-eye;forward/=np.linalg.norm(forward);right=np.cross(forward,[0,0,1.]);right/=np.linalg.norm(right);up=np.cross(right,forward)
 W,H=560,336;f=H/(2*tan(radians(36)/2));im=Image.new('RGB',(W,H),(165,178,175));d=ImageDraw.Draw(im);polys=[]
 worlds=[(court_model(),{'court_built'}),(gate('d'),{'new_gate_wall','live_gate_hinge','open_green_gate'})]
 for w,names in worlds:
  for n,surfs in w.mesh.items():
   if n not in names:continue
   for mat,g in surfs.items():
    p=np.asarray(g.p,dtype=float);p=np.stack((p[:,0],-p[:,2],p[:,1]),axis=1)
    if n=='open_green_gate':
     aa=radians(-58);x=p[:,0]*cos(aa)-p[:,1]*sin(aa);y=p[:,0]*sin(aa)+p[:,1]*cos(aa);p=np.stack((x-2.59,y+2.65,p[:,2]+.018),axis=1)
    view=p-eye;depth=view@forward;proj=np.stack((W/2+(view@right)*f/np.maximum(depth,.03),H/2-(view@up)*f/np.maximum(depth,.03)),axis=1);col=w.mats[mat][0][:3];srgb=np.array([v*12.92 if v<=.00313 else 1.055*v**(1/2.4)-.055 for v in col])*255
    for a,b,c in zip(g.i[::3],g.i[1::3],g.i[2::3]):
     ids=[a,b,c];zz=depth[ids];xy=proj[ids];
     if zz.min()<.07 or xy[:,0].max()<0 or xy[:,0].min()>W or xy[:,1].max()<0 or xy[:,1].min()>H:continue
     norm=np.cross(p[b]-p[a],p[c]-p[a]);l=np.linalg.norm(norm);sheen=.70+.28*abs(norm@np.array([.31,-.42,.85])/max(l,1e-10));color=tuple(np.clip(srgb*sheen+5,0,255).astype(int));polys.append((float(zz.mean()),list(map(tuple,xy)),color))
 for _,poly,col in sorted(polys,key=lambda x:x[0],reverse=True):d.polygon(poly,fill=col)
 im=im.resize((420,252),Image.Resampling.LANCZOS);b=BytesIO();im.save(b,'JPEG',quality=84);return b.getvalue()

def art(side,ok):
 m=gate(side)
 if side=='v' and ok:
  # On the far side a U-shaped shackle is visibly locked, not just another coloured hinge.
  n='old_return_lock';x,y,z=-2.83,2.915,1.06;m.box(n,'hub',(x,y,z),(.076,.030,.083));
  for dx in (-.023,.023):m.tube(n,'steel',(x+dx,y,z+.035),(x+dx,y,z+.078),.0055,10)
  for i in range(10):
   a=i*pi/10;b=(i+1)*pi/10;m.tube(n,'steel',(x+.023*cos(a),y,z+.077+.023*sin(a)),(x+.023*cos(b),y,z+.077+.023*sin(b)),.0055,9)
  for n,dx,dz in [('new_map_stroke_1',.038,.017),('new_map_stroke_2',.021,.031)]:m.tube(n,'graphite',(0,0,0),(dx,0,dz),.0014,7)
 elif side=='v':
  m.mesh.pop('nina_pencil',None);n='paper_wall_photo';m.box(n,'paper',(0,0,0),(.143,.002,.091));m.maps['public_side_wall']=('image/jpeg',wall_photo());m.mat('wall_photo','ffffff',.64,0,'public_side_wall');m.quad(n,'wall_photo',(-.064,-.002,-.038),(.064,-.002,-.038),(.064,-.002,.038),(-.064,-.002,.038),[(0,1),(1,1),(1,0),(0,0)])
 if side=='v':
  # Two printed leaves hinge on their actual common crease, rather than vanishing under a cut.
  m.mesh.pop('nina_map',None)
  for name,lo,hi,u0,u1 in [('map_left',-.130,0,0,.5),('map_right',0,.130,.5,1)]:
   m.box(name,'paper',((lo+hi)/2,0,0),(hi-lo,.003,.195));m.quad(name,'print',(lo,-.002,-.096),(hi,-.002,-.096),(hi,-.002,.096),(lo,-.002,.096),[(u0,1),(u1,1),(u1,0),(u0,0)])
 o='map_blue_cover';m.mat('caseblue','46647c',.85,0);m.box(o,'caseblue',(0,.017,0),(.301,.019,.24));m.box(o,'caseblue',(0,-.016,-.046),(.299,.037,.143));
 return m

def kinematics(side,ok):
 past,old=previous_move();previous_private(side,past,old)
 # This starts after the branching discussion, from the last honest positions of E03.S03.
 props={key:{'transform':[[0,*q['transform'][-1][1:]],[20,*q['transform'][-1][1:]]]} for key,q in old.items() if 'transform' in q and key not in ('nina_pencil','nina_map','duty_folder','sealed_envelope','worn_ribbon')}
 props['worn_ribbon']=tr((0,-2.12,1.89,1.60,4,0,-3),(5,-2.12,1.89,1.60,-5,2,7),(9,-2.12,1.89,1.60,6,0,-6),(15,-2.12,1.89,1.60,-3,1,6),(20,-2.12,1.89,1.60,5,0,2))
 # Normal route circles the LEFT end of the masonry without passing through it.
 nina=rows((0,-2.16,1.81,-31),(1.2,-2.36,1.90,-71),(3.1,-3.15,1.97,-84),(5.5,-4.58,2.01,-83),(6.9,-4.84,2.43,-26),(8.2,-4.84,3.04,18),(9.5,-4.53,3.17,71),(12,-3.47,3.23,80),(13.5,-3.05,3.27,115),(15,-3.03,3.25,143),(17.5,-3.04,3.25,143),(20,-3.04,3.24,138)) if ok else rows((0,-2.16,1.81,-31),(1.2,-2.08,1.71,111),(3.3,-1.69,1.40,119),(6.2,-.77,1.13,100),(9.3,.16,.99,103),(11.3,.58,.89,117),(14.6,.68,.77,155),(17.5,.70,.74,148),(20,.70,.74,151))
 vera=[]
 for t,x,y,yaw in nina:
  if t==0:vera.append([t,-1.84,1.33,-53]);continue
  # Follow in the same passable corridor, never on the opposite side of the solid wall.
  dy=(-.34 if y<2.1 else .12 if y>3.1 else 0);dx=(-.50 if ok and y>3.1 else .14 if x>-4.3 else -.26);vera.append([t,x+dx,y+dy,yaw-8])
 # Stationary officer is framed behind the same bulletin screen, not given the volunteer's private paper.
 a={'nina':rig(nina,[(0,8,-9,0),(2.5,4,6,0),(5,13,-8,0),(8.5,4,15,0),(11.8,11,-8,0),(14,27,6,1),(17.5,22,-7,0),(20,9,10,0)]),'vera':rig(vera,[(0,2,9,0),(3.2,12,-7,0),(7.2,4,14,0),(10.1,13,-11,0),(14,9,4,0),(17.7,23,-4,1),(20,5,6,0)]),'denis':rig([(0,.55,1.11,166),(3,.54,1.14,158),(6,.51,1.19,139),(9.7,.54,1.23,111),(12.3,.57,1.20,138),(16,.56,1.18,152),(20,.55,1.18,149)],[(0,7,2,0),(3.8,17,-6,0),(6,2,15,0),(9.2,9,-7,0),(14,3,-13,0),(18,15,6,0),(20,5,6,0)])}
 # The old work cart remains parked with the carrier; do not leave a moving barrow without a person.
 q=past['worker']['root'][-1];a['worker']=rig([(0,*q[1:]),(20,*q[1:])],[(0,5,1,0),(8,9,9,1),(15,4,-3,0),(20,5,1,0)])
 times=sorted({i/8 for i in range(161)}|{13.4,14.2,14.8,15.10,16.0,17.15,18.55,20});maps=[];pens=[];covers=[];photos=[];marks=[[],[]];lh=[];rh=[];folder=[];dh=[]
 for t in times:
  x,y,_=at(nina,t);px,py=x-.132,y-.262;z=at([(0,1.07),(6,1.08),(11,1.12),(14,1.13),(17,1.14),(18.55,1.08),(20,1.02)],t)[0];maps.append([t,px,py,z]);covers.append([t,px,py+.038,z-.098+at([(0,0),(16.4,0),(18.55,.055),(20,.105)],t)[0]]);photos.append([t,px,py-.035,z+.022]);lh.append([t,px-.111,py,z-.064,1]);
  for j,(sx,sz,dX,dZ,t0,t1) in enumerate([(-.068,-.030,.038,.017,13.4,14.20),(-.030,-.013,.021,.031,14.80,15.10)]):
   f=max(0,min(1,(t-t0)/(t1-t0)));marks[j].append([t,px+sx,py-.0035,z+sz,0,0,0,max(.005,f)])
  if ok:
   xx,zz=at([(0,.036,.012),(8,.043,.027),(12.9,-.055,-.023),(13.4,-.068,-.030),(14.2,-.030,-.013),(14.8,-.030,-.013),(15.1,-.009,.018),(16,.038,.028),(17.2,.047,.035),(19,.061,.041),(20,.060,.044)],t);near=min(1.,max(0.,(t-12.65)/.6),max(0.,(16.0-t)/.7));depth=.027-.0235*near;pz=z+zz+.091;pens.append([t,px+xx,py-depth,pz]);rh.append([t,px+xx+.009,py-depth-.003,pz+.019,1]);
  else:rh.append([t,px+.05,py-.036,z+.004,at([(0,0),(6,0),(9,.5),(12,1),(18,.6),(20,.2)],t)[0]])
  dx,dy,_=at(a['denis']['root'],t);folder.append([t,dx-.21,dy-.18,1.06]);dh.append([t,dx-.31,dy-.17,.997,1])
 # Only a true witness acquires the actual graphite marks and metal shackle, never the false branch.
 if side=='v':
  # As Nina turns the old gate, the front of the map faces back toward Vera's camera.
  def spin(row,origin,az,orient):
   t,x,y,z,*r=row;xx,yy=origin;dx,dy=x-xx,y-yy;aa=radians(az)
   h=[t,xx+dx*cos(aa)-dy*sin(aa),yy+dx*sin(aa)+dy*cos(aa),z]
   if orient:
    r=(r+[0,0,0])[:max(3,len(r))];r[2]+=az
   return h+r
  left=[];right=[]
  for i,t in enumerate(times):
   az=at([(0,0),(5,0),(7.7,51),(9.7,152),(12,180),(20,180)],t)[0] if ok else 0
   origin=at(nina,t)[:2];left.append(spin(maps[i],origin,az,True));right.append(left[-1].copy());right[-1][6]+=at([(0,0),(16.3,0),(17.36,95),(18.55,168),(20,176)],t)[0]
   covers[i]=spin(covers[i],origin,az,True);photos[i]=spin(photos[i],origin,az,True);lh[i]=spin(lh[i],origin,az,False);rh[i]=spin(rh[i],origin,az,False)
   if ok:
    pens[i]=spin(pens[i],origin,az,True)
    for mm in marks:mm[i]=spin(mm[i],origin,az,True)
  props['map_left']=tr(*left);props['map_right']=tr(*right);props['map_blue_cover']=tr(*covers)
  if ok:
   props['nina_pencil']=tr(*pens)
   for j,tt in enumerate((13.4,14.8)):props[f'new_map_stroke_{j+1}']={'transform':marks[j], 'visible':[[0,0],[tt-.003,0],[tt,1],[20,1]]}
  else:props['paper_wall_photo']=tr(*photos)
  hand(a['nina'],'l',lh,[[0,.64],[20,.67]]);hand(a['nina'],'r',rh,[[0,.35],[12,.55],[16,.58],[20,.33]])
 else:
  props['duty_folder']=tr(*folder);props['sealed_envelope']=tr((0,.348,.888,1.064),(20,.352,.95,1.067));props['map_blue_cover']=tr((0,-.99,1.72,.51,-86),(20,-.99,1.72,.51,-86));hand(a['denis'],'l',dh,[[0,.65],[20,.62]])
 for ac in a.values():bake(ac,20)
 return a,props

def create(root=ROOT):
 root=Path(root);gr={};d=[[0,-.53,.28,1.45,.36,1.10,1.17,40],[2.5,-.51,.35,1.46,.39,1.12,1.20,39],[5.6,-.55,.27,1.48,.32,1.13,1.23,39],[9.2,-.66,.08,1.51,.18,1.29,1.14,36],[12.9,-.73,.12,1.54,.20,1.31,1.19,38],[16,-.58,.29,1.42,.34,1.08,1.10,40],[20,-.61,.27,1.47,.34,1.11,1.18,41]]
 yes=[[0,-2.62,.50,1.49,-2.22,1.75,1.15,40],[3.1,-3.39,.79,1.43,-3.06,1.93,1.08,38],[5.6,-4.88,1.15,1.40,-4.48,2.05,1.07,36],[7.2,-5.43,2.02,1.47,-4.81,2.63,1.08,36],[9.2,-5.01,3.45,1.46,-4.47,3.12,1.14,38],[10.9,-3.08,3.67,1.38,-2.85,2.93,1.07,40],[11.3,-2.75,3.52,1.30,-2.83,2.92,1.07,42],[12.15,-2.71,3.45,1.26,-2.83,2.92,1.07,44],[13.2,-2.62,3.77,1.46,-2.96,3.50,1.14,39],[15,-2.58,3.77,1.44,-2.94,3.51,1.14,41],[17.6,-2.67,3.77,1.43,-2.97,3.47,1.12,39],[20,-2.74,3.72,1.46,-3.00,3.42,1.08,38]]
 no=[[0,-2.44,.44,1.48,-2.08,1.70,1.20,38],[3,-2.15,.11,1.45,-1.66,1.34,1.14,39],[5.9,-1.28,-.05,1.42,-.89,1.10,1.11,38],[8.8,-.65,-.13,1.47,.01,.95,1.18,38],[11.3,-.13,-.04,1.40,.43,.65,1.14,41],[14,-.04,-.10,1.36,.51,.51,1.14,43],[16.4,-.07,-.12,1.40,.51,.49,1.12,41],[18.3,-.23,-.27,1.44,.50,.53,1.11,38],[20,-.33,-.30,1.45,.54,.56,1.13,38]]
 for n,side,ok in [(1,'d',True),(2,'v',True),(3,'d',False),(4,'v',False)]:
  key=f'E03.S04.P{n:02}';a,p=kinematics(side,ok);clip=V+f'clips/ce03s04p{n:02}.json';dress=V+('e03_after_d.glb' if side=='d' else ('e03_after_witness_v.glb' if ok else 'e03_after_photo_v.glb'));art(side,ok).emit(root/dress);write(root/clip,dict(version=1,clock='shot',baked=True,duration=20,camera=d if side=='d' else yes if ok else no,actors=a,props=p));gr[key]=dict(set='courtyard',setup='measured',model=WORLD,dressing={'model':dress},cast=[dict(role=r,model=V+MODELS[r]+'.glb') for r in a],clip=clip)
 merge(root,'E03',dict(schema=1,shots=gr),gr,replace=True)
if __name__=='__main__':create()
