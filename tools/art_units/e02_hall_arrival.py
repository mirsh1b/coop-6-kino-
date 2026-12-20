"""E02.S04 final 18 seconds. Real moving vehicle, four rolling wheels, performer inside, same two seats.
The older receipt/stop scene is not replayed; staging follows the continuous 35–53s interval.
"""
from e02_hall_second import *
def make(root=ROOT):
 root=Path(root);cams=load(root/'tests/client/authoring/e02_s04_cameras.json')['tracks'];patch={'schema':1,'shots':{}};reels={};old=load(root/(V+'clips/ce02s04p04.json'));dur=18
 paths={
 'denis':[(.65,-2.08,4.13,-150),(2.15,-1.97,3.83,-23),(3.75,-1.93,3.33,-12),(5.5,-2.12,2.77,-56),(7.13,-2.42,2.55,-76),(10.1,-2.46,2.50,-73),(13.7,-2.47,2.51,-85),(16.3,-2.47,2.54,-95),(18,-2.47,2.54,-94)],
 'vera':[(1.10,1.93,4.34,-41),(2.8,1.71,3.90,-20),(4.32,1.68,3.43,4),(5.7,1.77,3.00,10),(7.5,2.01,2.63,36),(9.05,2.08,2.43,19),(11.3,2.08,2.39,3),(13.9,2.09,2.39,-5),(16.2,2.12,2.41,12),(18,2.13,2.42,8)],
 'timur':[(2.4,-.78,2.15,-136),(4.7,-.63,2.08,-106),(7.5,-.51,1.91,-125),(11.3,-.56,1.84,-98),(14.6,-.61,1.83,-105),(18,-.60,1.82,-114)],
 'asya':[(2.8,1.03,2.68,-114),(5.0,.95,2.47,-91),(7.7,.74,2.32,-111),(10.6,.68,2.32,-120),(14.3,.57,2.30,-108),(18,.51,2.27,-112)],
 'lida':[(2.9,3.23,4.80,-106),(5.8,3.12,4.59,-126),(7.5,2.94,4.28,-85),(9.1,2.61,4.16,-70),(10.9,2.06,4.07,-87),(12.8,1.72,3.73,-34),(15.2,1.67,3.16,4),(18,1.72,2.97,17)],
 'gleb':[(0,.95,.20,-56),(1.6,.79,.10,-61),(3.4,.51,-.03,-64),(5.4,.14,-.12,-66),(7.6,-.25,-.28,-64),(9.2,-.55,-.33,-67),(10.1,-.60,-.33,-69),(11.7,-.57,-.25,-24),(13.8,-.52,.05,30),(15.8,-.36,.41,153),(18,-.29,.50,148)]}
 actors={}
 for j,(n,p) in enumerate(paths.items()):
  src=old['actors'].get(n);t0=([0,*position(old,n)] if src else p[0]);route=p if src else p[1:]
  neck=[(0,*tail(src,'neck')) if src else (0,8,-11,0),(2.4+j*.12,5,8-j,1),(5.8,12,-8+j/2,1),(8.64,4,10,-1),(10.7,8,7,-1),(13.0,12,-6,0),(15.7,3,7,0),(18,5,4,1)]
  sp=[(0,*(tail(src,'spine') if src and 'spine'in src else [0,0,0])),(3.2,5,3,1),(7.4,6,-3,1),(10.7,8,2,-1),(14.5,4,0,0),(18,2,0,0)]
  dp=None
  if n=='timur':dp=[(0,-.23),(1.4,-.06),(2.2,0),(18,0)]
  if n=='denis':dp=[(0,-.10),(1.2,-.08),(3.3,0),(6.1,-.10),(8.2,-.12),(11.5,-.08),(18,-.07)]
  if n=='gleb':dp=[(0,-.245),(3,-.24),(8,-.23),(10,-.235),(12,.0),(18,0)]
  a=rig([t0,*route],neck,sp,dp);prev=None
  if src:prev={k:tail(src['feet'],k) for k in ('l','r')}
  if prev:
   for q in prev.values():q[2]-=floor(q[0],q[1])
  bake(a,dur,prev)
  for marks in a['feet'].values():
   for q in marks:q[3]+=floor(q[1],q[2])
  a['elevation']=[[t,floor(*vector(a['root'],t)[:2])] for t in (i/8 for i in range(8*dur+1))]
  actors[n]=a
 for j,(n,p) in enumerate(old['actors'].items()):
  if n in actors:continue
  a=hold(p,17,dur);a['neck']=[[0,*tail(p,'neck')],[3.6,4,10-j,0],[8.5,1,-7+j,1],[14.5,4,11-j,2],[18,1,7,0]];actors[n]=a
 # Front bumper rests just before a painted perpendicular line at x=-1.65.
 # New lane at y=-1.88 never intersects the sign carriage, truck or pedestrians.
 move=[(0,6.60,-1.88,0),(1.6,5.50,-1.88,.003),(3.0,4.12,-1.88,.002),(4.80,2.41,-1.88,0),(6.4,1.28,-1.88,.002),(7.7,.66,-1.88,-.004),(8.33,.49,-1.88,-.008),(8.61,.475,-1.88,.004),(8.96,.475,-1.88,0),(18,.475,-1.88,0)]
 stand=[(0,.71,-.07,0,-13),(1.6,.57,-.17,0,-13),(3.4,.30,-.30,0,-11),(5.4,-.07,-.38,0,-9),(7.6,-.46,-.53,0,-7),(9.2,-.76,-.55,0,-6),(9.70,-.79,-.56,0,-6),(18,-.79,-.56,0,-6)]
 samples=alltimes(dur,move,stand);gear={n:hold(v,17,dur) for n,v in old['props'].items() if n not in ['sq_phone_v','sq_wipe','sq_pen','sq_display','phone']}
 gear['arrival_car']=tr(*[(t,x,y,z) for t,x,y,z in move])
 for hub in ('lf','lr','rf','rr'):gear['arrival_hub_'+hub]=tr(*[(t,0,0,0,math.degrees((move[0][1]-x)/.33),0,0) for t,x,y,z in move])
 # -90 about Z: lateral seat offset maps onto world -Y; forward maps to world -X.
 def carpos(t,lx,ly,lz):
  cx,cy,cz=at(move,t);return [cx+ly,cy-lx,cz+lz]
 driver=rig([(t,*carpos(t,-.405,.005,0)[:2],-90) for t,x,y,z in move],[(0,1,5,0),(3.5,4,-8,0),(7.1,5,5,0),(8.6,12,8,1),(10.5,2,-11,0),(14.5,4,-17,0),(18,4,-14,0)],[(0,8,0,0),(7.4,8,-2,0),(8.57,12,0,0),(10.65,7,0,0),(18,7,1,0)],[(0,-.43),(18,-.43)])
 driver['elevation']=[[t,z] for t,x,y,z in move];driver['feet']={};driver['hands']={}
 for h,lx in [('l',-.282),('r',-.526)]:
  driver['feet'][h]=[[t,*carpos(t,lx,-.405,.292)] for t in samples]
  contact(driver,h,[(t,*carpos(t,lx,-.355,.953),1) for t in samples],[(0,.58),(7.6,.55),(9.4,.48),(18,.50)])
 actors['worker']=driver
 gear['arrival_stand']=tr(*[(t,x,y,z,0,0,yaw) for t,x,y,z,yaw in stand])
 sign=[];gh={'r':[],'l':[]}
 for t in samples:
  sx,sy,sz,sa=at(stand,t);px,py=turn(0,.018,sa);sign.append((t,sx+px,sy+py,.60,88,0,sa))
  for side,vv in [('l',.139),('r',-.139)]:
   px,py=turn(vv,.053,sa);gh[side].append((t,sx+px,sy+py,.808,param([(0,1),(9.9,1),(10.7,0),(18,0)],t)))
 gear['fallen']=transform_at('fallen',sign,(-.70,-.51,.07))
 for h,vv in gh.items():contact(actors['gleb'],h,vv,[(0,.62),(9.9,.62),(10.7,0),(18,0)])
 # Camera sees one paper object only. Neutral reverse on Denis; physical
 # preprinted fields and empty line are geometry only on the Vera-side GLB.
 paper=[];ph=[];reel=[];plug=[];lh=[];right=[]
 oldpaper=tail(old['props']['room_docket'],'transform')[:6];prior=tail(old['props']['desk_reel'],'transform');last=prior[5];last_paper=oldpaper[5]
 old_neutral=tail(old['actors']['denis']['hands']['r'],'keys')
 for t in samples:
  x,y,yaw=vector(actors['vera']['root'],t);dx,dy=turn(-.138,-.239,yaw);rz=interpolate_angle(last_paper,yaw-17);last_paper=rz
  weight=param([(0,0),(.68,.25),(1.85,1),(18,1)],t);d=[x+dx,y+dy,1.29+floor(x,y),52,0,rz]
  state=[q+(v-q)*weight for q,v in zip(oldpaper,d)];paper.append((t,*state))
  xx,yy,zz,rx,ry,rz=state;ang=math.radians(rx);px,py=turn(-.081,-.041*math.cos(ang),rz);ph.append((t,xx+px,yy+py,zz-.041*math.sin(ang),1))
  ax,ay,az=vector(actors['denis']['root'],t);dx,dy=turn(.135,-.19,az);ori=interpolate_angle(last,az);last=ori;rv=[ax+dx,ay+dy,1.06+floor(ax,ay),0,0,ori];reel.append((t,*rv));px,py=turn(-.042,-.030,ori);plug.append((t,rv[0]+px,rv[1]+py,rv[2]-.414,0,0,ori));px,py=turn(.025,-.018,ori);lh.append((t,rv[0]+px,rv[1]+py,rv[2]-.015,1))
  wt=param([(0,1),(.29,.97),(.9,0),(6.7,0),(7.53,1),(8.27,1),(9.13,0),(18,0)],t)
  tar=old_neutral[:3] if t<2 else [-2.70,2.563,1.328]
  right.append((t,*tar,wt))
 gear['room_docket']=tr(*paper);gear['desk_reel']=tr(*reel);gear['desk_cable']=tr(*reel);gear['desk_cable']['morph']={'part':[[0,0],[18,0]],'open':[[0,0],[18,0]],'hang':[[0,1],[18,1]]};gear['desk_plug']=tr(*plug)
 contact(actors['denis'],'l',lh,[(0,.39),(18,.35)]);contact(actors['denis'],'r',right,[(0,.39),(.8,0),(7.6,.22),(8.27,.22),(9.12,0),(18,0)]);contact(actors['vera'],'r',ph,[(0,.45),(9.13,.37),(18,.42)])
 for i,seat in enumerate(SEATS,5):
  pp=deepcopy(gear);aa=deepcopy(actors);source=load(root/(V+'clips/ce02s04p0'+str(i-2)+'.json'))
  for k in ('sq_display','sq_pen','sq_wipe','sq_arrow'):
   if k in source['props']:pp[k]=hold(source['props'][k],17,dur)
  for n in ('denis','vera'):
   k='sq_phone_'+n[0] if n==seat else 'phone';pivot=({'denis':(.97,1.41,1.13),'vera':(2.36,1.70,1.15)}[n] if n==seat else (-2.87,2.83,1.11))
   if n=='denis':pp[k]=hold(source['props'][k],17,dur);continue
   prev=tail(source['props'][k],'transform');ori=prev[5];v=[];hk=[]
   for t in samples:
    x,y,a=vector(aa[n]['root'],t);ox,oy=turn(.12,-.22,a);ori=interpolate_angle(ori,a+180);z=1.13+floor(x,y)+.022*math.sin(1.3*(t+35))
    pos=(x+ox,y+oy,z) if t else tuple(pivot[j]+prev[j] for j in range(3));v.append((t,*pos,0,0,ori));hk.append((t,pos[0],pos[1],pos[2]-.022,1))
   pp[k]=transform_at(k,v,pivot);contact(aa[n],'l',hk,[(0,.34),(18,.32)])
  sid='E02.S04.P0'+str(i);clip=V+'clips/ce02s04p0'+str(i)+'.json'
  patch['shots'][sid]={'set':'courtyard','setup':'measured','model':V+'set06.glb','dressing':{'model':V+'e02_s04_arrival_'+seat[0]+'.glb'},'cast':[{'role':k,'model':V+MODELS[k]+'.glb'} for k in aa],'clip':clip}
  reels[clip]={'version':1,'baked':True,'clock':'shot','duration':dur,'camera':cams[sid]['camera'],'actors':aa,'props':pp}
 return patch,reels
def param(keys,t):return at(keys,t)[0]
if __name__=='__main__':
 p,r=make()
 for name,c in r.items():write(ROOT/name,c)
 merge_unit(ROOT,'E02',p,p['shots']);print('final pair, 18 additional unique seconds; 53 total; still not A/V approval')
