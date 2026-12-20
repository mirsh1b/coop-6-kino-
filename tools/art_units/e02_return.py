"""E02.S05: original story-gated R1/R2 outcomes and a shared final insert.
Only publish the branch requested by the caller. Disjoint route alternatives are never added to shared runtime.
"""
import sys
from e02_hall_arrival import *
def blend(keys,t):return at(keys,t)[0]
def mounted(q,off):
 x,y,z,rx,ry,rz=q[:6];a=math.radians(rx);dx,dy=turn(off[0],off[1]*math.cos(a)-off[2]*math.sin(a),rz);return [x+dx,y+dy,z+off[1]*math.sin(a)+off[2]*math.cos(a)]
def pose(old,n,p,ne,sp,dp,dur):
 src=old['actors'][n];a=rig([(0,*position(old,n)),*p],[(0,*tail(src,'neck')),*ne],[(0,*(tail(src,'spine') if 'spine'in src else [0,0,0])),*sp],dp)
 prev={k:tail(src['feet'],k) for k in ('r','l')}
 for q in prev.values():q[2]-=floor(q[0],q[1])
 bake(a,dur,prev)
 for marks in a['feet'].values():
  for q in marks:q[3]+=floor(q[1],q[2])
 a['elevation']=[[t,floor(*vector(a['root'],t)[:2])] for t in (i/8 for i in range(8*dur+1))]
 return a
def r1(root):
 old=load(root/(V+'clips/ce02s04kp02.json'));dur=19
 routes={
 'denis':[(1.4,-.17,-.23,31),(3.25,.04,-.20,51),(4.5,.51,-.21,71),(5.9,.85,-.29,98),(7.7,.90,-.30,102),(9.7,.92,-.27,96),(11.2,.82,-.19,60),(12.8,.47,-.02,-63),(14.6,-.18,.56,-60),(16.4,-.86,.99,-85),(18.0,-1.55,1.055,-64),(19,-1.80,1.045,24)],
 'vera':[(.65,.71,-.25,-44),(1.6,.65,-.57,-38),(2.33,.68,-.65,-34),(3.1,1.02,-.64,72),(3.72,1.35,-.65,18),(4.4,1.39,-.56,3),(5.42,1.42,-.22,-37),(6.75,1.44,-.15,-45),(7.65,1.43,-.23,-48),(8.64,1.43,-.54,-35),(9.24,1.45,-.66,-28),(10.1,1.40,-.40,-67),(11.47,1.22,-.16,-91),(12.9,.92,.035,-75),(14.5,.38,.30,-74),(16.3,-.25,.55,-74),(18,-.71,.78,-103),(19,-.98,.85,-113)],
 'lida':[(1.3,-1.48,-.35,66),(3.7,-1.54,-.22,54),(6.2,-1.56,-.02,83),(8.5,-1.56,.00,86),(11.7,-1.51,.03,104),(14.1,-1.42,.09,151),(16,-1.43,.17,161),(19,-1.45,.20,163)],
 'asya':[(2.8,.40,2.54,-128),(6.1,.42,2.60,-158),(9.4,.42,2.69,-160),(12.8,.39,2.68,-145),(16,.36,2.66,-133),(19,.36,2.67,-130)],
 'gleb':[(3.2,.48,.96,147),(6.2,.54,1.05,138),(9.2,.58,1.12,124),(13.5,.64,1.16,128),(19,.70,1.19,126)]}
 acts={}
 for j,(n,p) in enumerate(routes.items()):
  head=[(1.2+j*.1,6,-6+j,0),(3.7,12,5-j,1),(6.2,17,-4,1),(8.4,10,8,2),(11.2,14,-10,0),(14.3,4,8,-2),(17.3,12,-7,0),(19,10,5,0)]
  sp=[(2.5,5,2,1),(5.8,11,-2,1),(8.4,5,3,-1),(10.6,9,0,0),(15,2,-1,0),(19,5,1,1)]
  dp=None
  if n=='vera':dp=[(0,-.07),(.9,-.15),(2.15,-.21),(3,-.12),(3.84,-.23),(5.7,-.19),(7.3,-.16),(9.1,-.23),(10.1,-.12),(13,0),(19,0)]
  if n=='denis':dp=[(0,-.07),(2,-.08),(4.4,-.06),(5.85,-.18),(7,-.15),(9.8,-.095),(12,-.07),(14,0),(19,0)]
  acts[n]=pose(old,n,p,head,sp,dp,dur)
 for j,(n,a) in enumerate(old['actors'].items()):
  if n in acts:continue
  p=hold(a,12,dur);p['neck']=[[0,*tail(a,'neck')],[5.3,3,7-j,0],[9.1,6,-5+j,1],[14.5,3,8-j,0],[19,3,5,0]];acts[n]=p
 front=[(0,55),(.38,55),(1.2,35),(2.0,12),(2.33,1.4),(2.52,0),(19,0)]
 rear=[(0,0),(3.37,0),(3.90,9),(4.79,38),(5.55,58),(6.14,56),(7.40,56),(7.96,39),(8.55,15),(9.04,.8),(9.19,0),(19,0)]
 def handle(t,part,px,py,pz):
  angle=blend(front if part=='front' else rear,t);dx,dy=turn(px,py,angle);return [(-.075 if part=='front' else .762)+dy,-1.045-dx,.65+pz]
 # Raised/free fold and crease-down are different shapes on the same printed piece.
 morph=[(0,0,0),(.72,0,0),(1.23,.32,0),(1.85,1,0),(2.08,.94,.06),(2.65,.25,.75),(3.01,0,1),(19,0,1)]
 ts=alltimes(dur,front,rear,morph)
 base={n:hold(v,12,dur) for n,v in old['props'].items() if n not in ['sq_phone_v','sq_wipe','sq_pen','sq_display','phone','decision_watch','decision_drops','decision_tick']}
 base['decision_leftdoor']=tr(*[(t,0,0,0,0,0,z) for t,z in front]);base['s05_rear_left']=tr(*[(t,0,0,0,0,0,z) for t,z in rear]);base['s05_rear_right']=tr((0,0,0,0),(19,0,0,0))
 st0=tail(old['props']['decision_note'],'transform')[:6];dck=tail(old['props']['room_docket'],'transform')[:6]
 note_q=[(0,*st0),(.65,-.012,-.536,1.268,51,0,-51),(1.52,.012,-.476,1.243,36,0,-44),(2.75,.110,-.429,1.205,49,0,-33),(3.27,.172,-.409,1.156,61,0,-16),(3.73,.218,-.381,.961,73,0,-5),(4.00,.227,-.354,.931,78,0,0),(19,.227,-.354,.931,78,0,0)]
 base['decision_note']=tr(*note_q);base['decision_note']['morph']={'raise':[[t,a] for t,a,b in morph],'fold':[[t,b] for t,a,b in morph]};base['decision_note']['visible']=[[0,1],[3.77,1],[3.95,0],[19,0]]
 # Door-held board leaves its pocket and remains under Denis' left palm. The
 # original paper actually touches this portable clip, not a second duplicate sheet.
 def board_pose(t):
  h=handle(t,'rear',.075,.45,.095);a=blend(rear,t)
  source=[*h,-78,0,a];e=blend([(0,0),(5.49,0),(6.28,1),(19,1)],t)
  goal=at([(0,1.03,-.43,.934,12,0,-17),(6.28,1.03,-.43,.934,12,0,-17),(7.35,1.12,-.39,1.016,28,0,-19),(8.7,1.11,-.39,1.045,42,0,-13),(10.3,1.13,-.39,1.068,40,0,-19),(11.5,1.02,-.33,1.052,25,0,-25),(13.3,.46,.03,1.082,27,0,-52),(16.4,-.78,.73,1.087,31,0,-66),(18.5,-1.43,.659,1.030,16,0,-66),(19,-1.395,.425,.976,0,0,-89)],t)
  return [x+(y-x)*e for x,y in zip(source,goal)]
 paper=[];board=[];marker=[];vh=[];vr=[];dh=[];dl=[];reel=[];plug=[];ori=tail(old['props']['desk_reel'],'transform')[5]
 for t in ts:
  b=board_pose(t);board.append((t,*b));ax,ay,az=vector(acts['denis']['root'],t);dx,dy=turn(.135,-.19,az);ori=interpolate_angle(ori,az);rp=[ax+dx,ay+dy,1.06-blend([(0,0),(.84,.21),(19,.21)],t),0,0,ori];reel.append((t,*rp));px,py=turn(-.042,-.030,ori);plug.append((t,rp[0]+px,rp[1]+py,rp[2]-.414,0,0,ori))
  # Both hands touch measured edges while folding; then one hand supports the field board.
  n=at(note_q,t);fold=at(morph,t);lpos=mounted(n,(-.076,-.023,-.003)) if t>=.57 else mounted(rp,(.025,-.018,-.015))
  if t<.57:lw=blend([(0,1),(.26,.9),(.56,0)],t)
  elif t<4.2:lw=blend([(.57,0),(.93,1),(3.05,1),(3.68,0),(4.2,0)],t)
  else:lpos=mounted(b,(-.083,-.085,-.009));lw=blend([(4.2,0),(5.15,.42),(5.58,1),(18.5,1),(19,0)],t)
  dl.append((t,*lpos,lw))
  v=fold[0];w=fold[1];rpos=mounted(n,(.061*(1-v-2*w),.020,.061*v+.003*w))
  if t<1.01:
   oldhand=old['actors']['denis']['hands']['r']['keys'][-1][1:4];transfer=blend([(0,0),(.32,0),(1.01,1)],t);rpos=[x+(y-x)*transfer for x,y in zip(oldhand,rpos)]
  if t<3.96:rw=blend([(0,.995),(.70,.995),(1.0,1),(3.67,1),(3.95,0)],t)
  else:rw=0
  pp=blend([(0,0),(5.98,0),(7.0,1),(9.77,1),(10.8,0),(19,0)],t)
  x,y,yaw=vector(acts['vera']['root'],t);dx,dy=turn(-.17,-.243,yaw);orig=[x+dx,y+dy,1.22,51,0,-34]
  f=blend([(0,0),(1.3,1),(19,1)],t);orig=[x+(y-x)*f for x,y in zip(dck,orig)]
  if t>9.77:
   orig=at([(9.77,1.15,-.42,1.10,44,0,-19),(10.8,.849,-.334,1.24,49,0,-25),(11.64,.814,-.347,1.22,49,0,-32),(13.3,.46,.042,1.12,43,0,-53),(14.6,-.18,.353,1.13,35,0,-52),(16.4,-.94,.72,1.13,29,0,-52),(18.55,-1.46,.776,1.05,15,0,-69),(19,-1.37,.685,.967,0,0,-95)],t)
  bp=[*mounted(b,(0,0,.011)),*b[3:]];sheet=[x+(y-x)*pp for x,y in zip(orig,bp)];paper.append((t,*sheet))
  if t>=8.55:
   rpos=mounted(sheet,(-.078,-.027,0));rw=blend([(8.55,0),(9.65,1),(18.65,1),(19,.12)],t)
  dh.append((t,*rpos,rw))
  # The marker is a separate cylinder. Vera returns it into two metal loops.
  move=blend([(0,0),(7.32,0),(8.13,1),(10.1,1),(10.91,0),(19,0)],t);default=mounted(b,(.109,.002,.020));vx,vy,va=vector(acts['vera']['root'],t);qx,qy=turn(-.14,-.230,va);vpos=[vx+qx,vy+qy,1.095];mp=[x+(y-x)*move for x,y in zip(default,vpos)]
  marker.append((t,*mp,b[3]*(1-move)+37*move,0,b[5]));pr=mounted(sheet,(-.081,-.041,-.002));wg=blend([(0,1),(6.85,1),(7.24,0),(19,0)],t)
  if t>7.23:pr=mp;wg=blend([(7.23,0),(7.62,1),(10.66,1),(11.13,0),(19,0)],t)
  vr.append((t,*pr,wg))
  if t<=2.60:
   hh=handle(t,'front',-.012,.797,.252);wt=blend([(0,.995),(2.33,.995),(2.6,0)],t)
  else:
   hh=handle(t,'rear',-.043,.709,.173);wt=blend([(2.61,0),(3.47,.998),(9.15,.998),(9.5,0),(19,0)],t)
  vh.append((t,*hh,wt))
 base['room_docket']=tr(*paper);base['s05_fieldboard']=tr(*board);base['s05_marker']=tr(*marker)
 base['desk_reel']=tr(*reel);base['desk_cable']=tr(*reel);base['desk_cable']['morph']={'part':[[0,0],[19,0]],'open':[[0,0],[19,0]],'hang':[[0,1],[19,1]]};base['desk_plug']=tr(*plug)
 for n in ('desk_reel','desk_cable','desk_plug'):base[n]['visible']=[[0,1],[.55,1],[.82,0],[19,0]]
 # The envelope and pencil folder are real unmarked stock on the field table.
 base['s05_sleeve']=tr((0,-1.77,.675,.967,0,0,-176),(19,-1.77,.675,.967,0,0,-176));base['s05_folder']=tr((0,-1.73,.435,.979,0,0,-4),(19,-1.73,.435,.979,0,0,-4))
 # The empty rear bench remains visible before the actual civic vehicle leaves.
 # Nose points west. Inherit wheel roll, resident driver and every moving mount.
 motion=[(0,0),(9.90,0),(10.55,-.09),(11.3,-.48),(12.4,-1.47),(14.6,-4.36),(16.65,-7.95),(19,-12.1)]
 motion=[(t,blend(motion,t)) for t in alltimes(dur,motion)]
 def depart(target,motion):
  initial=target[:]
  return [[t,initial[0]+delta,*initial[1:]] for t,delta in motion]
 base['arrival_car']['transform']=depart(base['arrival_car']['transform'][0][1:],motion)
 for hub in ('lf','lr','rf','rr'):
  prop=base['arrival_hub_'+hub];roll=prop['transform'][0][4];prop['transform']=[[t,0,0,0,roll-math.degrees(dx/.33),0,0,1] for t,dx in motion]
 driver=acts['worker'];driver['root']=depart(driver['root'][0][1:],motion)
 for side in ('r','l'):
  driver['feet'][side]=depart(driver['feet'][side][0][1:],motion)
  driver['hands'][side]['keys']=depart(driver['hands'][side]['keys'][0][1:],motion)
 for n,side,table in [('denis','l',dl),('denis','r',dh),('vera','r',vr),('vera','l',vh)]:contact(acts[n],side,table,[(q[0],q[-1]*.45) for q in table])
 for i,seat in enumerate(SEATS,1):
  source=load(root/(V+'clips/ce02s04kp0'+str(i)+'.json'));pp=deepcopy(base)
  for n in ('sq_display','sq_pen','sq_wipe','sq_arrow','phone','sq_phone_d','sq_phone_v','decision_watch','decision_tick'):
   if n in source['props']:pp[n]=hold(source['props'][n],12,dur)
  if seat=='denis':pp['decision_drops']=tr(*paper)
  yield i,seat,acts,pp
def make(root=ROOT,version='R1'):
 root=Path(root);cams=load(root/'tests/client/authoring/e02_s05_cameras.json')['tracks'];patch={'schema':1,'shots':{}};reels={}
 if version!='R1':raise ValueError('only the authorized first staged variant is ready')
 for i,seat,aa,pp in r1(root):
  sid='E02.S05.P0'+str(i);clip=V+'clips/ce02s05p0'+str(i)+'.json'
  patch['shots'][sid]={'set':'courtyard','setup':'measured','model':V+'set06.glb','dressing':{'model':V+'e02_s05_yard_'+seat[0]+'.glb'},'cast':[{'role':k,'model':V+MODELS[k]+'.glb'} for k in aa],'variantOnly':True,'performances':{version:{'clip':clip}}}
  reels[clip]={'version':1,'baked':True,'clock':'shot','duration':19,'camera':cams[sid]['camera'],'actors':aa,'props':pp}
 return patch,reels
if __name__=='__main__':
 v=sys.argv[1] if len(sys.argv)>1 else 'R1';p,r=make(version=v)
 for name,c in r.items():write(ROOT/name,c)
 merge_unit(ROOT,'E02',p,p['shots']);print(v,len(r),'views on its actual route only')
