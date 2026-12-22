"""E02.S04K/R: numbered private variants, one pre-approved 12-second scene on any route.
Keep both ballot paths intact. The optional selector stages a single pair, never silently overwrites another.
"""
import sys
from e02_hall_arrival import *
from e02_door_support import support as door_support
def stage_variant(root,kind):
 assert kind in ('K','R');r=kind=='R';dur=12;old=load(root/(V+'clips/ce02s04p06.json'));actors={}
 # Routes start at the actual last curb marks; no instant switch from the room
 # to an already posed closeup. Both authorized variants meet again at the parked car.
 paths={
 'denis':[(.65,-2.36,2.38,-13),(1.6,-2.17,1.90,20),(2.6,-1.91,1.32,31),(3.75,-1.51,.80,45),(4.9,-1.03,.42,48),(6.1,-.60,.07,54),(7.20,-.26,-.20,52),(8.2,-.20,-.25,44),(9.7,-.19,-.24,29 if r else 43),(12,-.20,-.25,46)],
 'vera':[(.7,2.03,2.17,-32),(1.75,1.88,1.69,-29),(2.8,1.58,1.11,-38),(3.83,1.19,.54,-40),(4.8,.82,-.10,-40),(5.35,.64,-.59,-32),(5.82,.64,-.62,-34),(6.50,.66,-.42,-46),(7.55,.73,-.17,-48),(9.3,.75,-.10,-62 if r else -52),(12,.75,-.11,-55)],
 'lida':[(.65,1.57,2.76,-46),(1.95,1.25,2.22,-47),(3.10,.80,1.77,-56),(4.4,.15,1.49,-69),(5.75,-.51,1.23,-64),(6.9,-1.12,.91,-70),(8.60,-1.48,.21,-17),(9.94,-1.51,-.24,3),(12,-1.47,-.37,65)],
 'gleb':[(2.4,-.17,.54,106),(4.1,-.04,.67,110),(6.2,.25,.83,97),(8.1,.38,.89,114),(12,.40,.91,135)],
 'asya':[(2.2,.45,2.31,-113),(5.2,.39,2.46,-162),(8,.37,2.54,-136),(12,.37,2.53,-130)]}
 for j,(n,p) in enumerate(paths.items()):
  src=old['actors'][n]
  sp=[(0,*(tail(src,'spine') if 'spine'in src else [0,0,0])),(2.4,6,-3,1),(5.6,4,0,0),(7.3,9,-2,2),(9.0,5,3,-2),(10.7,3,-1,0),(12,3,1,1)]
  ne=[(0,*tail(src,'neck')),(1.1+j*.12,5,10-j*2,0),(3.4,8,-11,0),(5.75,3,3,1),(7.4,13,-8,0),(8.65,2,7 if r else -9,1),(9.67,6,-10 if r else 11,0),(12,6,6,0)]
  dp=[(0,tail(src,'drop')[0] if 'drop'in src else 0),(1.45,-.04),(4,0),(5.9,-.08),(6.7,-.14),(7.8,-.12),(9.4,-.07),(12,-.07)] if n in ('denis','vera') else None
  if n=='vera':dp=[(0,0),(3.8,0),(4.85,-.13),(5.47,-.22),(6.38,-.16),(7.7,-.11),(9.3,-.07),(12,-.07)]
  a=rig([(0,*position(old,n)),*p],ne,sp,dp);prev={k:tail(src['feet'],k) for k in ('r','l')}
  for q in prev.values():q[2]-=floor(q[0],q[1])
  bake(a,dur,prev)
  for marks in a['feet'].values():
   for q in marks:q[3]+=floor(q[1],q[2])
  a['elevation']=[[t,floor(*vector(a['root'],t)[:2])] for t in (i/8 for i in range(8*dur+1))]
  actors[n]=a
 for j,(n,p) in enumerate(old['actors'].items()):
  if n in actors:continue
  a=hold(p,18,dur);a['neck']=[[0,*tail(p,'neck')],[3.3,2,-3+j,0],[6.4,3,10+j,1],[9.4,4,14-j,-1],[12,3,8,0]];actors[n]=a
 if r:
  # The reopened exchange has its own glances/stances. A small final lifted
  # step settles on the K marks before the single downstream scene begins.
  locked=load(root/(V+'clips/ce02s04kp01.json'))
  for n in ('denis','vera'):
   for side in ('l','r'):
    marks=actors[n]['feet'][side];target=tail(locked['actors'][n]['feet'],side);start=at(marks,10.96);gap=math.hypot(start[0]-target[0],start[1]-target[1]);assert gap<.19
    if max(abs(x-y) for x,y in zip(marks[-1][1:],target))<.00005:continue
    tmp=[q for q in marks if q[0]<10.96]
    for j in range(10):
     u=j/9;f=u*u*(3-2*u);q=[a+(b-a)*f for a,b in zip(start,target)];q[2]+=min(.038,gap*.38)*math.sin(math.pi*u)**1.4
     tmp.append([10.96+.77*u,*q])
    tmp.append([12,*target]);actors[n]['feet'][side]=tmp
 # Door/pane motion is separate from the parked chassis. A left-hand pull is
 # physically a rotation around the original hinge. The glass descends inside its door.
 opening=[(0,0),(4.70,0),(5.40,0),(5.89,8),(6.55,34 if r else 31),(7.15,51 if r else 48),(7.65,58),(8.18,54),(8.72,55),(12,55)]
 pane=[(0,0),(.94 if r else .72,0),(2.10 if r else 1.8,-.194),(2.70 if r else 2.5,-.405),(3.10 if r else 3.0,-.415),(12,-.415)]
 times=alltimes(dur,opening,pane);common={n:hold(v,18,dur) for n,v in old['props'].items() if n not in ['sq_phone_v','sq_wipe','sq_pen','sq_display','phone']}
 common['decision_leftdoor']=tr(*[(t,0,0,0,0,0,ang) for t,ang in opening]);common['decision_pane']=tr(*[(t,0,0,z) for t,z in pane])
 common['decision_open_sign']=tr((0,1.97,3.47,1.93),(12,1.97,3.47,1.93))
 def edge(t,local):
  a=param(opening,t);dx,dy=turn(*local[:2],a)
  # Driver's hinge is at (-.835,-.55,.65) in a -90-degree local car.
  return [-.075+dy,-1.045-dx,.65+local[2]]
 def aim(q,off):
  x,y,z,rx,ry,rz=q[:6];a=math.radians(rx);dx,dy=turn(off[0],off[1]*math.cos(a)-off[2]*math.sin(a),rz);return [x+dx,y+dy,z+off[1]*math.sin(a)+off[2]*math.cos(a)]
 srcnote=tail(old['props']['room_docket'],'transform')[:6];lastpaper=srcnote[5];paper=[];note=[];vh=[];vr=[];dh=[];dl=[];reel=[];plug=[];ori=tail(old['props']['desk_reel'],'transform')[5]
 for t in times:
  # Servo hand passes from the outside handle to the belt edge while it moves.
  k=param([(0,0),(5.75,0),(6.65,1),(12,1)],t);near=[-.046,.650,.153];upper=[-.012,.797,.252]
  if r:
   slide=param([(0,0),(6.37,0),(7.35,1),(10.9,1),(11.96,0),(12,0)],t)
   upper=[upper[0]-.047*slide,upper[1]+.010*slide,upper[2]+.057*slide]
  vv=[x+(y-x)*k for x,y in zip(near,upper)];vgrip=param([(0,0),(4.7,0),(5.38,.995),(12,.995)],t);vh.append((t,*edge(t,vv),vgrip))
  ax,ay,az=vector(actors['vera']['root'],t);dx,dy=turn(-.138,-.239,az);pose=[ax+dx,ay+dy,1.29+floor(ax,ay),52,0,interpolate_angle(lastpaper,az-17)];lastpaper=pose[5]
  f=param([(0,0),(.55,1),(12,1)],t);pose=[v+(w-v)*f for v,w in zip(srcnote,pose)]
  e=param([(0,0),(5.9,0),(7.5,1),(12,1)],t);end=[.35,-.30,1.273,58,0,-33]
  pose=[v+(w-v)*e for v,w in zip(pose,end)]
  if r:
   re=param([(0,0),(6.9,0),(7.7,.67),(8.6,1),(9.5,.67),(11.3,0),(12,0)],t);pose[0]-=.032*re;pose[2]+=.045*re;pose[3]+=7*re
  paper.append((t,*pose));vr.append((t,*aim(pose,(-.081,-.041,0)),1))
  ax,ay,az=vector(actors['denis']['root'],t);dx,dy=turn(.135,-.19,az);ori=interpolate_angle(ori,az);rp=[ax+dx,ay+dy,1.06+floor(ax,ay),0,0,ori];reel.append((t,*rp));px,py=turn(-.042,-.030,ori);plug.append((t,rp[0]+px,rp[1]+py,rp[2]-.414,0,0,ori));dl.append((t,*aim(rp,(.025,-.018,-.015)),1))
  dx,dy=turn(-.132,-.229,az);d=[ax+dx,ay+dy,floor(ax,ay)+param([(0,.864),(3,.942),(5.2,1.09),(7.6,1.238),(12,1.238)],t),52,0,-34]
  f=param([(0,0),(5.6,0),(7.8,1),(12,1)],t);end=[-.015,-.56,1.287,65,0,-48]
  d=[v+(w-v)*f for v,w in zip(d,end)]
  if r:
   re=param([(0,0),(7.15,0),(8.14,1),(9.0,1),(10.1,.3),(11.4,0),(12,0)],t);d[0]+=.032*re;d[2]+=.035*re;d[3]-=8*re
  note.append((t,*d));dh.append((t,*aim(d,(-.076,-.023,-.003)),param([(0,0),(.65,0),(1.5,.995),(12,.995)],t)))
 common['room_docket']=tr(*paper);common['decision_note']=tr(*note);common['decision_note']['visible']=[[0,0],[1.32,0],[1.48,1],[12,1]]
 common['decision_watch']={'worn':{'actor':'denis','bone':'lowerarm_r','offset':[0,.222,0],'rotation':[0,105,0]}}
 common['desk_reel']=tr(*reel);common['desk_cable']=tr(*reel);common['desk_cable']['morph']={'part':[[0,0],[12,0]],'open':[[0,0],[12,0]],'hang':[[0,1],[12,1]]};common['desk_plug']=tr(*plug)
 contact(actors['vera'],'r',vr,[(0,.42),(5.5,.34),(7.8,.40),(12,.41)]);contact(actors['denis'],'r',dh,[(0,0),(1.5,.40),(7.5,.45),(12,.45)]);contact(actors['denis'],'l',dl,[(0,.35),(12,.37)])
 for i,seat in enumerate(SEATS,1):
  aa=deepcopy(actors);pp=deepcopy(common);source=load(root/(V+'clips/ce02s04p0'+str(i+4)+'.json'))
  for k in ('sq_display','sq_pen','sq_wipe','sq_arrow'):
   if k in source['props']:pp[k]=hold(source['props'][k],18,dur)
  if seat=='denis':
   pp['decision_tick']={**deepcopy(pp['decision_watch']),'morph':{'tick':[[0,0],[8.95,0],[9.0,1],[12,1]]}}
   pp['decision_drops']=tr(*paper)
  # Vera pockets her mobile before holding a door; the other seat's plain jacket phone also disappears.
  vphone='sq_phone_v' if seat=='vera' else 'phone';dphone='sq_phone_d' if seat=='denis' else 'phone';pivot=(2.36,1.70,1.15) if seat=='vera' else (-2.87,2.83,1.11)
  prev=tail(source['props'][vphone],'transform');ori=prev[5];v=[];hand=[]
  for t in times:
   x,y,a=vector(aa['vera']['root'],t);ox,oy=turn(.12,-.22,a);ori=interpolate_angle(ori,a+180);z=1.13+floor(x,y)-param([(0,0),(.9,.15),(12,.15)],t)
   pos=(x+ox,y+oy,z) if t else tuple(pivot[j]+prev[j] for j in range(3));v.append((t,*pos,0,0,ori))
   val=next(q[1:] for q in vh if q[0]==t) if t>1.3 else [pos[0],pos[1],pos[2]-.022,param([(0,1),(.89,1),(1.30,0)],t)]
   hand.append((t,*val))
  pp[vphone]=transform_at(vphone,v,pivot);pp[vphone]['visible']=[[0,1],[.85,1],[1.05,0],[12,0]];pp[dphone]=hold(source['props'][dphone],18,dur)
  contact(aa['vera'],'l',hand,[(0,.32),(.89,.30),(1.3,0),(4.75,.01),(5.4,.64),(7.7,.67),(12,.58)])
  if r:door_support(aa['vera'],True)
  yield i,seat,aa,pp
def make(root=ROOT,kind='K'):
 root=Path(root);cams=load(root/'tests/client/authoring/e02_s04_variants_cameras.json')['tracks'];patch={'schema':1,'shots':{}};reels={}
 for i,seat,aa,pp in stage_variant(root,kind):
  sid='E02.S04'+kind+'.P0'+str(i);clip=V+'clips/ce02s04'+kind.lower()+'p0'+str(i)+'.json'
  patch['shots'][sid]={'set':'courtyard','setup':'measured','model':V+'set06.glb','dressing':{'model':V+'e02_s04_decision_'+seat[0]+'.glb'},'cast':[{'role':k,'model':V+MODELS[k]+'.glb'} for k in aa],'clip':clip}
  reels[clip]={'version':1,'baked':True,'clock':'shot','duration':12,'camera':cams[sid]['camera'],'actors':aa,'props':pp}
 return patch,reels
if __name__=='__main__':
 kind=sys.argv[1] if len(sys.argv)>1 else 'K';p,r=make(kind=kind)
 for name,c in r.items():write(ROOT/name,c)
 merge_unit(ROOT,'E02',p,p['shots']);print(f'{kind}: two 12s views, counted once on its route; no A/V approval')
