"""E07.S03.R1, 0–23. No visible profile/name, no cloned performer.
The two POVs inherit the actual S02 ending (including its separate camera and car).
A small public monitor is physically unhooked; a distant pair carry two real cases.
"""
from pathlib import Path
from math import hypot,sin,pi
from e02_street_reels import MODELS,rig,load,write,hand,tr
from e04_balance import bake,vector
from e04_reels import at
from e06_relief_transfer import along,end,prop_start
from e07_civic_link import ROOT,V
from e07_civic_auto import detail,finish
from e07_link_foley_props import add,HOOK
from merge_unit import write as merge
D=23
def track(*rows):return [list(r) for r in rows]
def yaw_delta(a,b):return (b-a+180)%360-180
def height(x,y):return .06 if abs(abs(x)-2.72)<1.07 and 8.035<y<17.25 else 0
def newactor(r,keys,old,ix):
 start=end(old['root']) if old else [0,*keys[0][1:]]
 path=[start,*[list(k) for k in keys if k[0]>0]]
 if path[-1][0]!=D:path.append([D,*path[-1][1:]])
 def base(k,other):return end(old[k]) if old and k in old else [0,*other]
 n=[base('neck',(3,3,0)),(2+ix%3*.14,7,9-ix,2),(4.9+ix%4*.19,2,7+ix%3,-1),(8.2,12,-5+ix,1),(12.9,8,7,-1),(17.4,6,-5,2),(20.5,4,8,-2),(23,3,-2,0)]
 s=[base('spine',(2,-1,0)),(3.2,6,0,1),(6.1,4,0,-1),(10.2,8,1,1),(14.6,4,0,0),(19.9,6,1,-1),(23,3,0,1)]
 floorstart=height(start[1],start[2]);dr0=base('drop',(floorstart,))
 dr=[dr0,(1.6,height(*vector(path,1.6)[:2]))]+[[p[0],height(p[1],p[2])] for p in path if p[0]>1.6]
 a=rig(path,n,s,dr);orig=None
 if old:
  orig={k:tuple(v[-1][1:]) for k,v in old['feet'].items()}
  basefeet={k:(p[0],p[1],p[2]-height(p[0],p[1]))for k,p in orig.items()}
 else:basefeet=None
 bake(a,D,basefeet)
 for side,rows in a['feet'].items():
  for p in rows:p[3]=round(p[3]+height(p[1],p[2]),6)
  if orig:rows[0]=[0,*orig[side]]
 return a

def motion(prev):
 old=prev['actors'];a={};routes={
 # Human operators need the publicly visible cart/box, not the radio speaker's face.
 'worker':[(0,-3.17,10.06,-145),(1.2,-3.25,10.13,-151),(2.6,-3.37,10.18,-162),(4.8,-3.36,10.21,-170),(6.7,-3.33,10.25,-173),(8.3,-3.39,10.24,-158),(10.8,-3.48,10.28,157),(13,-3.71,10.67,-166),(15.4,-3.73,11.37,179),(18.3,-3.73,11.77,-176),(20.3,-3.73,11.94,-167),(23,-3.73,12.05,-153)],
 'adulta':[(0,.02,6.24,-176),(1.2,.11,6.42,-178),(3.1,.13,6.43,-179),(4,.09,6.36,-177),(5.05,-.08,6.08,-135),(6.4,-.79,6.04,-95),(8.2,-1.91,6.58,-113),(10.2,-2.48,7.53,-151),(13.2,-2.48,9.40,-178),(15.9,-2.44,11.38,-178),(18.2,-2.47,12.95,-176),(19.9,-2.62,13.28,-178),(23,-2.63,13.29,-179)],
 'adultb':[(0,.86,6.17,164),(1.9,.72,6.34,168),(3.8,.67,6.40,177),(5.45,.64,6.41,178),(6.4,.53,5.84,-159),(7.7,-.39,5.64,-93),(9.7,-1.77,5.95,-97),(12.3,-3.15,7.54,-142),(15.1,-3.16,9.47,179),(17.65,-3.17,11.38,-179),(19.1,-3.16,12.49,177),(20.8,-3.20,13.35,175),(23,-3.18,13.40,177)]
 }
 for ix,(r,o) in enumerate(old.items()):
  x,y,j=o['root'][-1][1:]
  if r in ('denis','vera'):
   sign=-1 if x<0 else 1; railx=(-2.61 if r=='denis' else -2.34) if sign<0 else (2.24 if r=='vera' else 2.98)
   # Travel parallel to the actual inherited lane; nobody steps through the central guardrail.
   shift=(0 if r=='denis' else .43)
   dest=[[1.3,x,y+.035,j],[3.1,railx,y+.12,(-110 if sign<0 else -92)],[6.3,railx+sign*.18,max(y+.29,10.88)+shift,(-85 if sign<0 else -90)],[9.4,railx+sign*.19,max(y+.43,11.24)+shift,-105],[13.2,railx+sign*.02,max(y+.65,11.86)+shift,155],[17.7,railx+sign*.04,max(y+.94,12.58)+shift,173],[20.6,railx,max(y+1.02,12.82)+shift,152],[23,railx,max(y+1.08,13.02)+shift,144]]
   if r=='denis' and sign<0:
    dest=[[1.3,x-.05,y+.28,j],[3.1,-2.61,11.31,-113],[6.3,-2.74,11.55,-88],[9.4,-2.52,11.70,-102],[13.2,-2.29,12.46,142],[17.7,-2.11,13.50,160],[20.6,-2.08,13.96,-123],[23,-2.09,14.07,-117]]
  elif r=='lida':dest=[[3.4,-3.50,8.52,150],[6.9,-3.74,8.50,123],[12,-3.75,8.47,109],[19,-3.76,8.45,112],[23,-3.72,8.47,118]]
  elif r=='timur':dest=[[4,-2.14,9.56,146],[8,-1.98,9.61,125],[12,-1.96,9.68,107],[18,-1.97,9.70,118],[23,-1.97,9.73,125]]
  elif abs(x)<1.63 and y<9.5:dest=[[6,x,y,j],[12,x+.03,y+.045,j+8],[23,x+.04,y+.05,j+2]]
  else:dest=[[6,x,y,j],[11,x+.06,y+.05,j+7],[18,x+.11,y+.08,j+1],[23,x+.12,y+.09,j+3]]
  a[r]=newactor(r,dest,o,ix)
 for ix,(r,route) in enumerate(routes.items()):
  a[r]=newactor(r,route,old.get(r),ix+6)
 p={n:prop_start(v) for n,v in prev['props'].items()}
 # Keep inherited hand targets without holding on to invisible props when walking out of the bay.
 for r,o in old.items():
  for side,h in o.get('hands',{}).items():
   xy=h['keys'][-1][1:];gr=h.get('grip',[[0,0]])[-1][1]
   a[r].setdefault('hands',{})[side]={**h,'keys':[[0,*xy],[.62,*xy],[1.68,*xy[:3],0],[D,*xy[:3],0]],'grip':[[0,gr],[1.68,.04],[D,.04]]}
 p['f7_weatherpost']=tr((0,0,0,0),(23,0,0,0))
 sx,sy,sz=HOOK[0],HOOK[1]-.156,HOOK[2]-.095
 # Lift the strap over the upward lip before drawing the cabinet towards the body.
 keys=[[0,sx,sy,sz,0],[2.65,sx,sy,sz,0],[3.1,sx,sy,sz+.06,0],[3.74,sx,sy-.085,sz+.061,-2],[4.4,sx+.032,sy-.145,sz-.013,-3],[5.6,sx+.067,sy-.196,sz-.175,-3],[7,sx+.098,sy-.201,sz-.196,4],[8.65,sx+.086,sy-.229,sz-.233,1],[9.8,sx+.088,sy-.225,sz-.249,3]]
 times=sorted({i/6 for i in range(D*6+1)}|{q[0] for q in keys}|{p[0]for p in a['worker']['root']}|{2.3,3.8,4.7,8.4,9.3})
 last=at(keys,9.8);ax,ay,az=vector(a['worker']['root'],9.8)
 pp=[];led=[];hold=[];mute=[]
 for t in times:
  if t<=9.8:x,y,z,yaw=at(keys,t)
  else:
   xx,yy,zz=vector(a['worker']['root'],t);rot=yaw_delta(az,zz);x,y=along(xx,yy,rot,last[0]-ax,last[1]-ay);z=last[2]+.007*sin((t-9.8)*4.2);yaw=last[3]+rot
  pp.append([t,x,y,z,0,0,yaw]);lx,ly=along(x,y,yaw,0,0);led.append([t,lx,ly,z,0,0,yaw])
  hx,hy=along(x,y,yaw,.009,-.013);hold.append([t,hx,hy,z+.119,at([[0,0],[.85,.1],[2.15,1],[23,1]],t)[0]])
  hx,hy=along(x,y,yaw,.084,-.076);mute.append([t,hx,hy,z+.046,at([[0,0],[3.8,0],[4.7,1],[5.15,1],[6.25,0],[23,0]],t)[0]])
 p['f7_portable_monitor']=tr(*pp);p['f7_power_led']=tr(*led);p['f7_power_led']['visible']=[[0,1],[4.79,1],[4.80,0],[D,0]]
 for side,rows in [('l',hold),('r',mute)]:
  hand(a['worker'],side,rows,[[0,.03],[2.15,.42 if side=='l' else .07],[4.7,.48 if side=='l' else .18],[7,.50 if side=='l' else .04],[23,.45 if side=='l' else .03]])
  a['worker']['hands'][side]['pad']='palm_locked'
 # The driver remains seated in the parked car, both feet and palms as actually inherited.
 if 'gleb' in old:
  g=old['gleb'];a['gleb']=rig([end(g['root']),[D,*g['root'][-1][1:]]],[end(g['neck']),[9,6,9,0],[D,*g['neck'][-1][1:]]],[end(g['spine']),[D,*g['spine'][-1][1:]]],[end(g['drop']),[D,*g['drop'][-1][1:]]])
  a['gleb']['feet']={k:[end(v),[D,*v[-1][1:]]]for k,v in g['feet'].items()}
  a['gleb']['hands']={k:{**h,'keys':[end(h['keys']),[D,*h['keys'][-1][1:]]],'grip':[end(h['grip']),[D,*h['grip'][-1][1:]]]} for k,h in g['hands'].items()}
 # Place both cases on the far half of the same top board. Its Y interval
 # is 13.465..14.135; even the B case's full lower face ends at 14.1325.
 # The earlier near edge intersected the kneeling carriers' shins.
 for ix,(r,n,final) in enumerate([('adulta','civic_crate_a',(-2.63,13.925,.167)),('adultb','civic_crate_b',(-3.145,13.96,.167))]):
  out=[];lr={'l':[],'r':[]};holdT=19.75 if ix==0 else 20.65;endT=21.05 if ix==0 else 22.05
  start=prev['props'][n]['transform'][-1][1:];grasp=2.1 if ix==0 else 3.9;lift=3.45 if ix==0 else 5.2;prevyaw=start[5]
  for t in times:
   xx,yy,j=vector(a[r]['root'],t);x,y=along(xx,yy,j,0,-.339);z=.94+height(xx,yy)+.009*sin(t*3.1+ix)
   f=at([[0,0],[grasp,0],[lift,1],[D,1]],t)[0];x=start[0]+(x-start[0])*f;y=start[1]+(y-start[1])*f;z=start[2]+(z-start[2])*f
   yaw=start[5]+yaw_delta(start[5],j+180)*f;frac=at([[0,0],[holdT,0],[endT,1],[23,1]],t)[0]
   x+=(final[0]-x)*frac;y+=(final[1]-y)*frac;z+=(final[2]-z)*frac;yaw+=yaw_delta(yaw,0)*frac
   yaw=prevyaw+yaw_delta(prevyaw,yaw);prevyaw=yaw;out.append([t,x,y,z,0,0,yaw])
   for side,sgn in [('l',-1),('r',1)]:
    hx,hy=along(x,y,yaw,sgn*.209,0)
    w=at([[0,0],[grasp-1.10,0],[grasp-.05,1],[holdT,1],[endT-.18,.93],[endT+.35,0],[23,0]],t)[0];lr[side].append([t,hx,hy,z+.139,w])
  p[n]=tr(*out)
  for side,rows in lr.items():
   hand(a[r],side,rows,[[0,.03],[grasp,.61],[holdT,.61],[endT,.26],[endT+.37,.03],[23,.03]])
   a[r]['hands'][side]['pad']='palm_locked'
  a[r]['drop']=[[0,0],[grasp,-.20],[lift,0],[9,0],[13,.06],[holdT-.6,.06],[holdT,-.014],[endT-.36,-.535],[endT,-.55],[min(23,endT+.63),-.30],[23,-.15 if ix else .06]]
  a[r]['spine']=[[0,5,0,0],[grasp,25,0,0],[lift,6,0,0],[holdT-.4,4,1,0],[holdT+.4,19,0,0],[endT-.20,38,0,0],[endT+.25,29,0,0],[23,11,0,0]]
 return a,p
def setdown_lens(key, phase):
 # A slight outward head lean clears the observer's coat as he looks down at
 # the cases. Widen smoothly rather than cropping forearms off the handoff.
 # The shared next shot ramps the very same lean/lens back to its native view.
 a=max(0,min(1,phase));w=a*a*(3-2*a)
 if not w:return key
 t,x,y,z,u,v,h,f=key
 dx,dy=u-x,v-y;dist=max(.001,hypot(dx,dy));dx/=dist;dy/=dist
 return [t,x+w*(.13*dx-.04*dy),y+w*(.13*dy+.04*dx),z+.115*w,
         u,v,h+.195*w,f-7*w]

def camera(src,m,p,r):
 # Denis sees the suspended speaker and its release beside the hook; Vera's frame
 # is about a moving group and the separated position of the nearer listener.
 camkeys={
 'denis':[(0,-3.48,10.48,1.37,27),(2.2,-3.50,10.49,1.41,27),(4,-3.51,10.41,1.42,28),(5.4,-3.46,10.32,1.28,27),(7.7,-3.4,10.27,1.14,25),(11.3,-3.28,10.44,1.33,26),(14.6,-2.16,12.88,1.16,26),(17,-2.34,13.43,1.06,26),(19.6,-2.66,13.70,.47,26),(23,-3.02,13.82,.38,26)],
 'vera':[(0,2.52,10.39,1.12,26),(1.6,2.80,9.59,1.31,26),(3.1,-3.47,10.48,1.44,28),(5.3,-3.46,10.29,1.30,30),(8,-2.18,12.00,1.07,29),(11.3,-3.26,14.4,1.13,29),(14.6,-2.16,12.98,1.11,29),(17.2,-2.2,13.23,1.08,28),(20.3,-2.67,13.7,.32,30),(23,-3.17,13.8,.34,31)]}[r]
 out=[end(src['camera'])];times=sorted({t/4 for t in range(93)}|{k[0] for k in camkeys})
 for t in times[1:]:
  x,y,j=vector(m['root'],t);u,v,h,f=at(camkeys,t)
  if r=='denis' and 1.65<t<7.9:
   px,py,pz,*_=at(p['f7_portable_monitor']['transform'],t);u,v,h=px,py-.061,pz+.048
  elif r=='vera' and 2.95<t<5.6:
   px,py,pz,*_=at(p['f7_portable_monitor']['transform'],t);u,v,h=px,py-.02,pz+.087
  # Shift from the removed monitor to the actual case as its carrier enters.
  # The previous interpolated point coincided with the operator's chest at
  # 14.31s. A physical subject, not a compensating roll/pitch clamp, keeps
  # the carrier, support and both hands in the same continuous native shot.
  if r=='denis' and 11.5<t<16.8:
   mix=max(0,min(1,(t-11.5)/1.45));mix=mix*mix*(3-2*mix)
   px,py,pz,*_=at(p['civic_crate_a']['transform'],t)
   u+=(px-u)*mix;v+=(py-v)*mix;h+=(pz+.22-h)*mix
  if r=='denis' and 16.8<=t<=20.0:
   px,py,pz,*_=at(p['civic_crate_a']['transform'],t);u,v,h=px,py,pz+.22
  if r=='vera' and (17.85<=t<=19.65):
   key='civic_crate_a' if t<18.95 else 'civic_crate_b';px,py,pz,*_=at(p[key]['transform'],t);u,v,h=px,py,pz+.22
  eye=.162;ds=max(.001,hypot(u-x,v-y));z=(1.552 if r=='denis' else 1.515)+height(x,y)+.006*sin((t+54)*1.72)
  key=[round(t,5),x+eye*(u-x)/ds,y+eye*(v-y)/ds,z,u,v,h,f]
  out.append(setdown_lens(key,(t-16.75)/1.50) if r=='denis' else key)
 return out
def create(root=ROOT,attach=False):
 root=Path(root);idx=load(root/'art/units/E07.json')['shots'];result={}
 dress=V+'e07_monitor_transfer.glb';m=add(detail());m.emit(root/dress);finish(root/dress)
 for i,r in enumerate(('denis','vera')):
  num=i+1;prev=idx['E07.S02.P0'+str(7+i)];s=load(root/prev['clip']);a,p=motion(s);p['f7_time_leaf_1']={'visible':[[0,0],[D,0]]};p['f7_time_leaf_2']={'visible':[[0,0],[D,0]]}
  clip=V+f'clips/ce07s03p{num:02}.json'
  write(root/clip,dict(version=1,clock='shot',baked=True,duration=D,camera=camera(s,a[r],p,r),actors=a,props=p));result[f'E07.S03.P{num:02}']=dict(set='viaduct',setup='measured',model=V+'e07_civic_link.glb',dressing={'model':dress},cast=[dict(role=w,model=V+MODELS[w]+'.glb') for w in a],clip=clip)
 if attach:merge(root,'E07',{'schema':1,'shots':result},result)
 return result
if __name__=='__main__':
 import sys
 create(attach='--attach'in sys.argv)
