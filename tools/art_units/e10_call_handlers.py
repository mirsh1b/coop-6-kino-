"""A different volunteer or the duty major takes the same physical phone from their own side.
The non-caller's previous handset performance is removed. Replacements retain their own role and body.
"""
from pathlib import Path
from math import sin,pi,sqrt,hypot,acos,degrees,atan2
from cinematic_blocking import local_step
from e10_call_cable import continuous_azimuth
from e10_call_duty import ROOT,V,hold,spin,weight,rnd,freeze,rv,D,CAM,tr,load,write,MODELS,rig,bake,window,at,install,source_cast,clean
T=sorted({i/4 for i in range(179)}|{.3,1.4,6.3,7.63,8.2,9.3,10.5,12,12.45,17.4,18.3,28.5,30,36.3,40.5,42.1,43.2,43.7,44.25,44.5})
TRACKS={
 'vera':[(2.6,5.21,4.99,-112),(6.3,5.20,4.99,-119),(8.2,5.111,5.015,-127),(9.3,5.084,5.043,-130),(10.5,5.059,5.059,-140),(12,5.068,5.02,-142),(18,5.092,4.966,-141),(30,5.08,4.967,-137),(36.3,5.10,4.998,-137),(41.2,5.086,5.018,-134),(43.2,5.069,5.050,-135),(D,5.122,5.003,-126)],
 'denis':[(2.6,4.41,4.73,148),(6.3,4.47,4.79,149),(8.2,4.62,4.98,166),(10.5,4.58,4.97,169),(12,4.47,4.92,163),(18,4.45,4.96,160),(30,4.46,4.95,161),(36.3,4.51,4.93,154),(41.2,4.52,4.97,152),(43.2,4.53,4.99,152),(D,4.49,4.86,142)],
 'major':[(2.6,4.59,5.90,19),(6.3,4.65,5.82,21),(8.2,4.79,5.75,10),(10.5,4.80,5.76,8),(12,4.81,5.81,12),(18,4.78,5.89,20),(30,4.78,5.88,19),(36.3,4.77,5.86,17),(41.2,4.79,5.80,13),(43.2,4.81,5.76,8),(D,4.71,5.83,10)]}
OBS={'denis':[(3.3,4.42,4.71,142),(6.3,4.39,4.70,139),(10.5,4.32,4.74,126),(18.3,4.30,4.77,119),(30,4.28,4.81,110),(36.3,4.29,4.79,123),(43.7,4.35,4.74,136),(D,4.39,4.76,138)],
 'vera':[(3.3,5.23,4.976,-116),(6.3,5.26,4.94,-112),(10.5,5.27,4.91,-104),(18.3,5.26,4.92,-108),(30,5.27,4.95,-112),(36.3,5.25,4.96,-113),(43.7,5.28,4.91,-108),(D,5.32,4.91,-108)],
 'major':[(3.3,4.58,5.92,16),(7.63,4.56,5.95,22),(18.3,4.54,5.96,26),(30,4.55,5.94,23),(42.1,4.61,5.92,18),(D,4.63,5.95,20)]}
def body(old,keys,on,offset):
 roots=[[0,*old['root'][-1][1:]],*keys];neck=[[0,*old['neck'][-1][1:]],[2.6,6,-5,1],[6.3,8,7+offset,0],[8.2,14 if on else 6,-6+offset,1],[10.5,18 if on else 5,-3,1],[12,7,5+offset,0],[18.3,7,7 if on else -6,-1],[25.4,3,6,0],[30,5,6+offset,0],[36.3,9,-4,1],[40.5,5,3,0],[43.2,11 if on else 6,-4,0],[D,4,0,0]];sp=[[0,*old['spine'][-1][1:]],[3.3,5,1,1],[6.3,7,1,0],[8.2,14 if on else 5,2,1],[10.5,15 if on else 6,2,1],[12,7,1,0],[18.3,6,1,0],[30,6,0,1],[36.3,5,1,0],[42.1,8,1,0],[43.2,13 if on else 5,1,0],[D,6,0,0]];drop=[[0,old.get('drop',[[0,0]])[-1][1]],[3.3,-.03],[6.3,-.025],[8.2,-.12 if on else-.025],[10.5,-.076 if on else-.029],[12,-.028],[30,-.031],[36.3,-.029],[42.1,-.068 if on else-.026],[43.2,-.105 if on else-.025],[D,-.026]];a=rig(roots,neck,sp,drop);bake(a,D,{k:v[-1][1:]for k,v in old['feet'].items()});return a

def volunteer_entry(pre,caller,person):
 # The reserve enters on its own track, joining the caller's existing handset
 # action only after walking around the clear front aisle. A two-person scene
 # must never teleport a reserve onto the absent lead's starting position.
 old=pre['actors'].get(person)
 if old is None:
  assert person=='timur'
  old=rig([(0,3.10,4.24,102)],[(0,2,6,0)],[(0,3,0,0)])
  # The left and right cameras share the same starting actor marks.
  bake(old,.25)
 x,y,z=old['root'][-1][1:]
 if caller=='denis':
  first=[(1.0,x+.08,y-.04,104),(2.6,3.70,4.28,119),(4.1,4.11,4.24,113),(5.5,4.32,4.51,133)]
 else:
  first=[(1.0,x+.08,y-.04,104),(2.5,3.70,4.21,97),(4.0,4.24,4.06,82),(5.4,4.97,4.31,46)]
 return old, first+[row for row in TRACKS[caller] if row[0]>=6.3]


def physical(pre,tag,caller,person):
 a,p,_=rv(pre,tag);a,p=clean(a,p,pre);active='major'if caller=='staff'else caller;side='l'if active=='vera'else'r';offset={'denis':0,'vera':1,'timur':-1,'asya':2,'lida':1,'major':-2}[person]
 for n in ('denis','vera','major'):
  old=pre['actors'][n];keys=TRACKS[n] if n==active else OBS[n]
  if n==active and caller in ('denis','vera') and person!=caller:old,keys=volunteer_entry(pre,caller,person)
  a[n]=body(old,keys,n==active,offset if n==active else 0)
 if caller=='staff':
  # Participants already shown on the duty-room margins keep their own marks,
  # regardless of which seat they now control. Timur joins from the open aisle;
  # never copy Vera's track onto him while she is still physically present.
  t=rig([(0,3.10,4.24,102),(1.6,3.28,4.38,104),(3.3,3.43,4.54,104),
         (6.4,3.49,4.59,97),(11.8,3.50,4.61,91),(30,3.50,4.62,91),
         (36.3,3.49,4.62,94),(42.4,3.47,4.61,98),(D,3.44,4.58,101)],
         [(0,2,6,0),(1.4,7,9,0),(5,5,-4,0),(12,4,0,0),(30,4,5,0),(D,5,7,0)],
         [(0,3,0,0),(1.4,7,1,0),(5,4,0,0),(12,5,0,0),(D,4,0,0)])
  bake(t,D);a['timur']=t

 tray=pre['props']['call_phone_receiver']['transform'][-1][1:];base=pre['props']['call_phone_base']['transform'][-1][1:];rec=[];hands=[];curves={f'call_cable_{i}':[]for i in range(16)}
 for t in T:
  x,y,yaw=at(a[active]['root'],t);px,py=spin(x,y,yaw,.170 if side=='l'else-.180,-.046);lift=weight([(0,0),(8.2,0),(9.3,.09),(10.5,.57),(12,.95),(12.45,1),(40.5,1),(42.1,.64),(43.2,.115),(43.7,0),(D,0)],t);ex,ey,ez=[u+(v-u)*lift for u,v in zip(tray[:3],(px,py,1.49+offset*.006))];rx=-3+13*lift;rz=6+(-58 if side=='l'else 59)*lift;rec.append([t,ex,ey,ez,rx,0,rz]);hx,hy=spin(ex,ey,rz,-.019,.025);hd=weight([(0,0),(7.63,0),(8.2,.46),(9.3,1),(43.2,1),(43.7,.78),(44.25,0),(D,0)],t);hands.append([t,hx,hy,ez-.004,hd]);cx,cy=spin(ex,ey,rz,.108,.004);ax,ay,az=base[0]+.12,base[1]+.045,base[2]+.025
  def bent(u):return [ax+(cx-ax)*u+.085*sin(pi*u),ay+(cy-ay)*u+.074*sin(2*pi*u),az+(ez-.019-az)*u-(.042+.14*lift)*sin(pi*u)]
  for i,(name,out)in enumerate(curves.items()):
   r=bent(i/16);s=bent((i+1)/16);dx,dy,dz=[yy-xx for xx,yy in zip(r,s)];mag=max(.001,sqrt(dx*dx+dy*dy+dz*dz));out.append([t,*r,degrees(acos(max(-1,min(1,dz/mag)))),0,degrees(atan2(dx,-dy)),mag+.0011])
 p['call_phone_receiver']=tr(*rnd(rec));
 for name,out in curves.items():p[name]={'transform':rnd(continuous_azimuth(out)),'visible':[[0,0],[8.7,0],[9,1],[43.4,1],[43.8,0],[D,0]]}
 hold(a[active],side,hands,[[0,.03],[8.2,.3],[9.3,.60],[43.2,.58],[43.7,.35],[44.25,.04],[D,.04]])
 seat='denis'if tag=='d'else'vera';cam=[]
 for t in sorted({i/2 for i in range(90)}|{x[0]for x in CAM[tag]}|{12,30,36.3,44.5}):
  if t==0:cam.append([0,*pre['camera'][-1][1:]]);continue
  # Two distinct over-shoulder observation paths; never aim the lens through the caller's own head.
  eye=at(a[seat]['root'],t);x,y=eye[:2];u,v,w,fov=at(CAM[tag],t)
  if (7.4<=t<=12 or t>=30):
   rx,ry,rz=at(rec,t)[:3];w0=.70 if seat==active else .86;u=u*(1-w0)+rx*w0;v=v*(1-w0)+ry*w0;w=w*(1-w0)+(rz+.015)*w0
  q=max(.02,hypot(u-x,v-y));ox=(u-x)/q;oy=(v-y)/q
  if seat==active:
   # Look at the handset from the opposite shoulder once it comes up, not from its acoustic earpiece.
   k=.37*(1 if seat=='vera'else-1);cx=x+.18*ox+k*oy;cy=y+.18*oy-k*ox
  else:cx=x+.24*ox;cy=y+.24*oy
  cam.append([t,cx,cy,1.59 if tag=='d'else 1.565,u,v,w,fov+6])
 return a,p,rnd(cam)

def create(root=ROOT,caller='vera',person='vera',activate=False):
 root=Path(root);gr={};sets=load(root/'art/units/E10.json')['shots'];dm=V+'e10_call_duty_neutral.glb';assert (root/dm).is_file();key='room/staff'if caller=='staff'else 'room/field/'+caller+'/'+person;stem=key.replace('/','_')
 for tag,n1,n2,prev in [('d',1,5,5),('v',2,6,6)]:
  ref=sets[f'E10.S03.P0{prev}'];pre=load(root/ref['clip']);a,p,cam=physical(pre,tag,caller,person);real,cast=source_cast(a,caller,person)
  for n,b,e in [(n1,0,12),(n2,30,44.5)]:
   cp=V+f'clips/e10_call_{stem}_{n:02}.json';performance=window(real,b,e)
   if b==0 and (caller=='staff' or caller!=person):
    walking='timur'if caller=='staff'else person
    if local_step(performance[walking],walking) is None:raise ValueError('missing authored walking marks '+walking)
   write(root/cp,dict(version=1,clock='shot',baked=True,duration=e-b,camera=window(cam,b,e),actors=performance,props=window(p,b,e)));gr[f'E10.S04.P{n:02}']={key:dict(set='contest_hall',setup='measured',model=V+'e10_competition_hall.glb',dressing={'model':dm},cast=cast,clip=cp)}
 if activate:install(root,gr)
 return gr
if __name__=='__main__':
 import argparse
 q=argparse.ArgumentParser();q.add_argument('caller',choices=['denis','vera','staff']);q.add_argument('person',choices=['denis','vera','major','timur','asya','lida']);q.add_argument('--activate',action='store_true');args=q.parse_args();create(caller=args.caller,person=args.person,activate=args.activate)
