"""E02.S04 middle 17 seconds: physically continuous counter handoff and a measured unspooling cable."""
from e02_hall import *
def floor(x,y):
 if -2.72<x<-.98 and y>=1.56:return .432 if y>=2.67 else .288 if y>=2.12 else .144
 return terrain(x,y)
def make(root=ROOT):
 root=Path(root);cams=load(root/'tests/client/authoring/e02_s04_cameras.json')['tracks'];patch={'schema':1,'shots':{}};reels={};old=load(root/(V+'clips/ce02s04p02.json'));dur=17
 routes={
 'denis':[(1.25,-2.33,1.53,-58),(2.7,-2.40,1.89,-21),(5.5,-2.41,1.97,-18),(7.7,-2.39,1.98,-12),(9.05,-2.33,2.10,55),(10.4,-2.25,2.39,150),(12.2,-2.15,2.92,163),(14.3,-1.92,3.60,166),(15.8,-2.07,4.10,-168),(17,-2.08,4.13,-150)],
 'vera':[(1.5,2.11,4.76,104),(3.3,2.08,4.79,96),(5.8,2.13,4.80,79),(8.2,2.13,4.75,79),(10.8,2.17,4.66,79),(12.4,2.16,4.63,82),(14.1,2.12,4.53,64),(15.6,2.01,4.44,26),(17,1.98,4.42,25)],
 'asya':[(1.2,2.85,4.28,-17),(2.65,2.74,4.29,-36),(4.1,2.54,4.21,-69),(5.8,2.18,4.14,-75),(7.5,1.87,4.11,-38),(9.3,1.69,3.66,-24),(11.3,1.68,3.18,-19),(13.5,1.51,2.83,-75),(15.5,1.22,2.67,-101),(17,1.05,2.69,-107)],
 'timur':[(1,.23,2.23,160),(2.7,.32,2.07,164),(4.5,.29,2.00,-169),(6.1,-.05,2.07,-124),(8.4,-.61,2.00,-108),(10.3,-.63,1.95,-106),(12.4,-.64,2.02,-109),(15.5,-.63,2.13,-150),(17,-.61,2.14,-146)],
 'porterb':[(2,.69,2.12,-67),(5,.63,2.06,22),(8,.81,1.89,66),(11,1.14,1.87,72),(14.5,1.26,1.89,39),(17,1.28,1.88,33)],
 'portere':[(3.3,2.03,5.22,12),(7,1.99,5.34,-41),(11.3,1.88,5.43,-45),(14,1.75,5.41,-52),(17,1.75,5.41,-53)],
 'lida':[(0,3.54,5.40,-105),(1.6,3.40,5.12,-89),(3.1,3.22,4.78,-76),(4.9,3.15,4.67,-76),(7.2,3.10,4.66,-78),(10.5,3.09,4.64,-73),(12.1,3.13,4.69,-89),(14.6,3.19,4.78,-101),(17,3.23,4.80,-102)]}
 actors={}
 for j,(n,p) in enumerate(routes.items()):
  src=old['actors'].get(n);t0=([0,*position(old,n)] if src else p[0]);route=p if src else p[1:]
  neck=[(0,*tail(src,'neck')) if src else (0,1,-9,0),(2.3+j*.09,5,8-j,1),(4.30,11,-11,0),(7.5,8,7,-1),(10.8,10,-4,0),(13.3,-1,12,-2),(15.6,3,7,0),(17,2,7,1)]
  sp=[(0,*(tail(src,'spine') if src and 'spine'in src else [0,0,0])),(3.2,8,3,1),(6.5,3,0,0),(11,9,3,-2),(15.8,4,0,0),(17,1,-1,0)]
  dp=[(0,0),(1.09,-.41),(1.86,-.665),(2.15,-.655),(2.55,-.365),(3.3,-.10),(5,-.10),(10,-.09),(14.55,-.34),(15.5,-.62),(16.22,-.68),(16.65,-.42),(17,-.23)] if n=='timur' else None
  if n=='denis':dp=[(0,0),(13,0),(15.9,-.10),(17,-.10)]
  if n=='lida':dp=[(0,0),(1.6,-.035),(2.65,-.08),(3.8,-.03),(5.5,0),(17,0)]
  a=rig([t0,*route],neck,sp,dp)
  # Bake on a neutral plane, then add actual height at each foot independently;
  # subtract the old floor first because its final marks already include it.
  prev=None
  if src:prev={k:tail(src['feet'],k) for k in ('l','r')}
  if prev:
   for q in prev.values():q[2]-=floor(q[0],q[1])
  bake(a,dur,prev)
  for marks in a['feet'].values():
   for q in marks:q[3]+=floor(q[1],q[2])
  a['elevation']=[[t,floor(*vector(a['root'],t)[:2])] for t in (i/8 for i in range(8*dur+1))]
  actors[n]=a
 for j,n in enumerate(RIDERS):
  a=hold(old['actors'][n],18,dur);a['neck']=[[0,*tail(old['actors'][n],'neck')],[5.3,2,7+j*3,-1],[10.5,3,-5-j*2,0],[17,2,3,1]];actors[n]=a
 # The three cloth poses have the same topology and explicit endpoint positions in reel space.
 cable_states=[(0,0,0,0),(1.4,0,0,0),(3.05,.72,0,0),(4.15,1,0,0),(5.95,0,1,0),(7.65,0,1,0),(9.17,0,0,1),(17,0,0,1)]
 ep=[(-.132,-.010,-.056),(-.272,-.058,-.118),(-.421,-.105,-.145),(-.042,-.030,-.414)]
 sheet=[(0,2.89,4.51,1.203,0,0,-9),(2.25,2.89,4.51,1.203,0,0,-9),(3.05,2.84,4.54,1.224,18,0,-13),(4.30,2.76,4.58,1.258,47,0,-23),(6.45,2.65,4.59,1.273,55,0,-29),(9.6,2.65,4.59,1.273,55,0,-29),(10.8,2.61,4.60,1.281,53,0,-25),(11.55,2.54,4.61,1.31,46,0,-21),(12.8,2.44,4.54,1.338,52,0,-23),(14.2,2.34,4.46,1.31,55,0,-19),(15.8,2.20,4.29,1.28,51,0,-22),(17,2.17,4.25,1.27,49,0,-25)]
 board=[(t,x,y,z-.002,rx,ry,rz) for t,x,y,z,rx,ry,rz in sheet if t<=10.8]+[(11.55,2.68,4.61,1.248,46,0,-28),(12.75,2.80,4.65,1.211,14,0,-15),(13.8,2.86,4.64,1.199,0,0,-13),(17,2.86,4.64,1.199,0,0,-13)]
 stub0=tail(old['props']['room_stub'],'transform');slip=[(0,*stub0[:6]),(.65,*stub0[:6]),(1.7,2.61,4.70,1.278,31,0,-46),(2.52,2.48,4.83,1.208,9,0,-29),(2.95,2.48,4.84,1.196,0,0,-25),(17,2.48,4.84,1.196,0,0,-25)]
 samples=alltimes(dur,cable_states,sheet,board,slip);common={n:hold(v,18,dur) for n,v in old['props'].items() if n not in ['sq_phone_v','sq_wipe','sq_pen','sq_display','phone']}
 common['room_docket']=tr(*sheet);common['room_clipboard']=tr(*board);common['room_stub']=tr(*slip)
 def point(q,offset):
  x,y,z,rx,ry,az=q[:6];a=math.radians(rx);xx,yy=turn(offset[0],offset[1]*math.cos(a)-offset[2]*math.sin(a),az)
  return [x+xx,y+yy,z+offset[1]*math.sin(a)+offset[2]*math.cos(a)]
 def param(keys,t):return at(keys,t)[0]
 reel=[];plug=[];grab={'r':[],'l':[]};crate=[];crhands={'r':[],'l':[]};handoff={('lida','r'):[],('vera','r'):[],('asya','r'):[]}
 lift=[(0,0),(.9,0),(1.9,.05),(2.65,.42),(3.55,.65),(12.6,.65),(14.20,.50),(15.5,.20),(16.20,0),(17,0)]
 reelpitch=[(0,.84),(1.0,.91),(1.95,1.14),(3.15,1.21),(6.7,1.22),(8.7,1.15),(11.6,1.06),(17,1.06)]
 for t in samples:
  x,y,yaw=vector(actors['denis']['root'],t);dx,dy=turn(.135,-.19,yaw);rz=yaw;z=floor(x,y)+param(reelpitch,t)
  rv=[x+dx,y+dy,z,0,0,rz];reel.append((t,*rv));w=at(cable_states,t);weights=[1-sum(w),*w];tip=tuple(sum(j*k[i] for j,k in zip(weights,ep)) for i in range(3));tip=point(rv,tip);plug.append((t,*tip,0,0,rz))
  # First left hand pockets its handset; then it actually supports the spool.
  grab['l'].append((t,*point(rv,(.025,-.018,-.015)),param([(0,0),(.78,0),(1.65,1),(17,1)],t)))
  grip=param([(0,0),(1.1,0),(2,.99),(7.7,.99),(8.6,0),(13.3,0),(15.6,0),(16.36,1),(17,1)],t)
  # Once tucked in, the trained palm meets the actual open left-door pull.
  if t>13:tip=[-2.24,4.34,1.44]
  grab['r'].append((t,*tip,grip))
  xx,yy,az=vector(actors['timur']['root'],t);ddx,ddy=turn(0,-.243,az);u=param([(0,0),(.9,0),(2.4,1),(17,1)],t)
  cx=.36+(xx+ddx-.36)*u;cy=2.43+(yy+ddy-2.43)*u;ang=-8+((az-180+8+180)%360-180)*u;cz=param(lift,t)
  if t>15.5:
   k=param([(15.5,0),(16.2,1),(17,1)],t);cx+=(-.65-cx)*k;cy+=(2.43-cy)*k
  crate.append((t,cx,cy,cz,0,0,ang))
  for side,m in [('l',-.185),('r',.185)]:
   px,py=turn(m,-.044,ang);crhands[side].append((t,cx+px,cy+py,cz+.230,param([(0,0),(1.05,.1),(1.93,1),(15.8,1),(16.5,0),(17,0)],t)))
  for role,which,pos,weights in [('lida','r',board,[(0,0),(1.25,0),(2.20,1),(13.37,1),(14.23,0),(17,0)]),('vera','r',sheet,[(0,0),(7.38,0),(9.53,.48),(10.6,1),(17,1)]),('asya','r',slip,[(0,.99),(2.65,.99),(3.15,0),(17,0)])]:
   offset={'lida':(.094,.015,0),'vera':(-.081,-.041,0),'asya':(.075,.049,-.006)}[role]
   handoff[role,which].append((t,*point(at(pos,t),offset),param(weights,t)))
 common['desk_reel']=tr(*reel);common['desk_cable']=tr(*reel);common['desk_cable']['morph']={name:[[q[0],q[i]] for q in cable_states] for i,name in enumerate(('part','open','hang'),1)};common['desk_plug']=tr(*plug);common['room_crate']=tr(*crate)
 for side in ['r','l']:
  contact(actors['denis'],side,grab[side],[(0,.10),(2.05,.62),(7.5,.52),(10.2,.25),(16.5,.39),(17,.39)])
  contact(actors['timur'],side,crhands[side],[(0,0),(1.9,.66),(15.6,.60),(16.9,.05),(17,.05)])
 for (n,side),keys in handoff.items():contact(actors[n],side,keys,[(q[0],q[-1]*.45) for q in keys])
 for i,seat in enumerate(SEATS,3):
  source=load(root/(V+'clips/ce02s04p0'+str(i-2)+'.json'));pp=deepcopy(common);aa=deepcopy(actors)
  for k in ('sq_display','sq_pen','sq_wipe','sq_arrow'):
   if k in source['props']:pp[k]=hold(source['props'][k],18,dur)
  for n in ('denis','vera'):
   k='sq_phone_'+n[0] if n==seat else 'phone';pivot=({'denis':(.97,1.41,1.13),'vera':(2.36,1.70,1.15)}[n] if n==seat else(-2.87,2.83,1.11));prev=tail(source['props'][k],'transform');ori=prev[5];v=[];hk=[]
   for t in samples:
    x,y,a=vector(aa[n]['root'],t);ox,oy=turn(.11 if n=='denis' else .12,-.23 if n=='denis' else -.22,a);ori=interpolate_angle(ori,a+180)
    z=(1.06 if n=='denis' else 1.13)+floor(x,y)+(.022*math.sin(1.3*(t+18)))
    if n=='denis':z-=param([(0,0),(.8,.19),(17,.19)],t)
    pos=(x+ox,y+oy,z) if t else tuple(pivot[j]+prev[j] for j in range(3));v.append((t,*pos,0,0,ori));hk.append((t,pos[0],pos[1],pos[2]-.022,1))
   pp[k]=transform_at(k,v,pivot)
   if n=='denis':pp[k]['visible']=[[0,1],[.73,1],[.86,0],[17,0]]
   else:contact(aa[n],'l',hk,[(0,.30),(17,.34)])
  sid='E02.S04.P0'+str(i);clip=V+'clips/ce02s04p0'+str(i)+'.json'
  patch['shots'][sid]={'set':'courtyard','setup':'measured','model':V+'set06.glb','dressing':{'model':V+'e02_s04_desk_'+seat[0]+'.glb'},'cast':[{'role':k,'model':V+MODELS[k]+'.glb'} for k in aa],'clip':clip}
  reels[clip]={'version':1,'baked':True,'clock':'shot','duration':dur,'camera':cams[sid]['camera'],'actors':aa,'props':pp}
 return patch,reels
if __name__=='__main__':
 p,r=make()
 for name,c in r.items():write(ROOT/name,c)
 merge_unit(ROOT,'E02',p,p['shots']);print('2 more views; 17 additional unique seconds; not audiovisual approval')
