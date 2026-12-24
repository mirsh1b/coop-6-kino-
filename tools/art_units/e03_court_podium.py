"""Closing 12s of the shared opening. Physical lane separation and two private
printed honours; there is no announcement over the muted microphone. The waiting
children remain beyond the camera with their coaches, never moved onto the dais.
"""
from e03_court_entry import WORLD
from pathlib import Path
import math,io
from PIL import Image,ImageDraw,ImageFont
from e03_court_model import Model,ROOT
from e03_court_second import motion as before,second_set
from e02_street_reels import MODELS,rows,rig,tr,hand,write
from e04_balance import bake
from e04_reels import at
from merge_unit import write as merge_unit
V='assets/visual/'
def room(seat):
 w=Model()
 for n,col,r,m in [('finish','7d674c',.66,0),('edge','ada58c',.59,.18),('tread','414d4c',.90,0),('steel','626e70',.4,.57),('navy','4a676b',.86,0),('amber','b29962',.79,0),('page','e8e2ca',.88,0),('frame','364344',.51,.19),('cloth','b1aa8d',.87,0)]:
  w.mat(n,col,r,m)
 # Low wooden public award dais, sheltered waiting benches and a rope line
 # with a free aisle between them. The steps have visible anti-slip strips.
 n='court_riser';x,y=3.74,2.52
 w.box(n,'finish',(x,y,.11),(1.72,1.35,.22));w.box(n,'edge',(x,y,.224),(1.77,1.39,.026))
 for j in range(7):w.box(n,'tread',(x,y-.62+j*.20,.239),(1.72,.007,.003))
 w.box(n,'finish',(x,1.64,.055),(1.45,.36,.11));w.box(n,'tread',(x,1.50,.112),(1.41,.044,.005))
 for sx in (-1,1):
  for j in (0,1,2):
   xx=3.1+sx*(.90+j*.23);yy=.27+j*.46
   w.tube(n,'steel',(xx,yy,.028),(xx,yy,.68),.018,10);w.tube(n,'frame',(xx,yy,.003),(xx,yy,.031),.103,16)
   if j<2:
    ex=xx+sx*.23;ey=yy+.46
    w.tube(n,'navy',(xx,yy,.68),((xx+ex)/2,(yy+ey)/2,.59),.012,8);w.tube(n,'navy',((xx+ex)/2,(yy+ey)/2,.59),(ex,ey,.68),.012,8)
 # A distinct original paper stock for each hand. Other role's readable page is not exported.
 for code in ('d','v'):
  n='court_award_'+code;w.box(n,'page',(0,0,0),(.268,.005,.186))
  if code!=seat:continue
  img=Image.new('RGB',(760,520),(237,226,194));d=ImageDraw.Draw(img);folder=Path('/usr/share/fonts/truetype/dejavu')
  f=lambda n:ImageFont.truetype(str(folder/'DejaVuSansCondensed-Bold.ttf'),n)
  for b in (12,21):d.rectangle((b,b,759-b,519-b),outline=(67,100,81),width=2)
  for txt,size,yy in [('ГРАМОТА',71,112),('ЗА ТЕРПЕНИЕ' if code=='d' else 'ЗА ПОСТУПОК',68,259),('ПЕРВОЕ МЕСТО',40,396)]:d.text((380,yy),txt,font=f(size),anchor='mm',fill=(45,70,62))
  b=io.BytesIO();img.save(b,format='JPEG',quality=91,subsampling=0);w.maps['award_label']=('image/jpeg',b.getvalue());w.mat('award_label','ffffff',.87,0,'award_label')
  w.quad(n,'award_label',(-.131,-.0031,-.091),(.131,-.0031,-.091),(.131,-.0031,.091),(-.131,-.0031,.091),[(0,1),(1,1),(1,0),(0,0)])
 old=second_set(seat)
 for n in ('court_case','court_puck','court_pencil','court_monitor_frame'):
  w.mesh[n]=old.mesh[n]
  for mat in old.mesh[n]:w.mats[mat]=old.mats[mat]
 return w
def performance():
 prev,props=before()
 # Actor routes create two genuinely different queues. Adults do not walk
 # through the desk, the retired stack, each other or the child waiting area.
 arcs={
 'denis':[(.58,-1.68,1.29,-157),(1.25,-1.62,1.25,124),(3.1,-.83,1.10,86),(5.15,.06,.96,77),(7.22,.53,1.03,85),(9.3,.60,1.18,102),(12,.64,1.21,96)],
 'vera':[(.65,1.44,2.15,-61),(2.15,.45,1.13,-46),(3.40,-.66,1.13,-71),(4.08,-.94,1.37,-131),(4.91,-.97,1.38,-161),(5.77,-.65,1.20,52),(7.03,.30,1.02,82),(8.44,1.33,1.14,97),(9.43,1.81,1.27,-16),(12,1.81,1.27,-39)],
 'marina':[(0,.62,.18,111),(1.8,.99,.33,123),(3.5,1.42,.51,95),(5.7,2.18,.51,109),(8.3,2.85,.61,71),(12,2.89,.63,49)],
 'gleb':[(1.4,2.16,2.46,58),(3.2,2.38,1.77,24),(5.2,2.92,1.41,38),(7.5,3.55,1.33,80),(9.55,3.85,1.36,95),(12,3.85,1.36,107)],
 'timur':[(0,.42,-.49,111),(2.8,.86,-.25,93),(5.4,1.32,-.18,96),(8.3,1.67,-.13,112),(12,1.74,-.08,111)],
 'asya':[(0,4.14,.28,-99),(2.5,4.15,.32,-137),(4.5,4.23,.57,-132),(7,4.41,.74,169),(10.2,4.53,.81,161),(12,4.56,.86,153)],
 # Keep the crossing volunteer behind the moving lens, not inside it.
 'portera':[(0,-.39,-.66,110),(3,.19,-.98,105),(5.6,.59,-1.34,109),(9.4,.97,-1.31,90),(12,1.04,-1.27,84)],
 'porterb':[(0,4.80,-.50,-111),(3,4.76,-.28,-143),(6.3,4.89,-.06,161),(9.7,4.91,.12,158),(12,4.92,.17,154)]}
 a={}
 for idx,r in enumerate(dict.fromkeys([*prev,*arcs])):
  old=prev.get(r);start=old['root'][-1][1:] if old else None;route=arcs.get(r,[(2.4,*start),(5.6,start[0]+.024,start[1]-.015,start[2]+3),(8.7,start[0]+.04,start[1]+.015,start[2]-3),(12,start[0]+.04,start[1]+.015,start[2]-1)]) if old else arcs[r]
  body=rig(([(0,*start)] if old else [])+route,
   [(0,*(old.get('neck',[[0,0,0,0]])[-1][1:] if old else (2,-3,0))),(1.8,4,9-idx,0),(4.3,11,8-idx,1),(6.9,15 if r in ('denis','vera') else 4,-6+idx,0),(9.2,13,-10+idx,0),(12,1,5,-1)],
   [(0,*(old.get('spine',[[0,0,0,0]])[-1][1:] if old else (0,0,0))),(3,2,2,0),(7.7,3,-2,0),(12,1,0,0)])
  bake(body,12,{k:v[-1][1:] for k,v in old['feet'].items()} if old else None);a[r]=body
 # Both private paper contents travel at fixed measured offsets from their
 # holder; the strips never exchange owners at the final decision.
 p={}
 for r,code,side in [('denis','d','l'),('vera','v','r')]:
  roots=a[r]['root'];acquire=.76 if code=='d' else 4.52;lifted=acquire+.91
  base=((-1.61,1.711,.479) if code=='d' else (-1.04,1.723,.479));ts=sorted({q[0] for q in roots}|{i/8 for i in range(97)}|{acquire,lifted});pp=[];hh=[]
  for t in ts:
   x,y,yaw=at(roots,t);lift=at([[0,0],[3,.05],[5.3,1],[9.3,1],[11.3,.51],[12,.51]],t)[0]
   u=at([[0,0],[acquire,0],[lifted,1],[12,1]],t)[0]
   px0=x+(.24 if code=='d' else -.20);py0=y-.37;pz0=1.0+.235*lift
   px,py,pz=[v+(end-v)*u for v,end in zip(base,(px0,py0,pz0))];angle=-90+(78+10*lift)*u
   pp.append((t,px,py,pz,angle,0,0));weight=at([[0,0],[max(.01,acquire-.43),0],[acquire,1],[12,1]],t)[0]
   hh.append([t,px+(-.112 if code=='d' else .112),py-.008,pz,weight])
  p['court_award_'+code]=tr(*pp);hand(a[r],side,hh,[[0,.03],[acquire,.59],[9.5,.70],[12,.57]])
 for r,side,sgn in [('marina','r',-1),('gleb','l',1)]:
  hh=[]
  for t in [0,1.4,2.8,4.1,5.5,6.8,8,9.3,10.6,12]:
   x,y,_=at(a[r]['root'],t);w=at([[0,.06],[1.4,.27],[2.8,.89],[4.1,.94],[5.5,.35],[6.8,.65],[8,.94],[9.3,.49],[10.6,.20],[12,.08]],t)[0]
   hh.append([t,x+sgn*(.17+.32*w),y-.09-.14*w,1.08+.21*w,w])
  hand(a[r],side,hh,[[0,.08],[4,.20],[8,.16],[12,.07]])
 for name in ['court_bundle','court_deck','court_register','court_case','court_pencil']:p[name]={'transform':[[0,*props[name]['transform'][-1][1:]]]}
 # The loose weight is deliberately slid off the edge before the first pickup,
 # and stays on the chair. No phantom prop transfer at the editorial cut.
 p['court_puck']=tr((0,-1.73,1.714,.480),(.23,-1.73,1.714,.480),(.62,-1.807,1.727,.478),(.78,-1.807,1.727,.470),(12,-1.807,1.727,.470))
 for r in ('adulta','adultb','nina'):
  # Background contact continuity: workers remain at that exact placement for
  # this close-up. The nearer volunteer retains her book and tucked pencil.
  a[r]['root']=[[0,*prev[r]['root'][-1][1:]]]
  a[r]['feet']={side:[[0,*track[-1][1:]]] for side,track in prev[r]['feet'].items()}
  for side,h in prev[r].get('hands',{}).items():
   hand(a[r],side,[[0,*h['keys'][-1][1:]]],[[0,h['grip'][-1][1]]])

 return a,p
def create(root=ROOT,merge=True):
 root=Path(root);a,p=performance();entries={}
 cams=[
 [[0,-1.89,-1.28,1.52,.68,1.14,1.18,41],[1.68,-1.65,-1.11,1.49,.97,1.08,1.31,41],[3.56,-1.01,-.93,1.45,.76,.98,1.14,39],[5.3,-.25,-.68,1.43,.30,.78,1.18,39],[6.68,.37,-.51,1.45,.87,.82,1.19,42],[8.11,.86,-.25,1.42,.84,.83,1.225,45],[9.4,.86,-.23,1.42,.88,.84,1.23,45],[10.49,.63,-.50,1.48,1.35,1.19,1.36,42],[12,.37,-1.04,1.53,1.92,1.47,1.25,40]],
 # Follow the advancing right-hand copy from the clear aisle, not through the volunteer.
 [[0,3.98,0.3,1.55,2.13,2.29,1.34,41],[1.8,3.75,0.41,1.62,1.61,1.76,1.36,35],[3.25,2.83,0.03,1.87,-0.25,1.43,1.19,32],[4.4,1.94,-0.04,1.83,-0.82,1.42,0.97,37],[5.3,1.65,0.18,1.74,-0.62,1.19,1.03,39],[6.3,1.7,0.14,1.71,-0.28,0.78,1.27,37],[7.2,1.96,0.15,1.66,0.25,0.71,1.32,38],[7.85,2.27,0.2,1.53,0.73,0.75,1.28,41],[8.52,2.59,0.23,1.41,1.12,0.77,1.24,44],[9.5,2.57,0.23,1.42,1.59,0.89,1.24,44],[10.55,2.42,0.02,1.62,1.57,1.07,1.34,36],[12,2.3,-0.26,1.71,1.65,1.14,1.39,34]]]
 for i,(l,cam) in enumerate(zip('dv',cams),5):
  dressing=V+f'e03_court_podium_{l}.glb';room(l).emit(root/dressing);clip=V+f'clips/ce03s01p0{i}.json'
  write(root/clip,dict(version=1,clock='shot',baked=True,duration=12,camera=cam,actors=a,props=p));entries[f'E03.S01.P0{i}']=dict(set='courtyard',setup='measured',model=WORLD,dressing=dict(model=dressing),cast=[dict(role=r,model=V+MODELS[r]+'.glb') for r in a],clip=clip)
 if merge:merge_unit(root,'E03',dict(schema=1,shots=entries),entries,replace=True)
 return entries
if __name__=='__main__':
 import sys
 create(merge='--no-merge' not in sys.argv)
