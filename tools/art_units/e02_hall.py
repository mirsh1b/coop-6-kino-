"""E02.S04 staging. The first 18 s is one shared lift, set-down, falling stub and recovery.
The editorial countershot keeps its own physical role layer; do not grant any later view implicitly.
"""
from pathlib import Path
import math
from copy import deepcopy
from e02_receiving import (ROOT,V,SEATS,RIDERS,MODELS,load,write,at,window,turn,anchor,transform_at,tail,rig,tr,bake,vector)
from merge_unit import write as merge_unit
def position(old,n):return tail(old['actors'][n],'root')
def hold(v,t,end=18):
 if isinstance(v,dict):return {k:hold(q,t,end) for k,q in v.items()}
 if isinstance(v,list) and v and isinstance(v[0],list):
  q=at(v,t);return [[0,*q],[end,*q]]
 return deepcopy(v)
def terrain(x,y):
 # Real reception floor, 10cm, with the modeled rubber threshold.
 if 1.22<=x<=2.225 and 2.98<y<3.55:return (y-2.98)/.57*.102
 if x>.70 and y>=3.55:return .102
 return 0
def seated_feet(a,old,duration):
 prev={k:tail(old['feet'],k) for k in ('r','l')}
 bake(a,duration,prev)
 for marks in a['feet'].values():
  # Add floor from the planted foot, not from its companion's route progress.
  for q in marks:q[3]+=terrain(q[1],q[2])*min(q[0]/.8,1)
 a['elevation']=[[t,terrain(*vector(a['root'],t)[:2])*min(t/.8,1)] for t in (i/8 for i in range(int(duration*8)+1))]
def actor_at(old,name,route,end,necks=(),spine=(),drop=None):
 src=old['actors'][name];a=rig([(0,*position(old,name)),*route],
           [(0,*tail(src,'neck')),*necks] if necks else [(0,*tail(src,'neck')),(end,3,6,0)],
           [(0,*src.get('spine',[[0,0,0,0]])[-1][1:]),*spine] if spine else [(0,0,0,0),(end,0,0,0)],drop)
 seated_feet(a,src,end)
 return a
def alltimes(end,*lists):return sorted({*[i/8 for i in range(8*end+1)],*[q[0] for ls in lists for q in ls]})
def interpolate_angle(previous,az):return previous+(az-previous+180)%360-180
def contact(actor,side,seq,grip):anchor(actor,side,seq,grip)
def intake(root):
 old=load(root/(V+'clips/ce02s03p06.json')); end=18
 paths={
 'denis':[(1.4,1.10,1.66,35),(3.8,.74,1.52,150),(7.7,.16,1.57,-160),(11.3,-.56,1.47,-102),(14.6,-1.47,1.25,-93),(18,-2.16,1.37,-132)],
 'vera':[(1.5,2.14,1.66,156),(3.9,2.07,2.21,-175),(6.1,2.0,2.58,151),(9.1,1.90,2.86,171),(12.3,1.65,3.55,158),(15,1.94,4.31,132),(18,2.10,4.74,97)],
 'asya':[(1,1.75,3.18,163),(2.2,1.72,3.48,175),(3.7,1.82,3.94,134),(5.5,2.22,4.16,85),(7.3,2.33,4.14,-57),(9.1,2.30,4.15,-45),(10.2,2.31,4.17,-40),(11.5,2.66,4.17,-40),(12.7,2.88,4.23,-25),(15,2.90,4.23,-21),(18,2.90,4.23,-24)],
 'timur':[(.65,.32,2.49,107),(1.6,.72,2.49,112),(2.9,1.29,2.49,95),(4.1,1.40,2.43,136),(6.2,1.14,2.37,110),(8.2,.62,2.30,97),(11,.28,2.30,103),(15,.22,2.29,142),(18,.19,2.30,148)],
 'porterb':[(.65,.40,2.95,62),(1.65,.69,2.72,95),(2.6,1.28,2.31,139),(3.0,1.52,2.29,146),(4.1,1.67,2.52,172),(5.35,1.70,2.94,173),(6.55,1.73,3.64,172),(7.5,1.77,3.77,167),(9,1.85,3.80,163),(10.2,1.73,3.62,-2),(11.8,1.54,2.93,-48),(13.9,1.03,2.58,-73),(16,.78,2.20,-83),(18,.74,2.17,-65)],
 'portere':[(.65,1.45,3.02,40),(1.7,1.49,3.15,-39),(2.8,1.68,3.38,-10),(3.7,1.72,3.69,-8),(5.3,1.78,4.15,-12),(6.65,1.83,4.91,-8),(7.6,1.85,5.02,-4),(9.0,1.88,4.93,2),(11.4,2.04,5.06,22),(14.4,2.11,5.10,39),(18,2.02,5.15,21)]}
 actors={}
 for j,(n,p) in enumerate(paths.items()):
  head=[(1.6,5,-11+j,0),(3.2,13,12-j,2),(6.5,17,-8,0),(7.7,26,6,0),(9.6,13,-8,1),(13.2,3,13,-1),(15.6,9,-5,2),(18,3,6,0)]
  spine=[(2.4,3,-2,0),(3.15,13,0,0),(4.2,7,-4,0),(6.7,8,2,1),(7.6,14,-3,2),(9.4,7,0,0),(13,1,-1,0),(18,0,0,0)]
  drop=None
  if n in ('porterb','portere'):drop=[(0,0),(1.2,0),(2.65,-.30),(3.3,-.247),(5.5,-.25),(6.68,-.22),(7.10,-.395),(7.7,-.34),(8.6,-.19),(10.1,0),(18,0)]
  if n=='timur':drop=[(0,0),(.48,-.17),(1.45,-.26),(3.1,-.25),(7,-.19),(9.8,-.12),(11.4,0),(18,0)]
  if n=='asya':
   spine=[(2.4,3,-2,0),(6.85,5,-3,0),(7.7,10,-10,0),(8.45,40,-9,3),(9.1,46,-7,4),(10.25,20,1,1),(11.6,2,8,0),(15,3,4,0),(18,2,5,0)]
   drop=[(0,0),(7.55,0),(8.50,-.64),(9.14,-.69),(10.1,-.38),(11.4,0),(18,0)]
  actors[n]=actor_at(old,n,p,end,head,spine,drop)
 for j,n in enumerate(RIDERS):
  s=old['actors'][n];a=hold(s,old['duration']);a['neck']=[[0,*tail(s,'neck')],[3.6,3,-8,0],[7.9,2,15-j*7,1],[13,1,19-j*5,2],[18,4,9-j*3,0]];actors[n]=a
 cargo=[(0,.77,2.85,0),(.5,.77,2.85,0),(1.5,1.18,2.85,0),(2.65,1.70,2.85,0),(3,1.70,2.85,0),(4.65,1.70,2.85,0),(6.2,1.34,2.83,0),(8.6,.68,2.78,0),(11,.39,2.76,0),(18,.39,2.76,0)]
 chair=[(t,x,y,.202) for t,x,y,z in cargo[:4]]+[(2.92,1.70,2.85,.222),(3.30,1.70,2.92,.309),(3.90,1.72,3.15,.314),(4.9,1.73,3.51,.326),(5.65,1.76,3.84,.318),(6.53,1.83,4.32,.306),(6.75,1.85,4.40,.282),(7.10,1.85,4.40,.102),(18,1.85,4.40,.102)]
 spread=[[0,0],[6.88,0],[7.27,.25],[7.60,.53],[8.46,.92],[8.9,1],[18,1]];cyaw=-91
 release=[[0,0],[1.0,0],[2.5,.4],[2.94,1],[7.1,1],[7.31,.92],[8.9,.76],[9.8,0],[18,0]]
 times=alltimes(18,cargo,chair,spread,release)
 props={n:hold(v,16) for n,v in old['props'].items() if n not in ['phone','sq_wipe','sq_phone_v','sq_pen','sq_display']}
 props['trolley']=transform_at('trolley',[(t,x,y,z,0,0,-192) for t,x,y,z in cargo]);props['chair']=transform_at('chair',[(t,x,y,z,0,0,cyaw) for t,x,y,z in chair])
 props['room_cover']=tr(*[(t,x,y,z,0,0,cyaw) for t,x,y,z in chair]);props['room_cover']['morph']={'spread':spread}
 def attached(t,loc):
  x,y,z=at(chair,t);dx,dy=turn(*loc[:2],cyaw);return x+dx,y+dy,z+loc[2]
 # Same arm, ring and tape that ended the previous scene.
 for n,ds,ang in [('sq_wrap',(-.385,.012,.696),0),('sq_buckle',(-.411,.054,.733),89),('sq_arrow',(-.350,-.042,.71),0)]:
  props[n]=tr(*[(t,*attached(t,ds),16 if n=='sq_buckle' else 0,0,cyaw+ang) for t in times])
 # Leave the aisle completely; both people physically keep the chair aloft between
 # the cart and the room floor. Four contact points (two per handler) avoid a mime lift.
 for n,gside,sign in [('porterb','r',1),('portere','l',-1)]:
  for side in ['r','l']:
   sg=1 if side==gside else -1
   k=[];weight=[]
   boardhand=hold(old['actors'][n].get('hands',{}).get(side,{}),16).get('keys',[[0,0,0,0,0]])[0][1:]
   for t in times:
    f=at(spread,t)[0];x,y,z=attached(t,(sign*(.35+.061*f),.02+sg*.105, .480+.205*f))
    wt=at(release,t)[0]
    if t<2.6:
     p=at([[0,0],[.82,0],[2.6,1]],t)[0];x=boardhand[0]+(x-boardhand[0])*p;y=boardhand[1]+(y-boardhand[1])*p;z=boardhand[2]+(z-boardhand[2])*p
     if side==gside:wt=at([[0,1],[.55,.97],[1.1,0],[1.55,0],[2.6,.72]],t)[0]
    k.append((t,x,y,z,wt))
   contact(actors[n],side,k,[(0,.55 if side==gside else 0),(.9,.06),(2.95,.76),(7.15,.69),(8.9,.24),(9.8,.04),(18,.04)])
 # Gently seat the old board on the shelf loaded directly below its base.
 props['sq_board']=tr((0,-.57,.12,.02,0,0,4),(1.1,-.57,.12,.019,0,0,4),(18,-.57,.12,.019,0,0,4))
 def handle(t):
  x,y,z=at(cargo,t);dx,dy=turn(0,.46,-192);return x+dx,y+dy,z+.85
 contact(actors['timur'],'r',[(t,*handle(t),at([[0,.1],[.4,1],[9.8,1],[10.8,.1],[18,0]],t)[0]) for t in times],[(0,.07),(.4,.68),(9.8,.65),(10.8,.06),(18,0)])
 # Inward door swings on the actual jamb; no panel crosses a cart or a carrier.
 props['rightentry']=tr((0,0,0,0),(.32,0,0,0),(1.70,0,0,0,0,0,-160),(18,0,0,0,0,0,-160))
 props['leftentry']=tr((0,0,0,0),(.18,0,0,0),(1.85,0,0,0,0,0,88),(18,0,0,0,0,0,88))
 props['street_bus']=transform_at('street_bus',[(0,10.05,-.10,0,0,0,0),(2,8.48,-.10,.006,0,0,0),(4.5,7.63,-.10,0,0,0,0),(5.25,7.55,-.10,-.009,0,0,0),(5.65,7.55,-.10,0,0,0,0),(18,7.55,-.10,0,0,0,0)],(4.05,.43,0))
 # Desk stock/reverse; avoid overlapping the set's generic paper with the released stub.
 props['ticket']={'visible':[[0,0],[18,0]]}
 props['room_docket']=tr((0,2.89,4.51,1.203,0,0,-9),(18,2.89,4.51,1.203,0,0,-9))
 props['room_clipboard']=tr((0,2.89,4.51,1.201,0,0,-9),(18,2.89,4.51,1.201,0,0,-9))
 props['room_crate']=tr((0,.36,2.43,0,0,0,-8),(18,.36,2.43,0,0,0,-8))
 x,y,z=attached(7.10,(.29,.032,.69))
 stub=[(0,*attached(0,(.29,.032,.69)),2,16,-91)]
 stub += [(t,*attached(t,(.29,.032,.69)),2,16,-91) for t in times if 0<t<=7.10]
 stub+=[(7.25,x+.051,y-.070,z-.060,14,39,-82),(7.43,x+.114,y-.16,z-.280,-17,63,-60),(7.63,2.085,4.035,.214,9,-16,-43),(7.76,2.117,4.001,.112,2,-3,-35),(7.91,2.127,3.994,.106,0,0,-32),(8.9,2.127,3.994,.106,0,0,-32),(9.13,2.127,3.994,.117,4,0,-32),(9.53,2.19,4.09,.393,27,6,-34),(10.27,2.31,4.254,.847,42,2,-37),(11.5,2.48,4.37,1.093,53,0,-36),(12.86,2.65,4.59,1.25,59,0,-36),(18,2.65,4.59,1.25,59,0,-36)]
 props['room_stub']=tr(*stub);props['room_stub']['visible']=[[0,0],[7.09,0],[7.10,1],[18,1]]
 def stub_hand(t):
  xx,yy,zz,rx,ry,rz=at(stub,t);rx=math.radians(rx);dx,dy=turn(.075,.049*math.cos(rx),rz)
  return xx+dx,yy+dy,zz+.049*math.sin(rx)-.006
 contact(actors['asya'],'r',[(t,*stub_hand(t),at([[0,0],[7.5,0],[8.55,.55],[8.91,.99],[18,.99]],t)[0]) for t in times],[(0,0),(8.56,.04),(9.14,.28),(12,.23),(18,.23)])
 for seat in SEATS:
  source=load(root/(V+'clips/ce02s03p0'+('5' if seat=='denis' else '6')+'.json'))
  gear=deepcopy(props);aa=deepcopy(actors)
  if seat=='vera':gear.pop('sq_arrow');gear['sq_display']=hold(source['props']['sq_display'],16)
  for n,dyaw in [('denis',0),('vera',0)]:
   own=(seat==n);key='sq_phone_'+n[0] if own else 'phone';pivot=({'denis':(.97,1.41,1.13),'vera':(2.36,1.70,1.15)}[n] if own else (-2.87,2.83,1.11))
   prev=tail(source['props'][key],'transform');ori=prev[5];pv=(prev[0]+pivot[0],prev[1]+pivot[1],prev[2]+pivot[2]);hk=[];dk=[]
   for t in times:
    ax,ay,yaw=vector(aa[n]['root'],t);dx,dy=turn(.11 if n=='denis' else .12,-.23 if n=='denis' else -.22,yaw);z=(1.06 if n=='denis' else 1.13)+terrain(ax,ay)+.022*math.sin(t*1.3)*min(t/2,1)
    if t==0:x,y,z=pv
    else:x,y=ax+dx,ay+dy
    ori=interpolate_angle(ori,yaw+180);dk.append((t,x,y,z,0,0,ori));hk.append((t,x,y,z-.022,1))
   gear[key]=transform_at(key,dk,pivot);contact(aa[n],'l',hk,[(0,.28),(5,.33),(13,.37),(18,.34)])
  for key,actor,piv in [('sq_pen','denis',(.98,1.41,1.0)),('sq_wipe','vera',(2.39,1.72,1.12))]:
   if key not in source['props']:continue
   oldq=tail(source['props'][key],'transform');gear[key]=tr((0,*oldq[:6]),(.9,oldq[0]-.013,oldq[1]-.027,oldq[2]-.07,*oldq[3:6]),(18,oldq[0]-.013,oldq[1]-.027,oldq[2]-.07,*oldq[3:6]))
   gear[key]['visible']=[[0,1],[.72,1],[.86,0],[18,0]]
   if key=='sq_pen' or seat=='vera':
    oldh=tail(source['actors'][actor]['hands']['r'],'keys');contact(aa[actor],'r',[(0,*oldh),(.7,oldh[0]-.013,oldh[1]-.027,oldh[2]-.07,1),(1.2,*oldh[:3],0),(18,*oldh[:3],0)],[(0,.28),(.7,.19),(1.2,0),(18,0)])
  yield seat,aa,gear

def make(root=ROOT):
 root=Path(root);cams=load(root/'tests/client/authoring/e02_s04_cameras.json')['tracks'];patch={'schema':1,'shots':{}};reels={}
 for i,(seat,aa,pp) in enumerate(intake(root),1):
  sid='E02.S04.P0'+str(i);clip=V+'clips/ce02s04p0'+str(i)+'.json'
  patch['shots'][sid]={'set':'courtyard','setup':'measured','model':V+'set06.glb','dressing':{'model':V+'e02_s04_room_'+seat[0]+'.glb'},'cast':[{'role':k,'model':V+MODELS[k]+'.glb'} for k in aa],'clip':clip}
  reels[clip]={'version':1,'baked':True,'clock':'shot','duration':18,'camera':cams[sid]['camera'],'actors':aa,'props':pp}
 return patch,reels
if __name__=='__main__':
 p,r=make()
 for name,c in r.items():write(ROOT/name,c)
 merge_unit(ROOT,'E02',p,p['shots']);print(len(r),'grants; 18 shared seconds; not audiovisual acceptance')
