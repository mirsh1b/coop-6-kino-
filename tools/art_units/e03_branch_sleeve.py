"""E03.S03 opening: real object inside a physical clear sleeve, or the choice of a quiet seat/paper.
The two roles receive separate pre-existing domain facts only, never the partner's selector.
Incomplete historical slots see neutral material; no result is guessed or persisted.
"""
from e03_court_entry import WORLD
from pathlib import Path
from math import sin,cos,pi,radians
import struct,json
from e03_court_model import js,align
from e03_branch_table import material as table,TABLE
from e02_street_reels import ROOT,MODELS,rig,rows,tr,hand,write
from e04_balance import bake
from e04_reels import at
from merge_unit import write as merge
V='assets/visual/';X,Y,Z=-.51,.02,.799

def geometry(seat,variant):
 m=table(seat);m.mat('sleeve_clear','d9f3f5',.29,.04);m.mat('binding','7f9a94',.65,0);m.mat('zip_teeth','bdc7be',.42,.4);m.mat('zip_pull','697c76',.40,.5);m.mat('chairpad','638276',.87,0);m.mat('signed_ink','57544c',.82,0)
 if seat=='v':
  # The left-seat award identity is out of this lens. Do not send either object
  # even if a player inspects their own local grant. The public case still exists.
  for n in ('real_rubber_puck','spare_steel_ring','quiet_queue_badge'):m.mesh.pop(n,None)
 n='award_sleeve';w=.095;h=.085
 m.quad(n,'sleeve_clear',(-w,-h,.002),(w,-h,.002),(w,h,.002),(-w,h,.002));m.quad(n,'sleeve_clear',(-w,-h,.037),(w,-h,.037),(w,h,.032),(-w,h,.032))
 for x in (-w,w):m.tube(n,'binding',(x,-h,.020),(x,h,.018),.0025,8)
 m.tube(n,'binding',(-w,h,.019),(w,h,.019),.0025,8)
 for i in range(32):m.box(n,'zip_teeth',(-.086+i*.0056,-h,.022),(.004,.006,.003))
 m.box('award_slider','zip_pull',(0,0,0),(.015,.013,.008));m.tube('award_slider','zip_teeth',(0,-.004,.003),(.004,-.026,.005),.003,8)
 # Different from stationary seat row: actual portable free chair, visible on both sides.
 n='quiet_free_chair';m.box(n,'chairpad',(0,0,.443),(.414,.373,.046));m.box(n,'pine',(0,.156,.730),(.408,.041,.203));
 for x in (-.175,.175):
  m.tube(n,'dark',(x,-.165,.019),(x,.166,.858),.014,10);m.tube(n,'dark',(x,.165,.019),(x,-.128,.448),.014,10)
  for y in (-.165,.165):m.tube(n,'rubber',(x,y,.001),(x,y,.033),.022,10)
 if seat=='v':
  # Neutral breast-height pane hides the offscreen waiting child, without ever deploying a camera at the face.
  q='waiting_booth';m.box(q,'canvas',(1.0,1.23,.425),(.73,.09,.85));m.box(q,'pine',(1.0,1.19,.864),(.79,.34,.031));
  n='low_mic';m.tube(n,'dark',(0,0,0),(0,0,.26),.009,10);m.tube(n,'black',(0,0,.26),(0,0,.32),.018,12);m.tube(n,'mic' if 'mic' in m.mats else 'rubber',(0,0,.318),(0,0,.36),.022,12)
  if variant=='P':
   n='private_signing_sheet';m.box(n,'edge',(0,0,0),(.23,.16,.012));m.box(n,'paper' if 'paper' in m.mats else 'stitch',(0,0,.008),(.218,.145,.004));m.box(n,'dark',(0,.05,.011),(.097,.014,.006));
   n='own_small_glove';m.tube(n,'chairpad',(0,.164,-.113),(0,.021,-.015),.039,12,.028);m.tube(n,'canvas',(0,.045,-.031),(0,.013,-.012),.029,12);m.tube(n,'chairpad',(0,.010,-.006),(0,-.031,.006),.026,12,.021)
   for i in range(4):m.tube(n,'chairpad',(-.017+.011*i,-.023,0),(-.019+.012*i,-.048,-.003),.007,8)
   # The pencil tip is below and ahead of the child's hand; adults never hold it.
   m.tube(n,'pine',(-.016,-.035,.004),(.015,-.071,-.033),.0033,10);m.tube(n,'signed_ink',(.015,-.071,-.033),(.017,-.073,-.035),.0028,10,.0005)
   for idx,(x0,y0,x1,y1) in enumerate([(-.046,-.024,-.033,-.006),(-.033,-.006,-.022,-.021),(-.022,-.021,-.006,-.010),(-.006,-.010,.012,-.015)]):m.tube('own_pencil_mark_'+str(idx),'signed_ink',(x0,y0,.012),(x1,y1,.012),.00085,6)
 return m

def transparent(m,path):
 m.emit(path);raw=path.read_bytes();s=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+s]);k=next(m for m in g['materials'] if m['name']=='sleeve_clear');k['pbrMetallicRoughness']['baseColorFactor'][3]=.16;k['alphaMode']='BLEND';k['doubleSided']=True;j=align(js(g),b' ');b=raw[20+s:];path.write_bytes(struct.pack('<III',0x46546C67,2,20+len(j)+len(b))+struct.pack('<II',len(j),0x4e4f534a)+j+b)

def move(seat,v):
 sleeve=rows((0,X,Y,Z),(8.70,X,Y,Z),(10.1,X,Y,Z),(11.5,-.51,.075,.830),(13.0,-.46,.21,.942),(14.6,-.38,.36,1.020),(16.0,-.34,.53,1.002),(17.4,-.32,.63,.985),(19.0,-.31,.68,.984),(21,-.31,.68,.984));zipx=rows((0,-.083),(8.08,-.083),(8.24,-.059),(8.53,.042),(8.70,.086),(21,.086))
 times=sorted({i/7 for i in range(148)}|{r[0] for r in sleeve+zipx}|{2.25,3.8,5.20,7.40,11.8});sl=[];slider=[];hleft=[];hright=[]
 award=rows((0,0),(2.25,0),(3.8,.30),(5.20,.69),(7.40,1),(21,1));start_r=(-.770,.16,.803);start_s=(-.19,.172,.823)
 objr=[];objs=[]
 for t in times:
  x,y,z=at(sleeve,t);dx=at(zipx,t)[0];f=at(award,t)[0];sl.append([t,x,y,z]);slider.append([t,x+dx,y-.085,z+.024]);hleft.append([t,x+.087,y+.074,z+.029,at([(0,0),(1.4,.74),(2.3,1),(19.2,1),(21,.86)],t)[0]])
  sel=start_r if v=='R' else start_s
  xO=sel[0]+(x-sel[0])*f;yO=sel[1]+(y-sel[1])*f;zO=sel[2]+(z+.004-sel[2])*f+.077*sin(f*pi)
  if seat=='d':
   objr.append([t,*( (xO,yO,zO) if v=='R' else start_r )]);objs.append([t,*( (xO,yO,zO) if v=='S' else start_s )]);
  if t<=7.4 and seat=='d' and v!='N':hright.append([t,xO+.024,yO+.010,zO+.016,at([(0,0),(1.45,.38),(2.25,1),(6.92,1),(7.4,.02)],t)[0]])
  else:hright.append([t,x+dx,y-.103,z+.027,at([(0,0),(7.4,.02),(8.08,1),(8.70,1),(9.42,.10),(10.4,0),(21,0)],t)[0]])
 props={'court_bundle':tr((0,-2.16,1.41,.57),(21,-2.16,1.41,.57)),'court_deck':tr((0,-3.15,2.77,.061),(21,-3.15,2.77,.061)),'court_register':tr((0,-1.04,1.72,.51,-86),(21,-1.04,1.72,.51,-86)),'competition_box':tr((0,-.23,.19,TABLE+.005),(21,-.23,.19,TABLE+.005)),'cabinet_lid':tr((0,-.89,.43,.815),(21,-.89,.43,.815)),'award_sleeve':tr(*sl),'award_slider':tr(*slider)}
 if seat=='d':props.update(real_rubber_puck=tr(*objr),spare_steel_ring=tr(*objs))
 chair=rows((0,1.83,.24,0),(3.80,1.83,.24,0),(5,1.81,.28,.036),(6.7,1.63,.43,.061),(8.6,1.46,.69,.059),(10.4,1.42,.96,.043),(11.2,1.42,1.01,0),(21,1.42,1.01,0));props['quiet_free_chair']=tr(*chair)
 a={'marina':rig([(0,-.27,.65,-168),(1.9,-.35,.61,-164),(3.4,-.44,.58,-151),(5.8,-.43,.57,-158),(8.6,-.42,.50,-169),(10.2,-.43,.53,-167),(12.8,-.44,.61,-147),(14.8,-.36,.74,-151),(17.4,-.21,.93,-142),(21,-.22,.96,-144)],[(0,10,5,0),(2.5,23,4,0),(6,25,-5,-1),(8.7,19,4,1),(11,12,-9,0),(15,6,9,0),(21,4,0,1)]),'gleb':rig([(0,2.08,.82,149),(3.8,2.05,.72,155),(6.7,1.83,.83,154),(8.6,1.68,1.10,151),(11.2,1.63,1.40,153),(12.8,1.67,1.50,141),(16,1.75,1.62,119),(21,1.74,1.62,128)],[(0,6,-6,0),(3.5,20,2,0),(8.2,15,-8,0),(11,18,3,1),(14,7,-15,0),(21,1,6,0)])}
 hand(a['marina'],'l',hleft,rows((0,.07),(2,.72),(8.7,.76),(18,.72),(21,.65)));hand(a['marina'],'r',hright,rows((0,.08),(2.25,.65),(5.7,.66),(7.40,.09),(8.08,.72),(8.70,.72),(9.42,.12),(21,.05)))
 for side,dx in [('l',.141),('r',-.141)]:
  keys=[]
  for t in sorted({i/7 for i in range(148)}|{q[0] for q in chair}):
   x,y,z=at(chair,t);keys.append([t,x+dx,y+.156,z+.762,at([(0,0),(2.75,.02),(3.80,1),(10.5,1),(11.7,.20),(12.6,0),(21,0)],t)[0]])
  hand(a['gleb'],side,keys,rows((0,.03),(3.80,.72),(10.55,.72),(12,.07),(21,.04)))
 if seat=='v':
  mic=rows((0,1.20,1.16,.874,0,0,0),(4,1.20,1.16,.874,0,0,0),(9.5,1.20,1.16,.874,0,0,0),(12,1.20,1.16,.874,0,0,0),(13.4,1.19,1.15,.874,70,0,0),(15.3,1.19,1.15,.874,83,0,0),(21,1.19,1.15,.874,83,0,0)) if v=='M' else rows((0,1.19,1.15,.874,83,0,0),(21,1.19,1.15,.874,83,0,0));props['low_mic']=tr(*mic)
  if v=='M':
   pres=rig([(0,1.65,1.90,153),(9.5,1.55,1.76,156),(11.3,1.42,1.61,163),(13.4,1.42,1.62,163),(15.3,1.43,1.63,156),(17.2,1.52,1.84,118),(21,1.54,1.88,117)],[(0,5,0,0),(9.5,7,10,0),(11.8,24,-3,1),(14.6,18,8,1),(16.4,10,-10,0),(21,3,7,0)])
   h=[]
   for t in sorted({i/7 for i in range(148)}|{r[0] for r in mic}):
    xx,yy,z,rx,ry,rz=at(mic,t);aa=radians(rx);h.append([t,xx,yy-.24*sin(aa),z+.24*cos(aa),at([(0,0),(10.3,0),(11.8,1),(15.3,1),(16.5,0),(21,0)],t)[0]])
   hand(pres,'r',h,rows((0,.04),(10.3,.04),(11.8,.74),(15.3,.74),(16.5,.04),(21,.04)));a['adultb']=pres
  if v=='P':
   paper=(.87,1.15,.881);props['private_signing_sheet']=tr((0,*paper),(21,*paper));pts=[(-.046,-.024),(-.033,-.006),(-.022,-.021),(-.006,-.010),(.012,-.015)];start=14.0;hz=.42
   path=rows((0,.89,1.45,.69),(12.1,.89,1.45,.69),(13.5,.87,1.27,.90));
   for i,(xx,yy) in enumerate(pts):path.append([start+hz*i,paper[0]+xx-.017,paper[1]+yy+.073,paper[2]+.012+.035]);
   path+=rows((16.2,.875,1.28,.94),(17.35,.89,1.45,.69),(21,.89,1.45,.69));props['own_small_glove']=tr(*path)
   for i in range(4):props['own_pencil_mark_'+str(i)]={**tr((0,*paper),(21,*paper)),'visible':[[0,0],[start+hz*(i+1)-.004,0],[start+hz*(i+1),1],[21,1]]}
 for act in a.values():bake(act,21)
 return a,props

def create(root=ROOT):
 root=Path(root);gr={};d=[[0,-1.69,-1.43,1.51,-.47,.15,.87,40],[1.8,-1.47,-1.08,1.44,-.48,.14,.86,39],[3.6,-1.23,-.81,1.40,-.48,.12,.87,43],[6.4,-1.05,-.62,1.34,-.51,.04,.839,46],[8.5,-1.06,-.57,1.33,-.51,.02,.832,46],[10.5,-1.20,-.73,1.41,-.49,.07,.87,41],[13.2,-1.33,-.86,1.48,-.44,.22,.95,39],[16.4,-1.53,-.90,1.49,-.34,.52,1.06,39],[21,-1.71,-1.04,1.52,-.30,.65,1.16,40]];v=[[0,2.68,-1.96,1.41,1.68,.46,.95,41],[3,2.45,-1.53,1.40,1.72,.49,.93,40],[7.2,2.32,-1.17,1.29,1.54,.55,.72,42],[10,2.17,-.91,1.32,1.43,.96,.79,39],[12.5,1.90,-.45,1.39,1.16,1.12,.99,39],[14.2,1.35,.18,1.40,.94,1.16,.90,43],[16.3,1.30,.22,1.39,.94,1.18,.92,43],[18.4,1.62,-.08,1.45,1.11,1.17,.92,40],[21,1.94,-.31,1.43,1.24,1.15,1.03,39]]
 miccam=[r.copy() for r in v]
 for r in miccam:
  if r[0]>=12.5:
   t=r[0];r[1],r[2],r[3]=[1.82,-.38,1.39] if t<18 else [1.95,-.53,1.42];r[4],r[5],r[6]=[1.18,.99,.97] if t<14 else [1.19,.90,.93];r[7]=37
 for n,s,w in [(1,'d','N'),(7,'d','R'),(9,'d','S'),(2,'v','N'),(8,'v','M'),(10,'v','P')]:
  tag=f'E03.S03.P{n:02}';a,p=move(s,w);clip=V+f'clips/ce03s03p{n:02}.json';dress=V+('e03_s03_sleeve_d.glb' if s=='d' else ('e03_s03_written_v.glb' if w=='P' else 'e03_s03_chair_v.glb'));transparent(geometry(s,w),root/dress);write(root/clip,dict(version=1,clock='shot',baked=True,duration=21,camera=d if s=='d' else miccam if w=='M' else v,actors=a,props=p));gr[tag]=dict(set='courtyard',setup='measured',model=WORLD,dressing={'model':dress},cast=[dict(role=r,model=V+MODELS[r]+'.glb') for r in a],clip=clip)
 merge(root,'E03',dict(schema=1,shots=gr),gr,replace=True)
if __name__=='__main__':create()
