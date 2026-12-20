"""E06.S01 13–42 seconds. Four distinct body cameras observe the same civilian shelter, actual carriers and moving equipment. No shared private cards."""
from pathlib import Path
from math import sin,cos,pi,radians,degrees,hypot
from io import BytesIO
from PIL import Image,ImageDraw,ImageFont
from e06_relief_square import ROOT,V,printed,palettes,drizzle
from e06_relief_arrival import kit,take as before
from e02_street_reels import MODELS,tr,rig,rows,hand,write
from e04_balance import bake
from e04_reels import at,window
from merge_unit import write as merge

def dressing(s):
 m=kit('v');m.mat('wool','a19d87',.98,0);m.mat('blanketblue','788d94',.98,0);m.mat('hem','63766d',.94,0);m.mat('pencil','d5bc8d',.84,0);m.mat('chalk','d4d0b6',.88,0)
 if s=='d':
  # The illustrated destinations agree with the physical positions of the two portals and parked vehicles.
  im=Image.new('RGB',(800,530),(217,212,187));d=ImageDraw.Draw(im);f=lambda n:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf',n);d.text((400,39),'ДВОР ЦЕНТРА',font=f(43),fill=(59,74,68),anchor='mm');d.rectangle((24,87,774,491),outline=(120,132,110),width=4);d.line((50,155,230,155),fill=(69,86,75),width=14);d.line((278,155,535,155),fill=(69,86,75),width=14);d.line((583,155,750,155),fill=(69,86,75),width=14);d.rectangle((89,227,243,282),fill=(75,115,130));d.rectangle((607,182,739,214),fill=(160,145,116));d.text((245,107),'ВХОД',font=f(26),fill=(71,90,81),anchor='mm');d.text((563,107),'ВХОД',font=f(26),fill=(71,90,81),anchor='mm');d.line([(407,451),(350,379),(279,337),(263,266),(254,163)],fill=(62,110,124),width=10,joint='curve');d.line([(410,451),(491,368),(550,316),(558,164)],fill=(154,110,85),width=9,joint='curve');buff=BytesIO();im.save(buff,'JPEG',quality=84);m.maps['d_yard_plan']=('image/jpeg',buff.getvalue());m.mat('yardprint','ffffff',.72,0,'d_yard_plan');m.quad('d_yard_plan','yardprint',(-.100,-.064,0),(.100,-.064,0),(.100,.064,0),(-.100,.064,0),[(0,1),(1,1),(1,0),(0,0)])
 elif s=='v':
  # A discreet lit earpiece physically indicates the private return; it carries no name or written statement.
  m.box('v_private_return','black',(0,0,0),(.053,.030,.081));m.box('v_private_return','amber',(.009,-.016,.016),(.008,.002,.003));
 for n,mat in [('wool_bundle_a','wool'),('wool_bundle_b','blanketblue'),('wool_bundle_c','wool')]:
  # Four cloth layers with different offsets/turns rather than a single rigid cube.
  for k in range(4):
   z=k*.027;dx=(k%2-.5)*.021;lo=-.228+dx;hi=.228+dx
   for j in range(18):
    xx=lo+(hi-lo)*j/18;nx=lo+(hi-lo)*(j+1)/18
    for h in range(7):
     yy=-.122+h*.035;ny=yy+.035
     def point(u,v):return (u,v,z+.01*sin(14*u+.7*k)+.006*cos(29*v+u*5)+.003*cos(56*u-9*v))
     m.quad(n,'hem' if j in (1,16) else mat,point(xx,yy),point(nx,yy),point(nx,ny),point(xx,ny));
     if h==0:m.quad(n,mat,point(nx,yy),point(xx,yy),(xx,yy,point(xx,yy)[2]-.017),(nx,yy,point(nx,yy)[2]-.017))
  for j in range(12):
   y=-.119+j*.021;m.tube(n,'hem',(-.235,y,.082),(-.247,y+.002*sin(j),.070+.003*cos(j)),.0016,7)
 # Folded portable platform on a moving four-wheel dolly, with two sets of hand grips. Both halves remain together.
 n='shelter_folded_platform';m.box(n,'steel',(0,0,.202),(1.15,.59,.056));
 for k in range(7):m.box(n,'oak',((k-3)*.153,0,.263),(.148,.568,.064));
 for x in (-.545,.545):m.box(n,'rail',(x,0,.282),(.045,.59,.084));
 for y in (-.27,.27):m.box(n,'black',(0,y,.307),(1.12,.025,.023))
 for x in (-.43,.43):
  m.tube(n,'steel',(x,-.24,.222),(x,-.37,.841),.016,10);m.box(n,'rubber',(x,-.37,.839),(.116,.032,.031));
 for n in ('board_axle_f','board_axle_r'):
  m.tube(n,'steel',(-.48,0,0),(.48,0,0),.010,10)
  for x in (-.47,.47):
   m.tube(n,'rubber',(x-.021,0,0),(x+.021,0,0),.092,20);m.tube(n,'rail',(x-.025,0,0),(x+.025,0,0),.057,16);m.box(n,'paper',(x+.026,.015,.021),(.002,.012,.014))
 m.box('wash_mark','chalk',(0,0,0),(.086,.006,.003));m.tube('holder_pencil','pencil',(0,0,0),(.008,.026,.097),.004,8);m.tube('holder_pencil','black',(0,0,0),(.001,.003,.013),.0025,8)
 if s=='d':
  printed(m,'d_call_card',[('ПОЗЫВНОЙ',48,74),('89',117,211)],(64,83,74),(199,207,181));m.quad('d_call_card','d_call_card',(-.100,-.064,0),(.100,-.064,0),(.100,.064,0),(-.100,.064,0),[(0,1),(1,1),(1,0),(0,0)])
 return m

def master(s):
 A,P=before('v');start={r:tuple(v['root'][-1][1:]) for r,v in A.items()}
 path={'denis':[(0,*start['denis']),(3.1,-.60,-.04,169),(7.5,-.51,.64,158),(11.5,-.36,1.14,155),(15,-.13,1.52,159),(18.3,-.03,1.68,151),(21.6,.02,1.85,153),(25.2,-.01,2.02,153),(29,-.07,2.20,157)],'vera':[(0,*start['vera']),(3,.78,.08,168),(7.5,.85,.58,176),(10.5,1.00,.86,153),(15,1.27,1.04,153),(18.3,1.54,1.23,148),(21.6,1.78,1.46,157),(25,1.85,1.62,175),(29,1.87,1.75,-174)],'major':[(0,*start['major']),(5,.12,.58,-15),(10,-.04,.58,18),(15,-.42,.51,53),(22,-.68,.37,70),(29,-.81,.32,64)],'timur':[(0,*start['timur']),(2.3,-3.22,2.22,66),(5,-2.76,2.16,77),(9,-2.04,2.05,81),(13,-1.47,1.96,86),(15,-1.26,1.94,75),(19,-1.04,2.14,65),(23,-.76,2.38,70),(26,-.59,2.52,75),(29,-.55,2.57,70)],'asya':[(0,*start['asya']),(3.4,2.45,2.68,160),(6.1,2.58,3.04,166),(9.5,2.54,3.36,-166),(13,2.28,3.59,-140),(15,2.04,3.63,-110),(19,1.68,3.61,-89),(23,1.38,3.55,-76),(26,1.22,3.60,-97),(29,1.15,3.62,-96)],'older':[(0,-4.28,2.13,83),(2.3,-3.63,2.12,86),(5.5,-2.81,2.22,68),(8,-2.54,2.83,39),(10.8,-2.01,3.54,56),(14.6,-1.12,4.07,70),(19,.00,4.28,75),(23,1.13,4.40,76),(26,1.98,4.64,68),(29,2.62,4.99,51)],'archivist':[(0,-4.89,1.66,84),(2.3,-4.15,1.65,85),(5.5,-3.27,1.83,72),(8,-2.79,2.13,62),(10.8,-2.50,2.78,41),(14.6,-1.72,3.55,60),(19,-.75,3.91,75),(23,.32,4.05,78),(26,1.22,4.24,75),(29,1.97,4.52,65)],'porterc':[(0,-3.89,6.69,5),(12,-3.89,6.69,7),(21,-3.89,6.69,-6),(29,-3.89,6.69,-4)],'porterd':[(0,-3.14,6.83,-5),(15,-3.14,6.83,-3),(25,-3.14,6.83,-7),(29,-3.14,6.83,-4)]}
 cart=[(0,.34,1.82),(13.7,.34,1.82),(15,.34,1.84),(16.4,.34,1.98),(19,.37,2.36),(21.60,.40,2.768),(22.50,.41,2.91),(25,.44,3.26),(27.3,.44,3.39),(29,.44,3.39)];times=sorted({i/4 for i in range(117)}|{15,15.7,16.4,19,21.6,22.50,23.2,24.3,25.25,28.2});cartRoot={r:[] for r in ('worker','adulta')};handles={r:[] for r in cartRoot};props={n:[] for n in ['shelter_folded_platform','board_axle_f','board_axle_r','wash_mark','holder_pencil','wool_bundle_a','wool_bundle_b','wool_bundle_c','shelter_tablet_d','shelter_tablet_v','d_yard_plan','d_call_card','v_private_return','shelter_tab_d','shelter_tab_v']};hs={};roll=0.;last=None;sgns={'worker':-1,'adulta':1};
 def hh(r,k,t,xyz,w=1):hs.setdefault((r,k),[]).append([t,*xyz,w]);
 for t in times:
  cx,cy=at(cart,t);roll+=hypot(cx-last[0],cy-last[1]) if last else 0;last=(cx,cy);props['shelter_folded_platform'].append([t,cx,cy,0]);
  for n,o in [('board_axle_f',.232),('board_axle_r',-.232)]:props[n].append([t,cx,cy+o,.092,-degrees(roll/.092),0,0]);
  for r,d in sgns.items():
   dest=[cx+d*.43,cy-.65,178 if d<0 else -177];x,y,yaw=at([(0,*start[r]),(3.2,start[r][0]+.22,start[r][1]-.30,9),(6.3,start[r][0]+.18,1.05,4),(10.6,cx+d*.49,1.00,112*d),(13.7,cx+d*.43,cy-.65,dest[2]),(29,*dest)],t) if t<13.7 else dest;cartRoot[r].append([t,x,y,yaw]);hh(r,'l' if d<0 else 'r',t,[cx+d*.43,cy-.37,.841],at([(0,0),(10.6,0),(13.7,1),(29,1)],t)[0]);
  for r,n,sg in [('older','wool_bundle_a',1),('archivist','wool_bundle_b',-1)]:
   x,y,yaw=at(path[r],t);aa=radians(yaw);forward=(sin(aa),-cos(aa));right=(cos(aa),sin(aa));px=x+.255*forward[0];py=y+.255*forward[1];z=1.037+.019*sin(t*2.7+sg);props[n].append([t,px,py,z,0,0,yaw]);
   for h,d in [('l',1),('r',-1)]:hh(r,h,t,[px+d*.198*right[0],py+d*.198*right[1],z+.029],1)
  # Asya carries the third blanket; Timur indicates the dry paving without obstructing the people passing.
  x,y,yaw=at(path['asya'],t);aa=radians(yaw);ax=x+.19*sin(aa);ay=y-.19*cos(aa);az=.987+.015*sin(t*2.1);props['wool_bundle_c'].append([t,ax,ay,az,0,0,yaw]);hh('asya','l',t,[ax+.17*cos(aa),ay+.17*sin(aa),az+.018],1);hh('asya','r',t,[ax-.15*cos(aa),ay-.15*sin(aa),az+.036],1)
  x,y,_=at(path['timur'],t);reach=at([(0,0),(14,0),(19,.31),(23,.52),(27,.29),(29,.12)],t)[0];hh('timur','r',t,[x+.22+reach*.60,y+.05+reach*.38,1.056-.42*reach],min(1,reach*2));
  # Diegetic chalk line on the upper folding board, revealed only as the pencil crosses.
  frac=at([(0,0),(23.2,0),(24.3,1),(29,1)],t)[0];tx=cx+.23;ty=cy-.191;pz=.298;props['wash_mark'].append([t,tx+frac*.043,ty,pz,0,0,0,max(.005,frac)]);props['holder_pencil'].append([t,tx+.086*frac,ty,pz+at([(0,.139),(22.5,.14),(23.2,0),(24.3,0),(25.25,.126),(29,.15)],t)[0]]);
  for l,r in [('d','denis'),('v','vera')]:
   r0=P['shelter_tablet_'+l]['transform'][-1];ps=P['shelter_tab_'+l]['transform'][-1];xx,yy,azm=at(path[r],t);ox,oy,_=start[r];dx=xx-ox;dy=yy-oy;z=r0[3]+at([(0,0),(4,.035),(8,.022),(15,.035),(20,0),(23,.035),(29,.01)],t)[0];px=r0[1]+dx;py=r0[2]+dy;props['shelter_tablet_'+l].append([t,px,py,z]);props['shelter_tab_'+l].append([t,ps[1]+dx,ps[2]+dy,ps[3],*ps[4:7]]);hh(r,'l' if l=='d' else 'r',t,[px+(.101 if l=='d' else -.101),py-.035,z+.005]);
   if l=='d':
    props['d_yard_plan'].append([t,px,py,z+.011]);props['d_call_card'].append([t,px,py,z+.011])
   else:props['v_private_return'].append([t,xx-.32,yy+.39,1.32]);hh('vera','l',t,[xx-.310,yy+.411,1.301],at([(0,0),(1.4,0),(3.3,1),(7.5,1),(12,0),(29,0)],t)[0]);
 for name,track in cartRoot.items():path[name]=track
 path['adultb']=[(0,*start['adultb']),(8,3.37,1.75,-15),(15,3.29,1.66,-48),(24,3.19,1.81,-77),(29,3.15,1.94,-93)];a={r:rig(track,[(0,3,i%9-5,0),(3.4,10,6-i%8,1),(6.3,16,-11+i%6,0),(9.4,5,9-i%10,0),(12.3,8,-10+i%6,0),(15,11,7-i%7,0),(18.4,7,-10+i%8,-1),(21.6,14,9-i%6,0),(24.3,17,-8+i%6,1),(27.2,6,9-i%5,0),(29,5,-4+i%6,0)]) for i,(r,track) in enumerate(path.items())}
 for (r,side),track in hs.items():hand(a[r],side,track,[[u[0],.55*u[4]] for u in track]);
 # A third carrier, not Asya or an officer with both hands otherwise occupied, bends to mark it from its right.
 r='porterb';handtrack=[];root=[]
 for t in times:
  cx,cy=at(cart,t);tx,ty,tz=at(props['holder_pencil'],t);root.append([t,cx+.49,cy-.32,-63]);handtrack.append([t,tx+.004,ty+.014,tz+.063,at([(0,0),(20.5,0),(22.5,1),(25.6,1),(28.2,0),(29,0)],t)[0]])
 a[r]=rig(root,[(0,6,-5,0),(20,8,7,0),(22.5,24,-3,0),(24.3,29,-5,0),(27,9,7,0),(29,8,4,0)],[(0,0,0,0),(20,0,0,0),(22.5,28,-5,1),(24.3,34,-8,2),(27,4,1,0),(29,0,0,0)],[(0,0),(20.6,0),(22.5,-.49),(24.3,-.49),(26.3,-.13),(27.5,0),(29,0)]);hand(a[r],'l',handtrack,[[q[0],.61*q[4]] for q in handtrack]);
 for item in a.values():bake(item,29)
 p={n:tr(*v) for n,v in props.items() if not n.startswith('d_') and not n.startswith('v_') or n.startswith(s+'_')};p['wash_mark']={'transform':props['wash_mark'],'visible':[[0,0],[23.199,0],[23.2,1],[29,1]]}
 p['holder_pencil']['visible']=[[0,0],[20.7,0],[20.85,1],[25.6,1],[26.30,0],[29,0]]
 if s=='d':p['d_call_card']['visible']=[[0,0],[14.999,0],[15,1],[29,1]];p['d_yard_plan']['visible']=[[0,1],[14.999,1],[15,0],[29,0]]
 if s=='v':p['v_private_return']['visible']=[[0,0],[1.999,0],[2,1],[9,1],[9.18,0],[29,0]]
 for i in range(3):p['shelter_canopy_'+str(i+1)]={'morph':{'spread':[[0,1],[29,1]]}};p['shelter_runner_'+str(i+1)]=tr((0,(1.24,2.14,3.04)[i],1.43+.20*i,1.65),(29,(1.24,2.14,3.04)[i],1.43+.20*i,1.65))
 return a,p

def lens(acts,props,role,section,begin,end):
 # Body position is read back from the same world-space actor tracks. Each lens has its own shoulders and path; auxiliary feeds are not reskinned primary views.
 lines={'denis':[(0,-2.83,2.50,1.10,23),(1.6,-3.65,2.42,1.07,24),(2.8,-1.69,1.76,1.14,24),(4,-.54,.48,1.125,26),(6,-.52,.62,1.16,28),(7.3,-1.95,2.13,1.09,24),(10,-2.01,3.54,1.09,24),(13.8,-.81,4.01,1.15,23),(15,-.11,2.02,1.15,24),(17.2,-.03,1.96,1.14,28),(19.6,.02,2.10,1.14,27),(21.6,.41,3.0,.38,23),(24.4,.61,3.03,.44,25),(27,-.28,3.57,1.06,22),(29,1.12,3.60,1.21,23)],'vera':[(0,-4.50,3.57,1.57,23),(1,.42,.39,1.41,23),(2.6,.548,.258,1.23,25),(4.5,.57,.45,1.23,25),(6.6,2.3,3.2,1.29,22),(8.2,3.48,6.45,1.37,23),(10.2,-1.38,3.67,1.06,23),(13,-3.5,6.70,1.39,23),(15,-2.97,6.30,1.33,24),(18,.19,4.28,1.07,24),(21,1.38,3.53,1.08,23),(24,-3.5,6.65,1.33,22),(26,1.72,4.64,1.11,23),(29,3.47,6.45,1.37,23)],'timur':[(0,-2.72,2.24,1.18,23),(4,-2.63,2.48,1.08,24),(7.6,-2.17,3.53,1.08,24),(12,-1.11,4.01,1.07,22),(15,.35,1.85,.56,22),(19,.37,2.36,.52,24),(21.6,.35,3.00,.31,23),(25,.56,3.22,.42,24),(29,1.17,3.57,1.03,22)],'asya':[(0,1.23,1.97,1.04,22),(3,.24,1.38,1.21,22),(7,-2.32,3.28,1.11,24),(11,-1.43,3.89,1.12,24),(15,3.45,6.4,1.42,23),(18,2.66,6.53,1.39,23),(22,.41,3.03,.71,22),(25,.45,3.30,.64,22),(29,.49,3.37,.68,22)]}
 arr=lines[role];tt=sorted({begin,end,*[t for t,*_ in arr if begin<t<end],*[i for i in range(int(begin)+1,int(end))]});out=[]
 for t in tt:
  x,y,yaw=at(acts[role]['root'],t);tx,ty,tz,f=at(arr,t);focus='d_yard_plan' if role=='denis' and 3.8<=t<=6.5 else 'd_call_card' if role=='denis' and 16.4<=t<=19.6 else 'v_private_return' if role=='vera' and 2.4<=t<=5 else 'wool_bundle_a' if role in ('timur','asya') and 8<=t<=12 else None
  if focus:
   point=at(props[focus]['transform'],t);tx,ty,tz=point[:3];tz+=.073 if focus=='wool_bundle_a' else .008
  dx=tx-x;dy=ty-y;dist=max(.00001,hypot(dx,dy));eye=.20 if role in ('vera','denis') else .207;xx=x+dx/dist*eye;yy=y+dy/dist*eye;z=(1.552 if role=='denis' else 1.515 if role=='vera' else 1.59 if role=='timur' else 1.50)+.013*sin(t*1.7);out.append([round(t-begin,5),xx,yy,z,tx,ty,tz,f]);
 return out

def bounded_linear(track,tol=.008):
 # Foot tracks are explicitly baked linear in the player. Preserve actual plant liftoff/touchdown endpoints while dropping redundant airborne samples within 8 mm.
 if len(track)<=192:return track
 keep={0,len(track)-1,*[i for i,q in enumerate(track) if abs(q[3]-.074)<.00001]};pins=sorted(keep);pending=list(zip(pins,pins[1:]))
 while pending:
  a,b=pending.pop();aa,bb=track[a],track[b];span=bb[0]-aa[0];err=0;worst=None
  for i in range(a+1,b):
   rr=track[i];u=(rr[0]-aa[0])/span if span else 0;e=sum((val-(l+(r-l)*u))**2 for val,l,r in zip(rr[1:],aa[1:],bb[1:]))**.5
   if e>err:err=e;worst=i
  if err>tol:keep.add(worst);pending.extend([(a,worst),(worst,b)])
 out=[track[i] for i in sorted(keep)];assert len(out)<=192;return out
def create(root=ROOT,section='both'):
 root=Path(root);gr={};defs={'mid':[(3,'d','denis',0,15),(4,'v','vera',0,15)],'end':[(5,'d','denis',15,29),(6,'v','vera',15,29),(90,'x','timur',0,29),(91,'x','asya',0,29)]};todo=sum([defs[x] for x in (('mid','end') if section=='both' else (section,))],[]);masters={}
 for n,s,r,begin,end in todo:
  if s not in masters:masters[s]=master(s);dressing(s).emit(root/(V+f'e06_walk_{s}.glb'))
  a,p=masters[s];clip=V+f'clips/ce06s01p{n:02}.json';ca=lens(a,p,r,n,begin,end);pa=window(p,begin,end);pa.update(drizzle(13+begin,end-begin));cast=window(a,begin,end)
  for actor in cast.values():
   for foot,track in actor.get('feet',{}).items():actor['feet'][foot]=bounded_linear(track)
  write(root/clip,dict(version=1,clock='shot',baked=True,duration=end-begin,camera=ca,actors=cast,props=pa));gr[f'E06.S01.P{n:02}']=dict(set='courtyard',setup='measured',model=V+'e06_shelter.glb',dressing={'model':V+f'e06_walk_{s}.glb'},cast=[dict(role=q,model=V+MODELS[q]+'.glb') for q in cast],clip=clip)
 merge(root,'E06',dict(schema=1,shots=gr),gr,replace=True)
if __name__=='__main__':
 import argparse
 q=argparse.ArgumentParser();q.add_argument('--section',choices=['mid','end','both'],default='both');create(section=q.parse_args().section)
