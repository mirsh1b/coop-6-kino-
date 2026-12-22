"""E03.S02 middle 19 seconds: two causes and the adults choosing to listen.
A low, opaque sideline drape conceals the waiting children. Only the small
winter-gloved hands and crossing slips enter the frame; no child rendered at risk.
Numerical tracks per seat; no changes to decision history, time or titles.
"""
from e03_court_entry import WORLD
from pathlib import Path
from math import sin,cos,pi
from e03_court_model import Model
from e02_street_reels import ROOT,MODELS,rig,rows,tr,hand,write
from e04_balance import bake
from e04_reels import at
from merge_unit import write as merge
V='assets/visual/'

def geometry(seat):
 m=Model()
 for n,h,r,k in [('linen','737e70',.94,0),('stripe','899484',.88,0),('steel','657571',.52,.40),('rubber','353c39',.95,0),('paper','e2d9be',.90,0),('fold','b7a786',.87,0),('blue','477a93',.94,0),('orange','996d55',.93,0),('light','bfc0a7',.90,0),('leaf','779662',.83,0),('plum','9c7388',.88,0),('knit','b9ab8a',.96,0),('dark','474e48',.75,.13),('mic','3a4242',.60,.23),('oak','917861',.85,0)]:m.mat(n,h,r,k)
 n='notes_partition';# A real low equipment return counter, not blacking out the screen.
 m.box(n,'linen',(-.32,.37,.407),(2.09,.078,.805));m.box(n,'stripe',(-.32,.323,.622),(2.09,.011,.036));m.box(n,'steel',(-.32,.37,.834),(2.13,.089,.056));
 for x in (-1.30,.66):
  m.tube(n,'steel',(x,.37,.031),(x,.37,.85),.022,10);m.box(n,'rubber',(x,.37,.022),(.19,.25,.044))
 # A bench behind the screen supports hidden forearms at the right height. Only the cuff, glove and paper are in view.
 for handTag,col in [('a','blue'),('b','orange')]:
  o='small_sleeve_'+handTag;m.tube(o,col,(0,.27,-.32),(0,.037,.005),.052,12,.038);m.tube(o,'knit',(0,.048,-.002),(0,.022,.016),.041,12,.037)
  for i in range(7):m.tube(o,'light',(-.027+i*.008,.030,.028),(-.025+i*.008,.019,.035),.0014,6)
  # A winter glove, shaped rather than a floating pointing cursor. Four bent finger pads, stitched thumb.
  m.tube(o,col,(0,.019,.018),(0,-.040,.033),.031,12,.028)
  for i in range(4):
   x=-.021+i*.014;d=[.032,.040,.037,.029][i];m.tube(o,col,(x,-.039,.035),(x,-.039-d,.036),.0082,8,.0068)
  m.tube(o,col,(-.023,-.010,.030),(-.039,-.042,.047),.010,8,.007)
 for o in ('note_creased','note_stickers'):
  # Both source notes are readable as different shapes; private details are not loaded in Vera's set.
  w,h=(.092,.067) if o=='note_creased' else (.150,.100)
  for i in range(3):m.box(o,'paper',(.0006*i,-.0006*i,.0008*i),(w-.001*i,h,.0008))
  if seat=='d':
   if o=='note_creased':
    m.box(o,'fold',(0,0,.0029),(.002,h-.002,.0008));m.box(o,'fold',(0,0,.0031),(w-.003,.0015,.0006));m.box(o,'fold',(-.023,0,.0028),(.0009,h-.004,.0005))
   else:
    for i,(x,y) in enumerate([(-.047,.012),(-.022,-.021),(.018,.021),(.043,-.004)]):m.tube(o,['leaf','plum','blue','orange'][i],(x,y,.0024),(x,y,.0035),.008+i*.0007,6+i)
 m.box('wrong_lane_card','paper',(0,0,0),(.24,.14,.006));m.box('wrong_lane_card','fold',(-.086,0,.004),(.012,.087,.002))
 # Visible microphone, hinge and cable guide; it is moved away from the loud queue toward an empty chair.
 n='quiet_mic_foot';m.tube(n,'rubber',(0,0,0),(0,0,.03),.108,16);m.tube(n,'steel',(0,0,.025),(0,0,.88),.017,12);m.tube(n,'dark',(0,0,.865),(0,0,.9),.026,12)
 n='quiet_mic_arm';m.tube(n,'dark',(0,0,0),(.042,-.165,.044),.010,10);m.tube(n,'steel',(.042,-.165,.044),(.057,-.219,.053),.014,10);m.tube(n,'mic',(.057,-.219,.053),(.069,-.261,.059),.025,12,.029)
 return m

def action():
 props={'court_bundle':tr((0,-2.16,1.41,.57),(19,-2.16,1.41,.57)),'court_deck':tr((0,-3.15,2.77,.061),(19,-3.15,2.77,.061)),'court_register':tr((0,-1.04,1.72,.51,-86),(19,-1.04,1.72,.51,-86))}
 a={'adulta':rig([(0,-.92,-.27,10),(2.3,-.88,-.08,-7),(4.1,-.82,-.04,-4),(6.1,-.93,-.12,26),(8.2,-1.12,-.16,-91),(10.2,-1.29,-.09,-141),(15,-1.38,.05,-154),(19,-1.35,.17,-149)],[(0,4,0,0),(2.5,23,4,1),(4.7,30,-5,2),(7.7,16,-14,0),(11,4,8,-2),(17,6,6,0),(19,7,2,0)]),'adultb':rig([(0,.41,-.30,-18),(4.1,.37,-.15,-7),(6.1,.30,-.04,1),(7.5,.30,-.06,-14),(9.2,.39,-.21,17),(12,.52,-.30,38),(15,.60,-.27,31),(19,.63,-.23,-4)],[(0,6,-3,0),(4.2,12,-9,0),(6.5,23,2,0),(8.8,12,10,1),(11,9,16,0),(17,8,-6,0),(19,0,-8,0)]),'nina':rig([(0,1.28,1.29,-83),(4.7,1.26,1.30,-79),(8.4,1.25,1.24,-116),(10.8,1.20,1.16,-120),(13.7,.98,1.00,-106),(15.8,.82,1.07,-149),(17.4,.74,1.20,-142),(19,.66,1.30,-142)],[(0,5,4,0),(4.5,5,-12,0),(9.1,14,10,0),(13,20,-7,0),(16.4,16,-16,1),(19,6,13,0)])}
 # Each volunteer receives only after both palms are near the same note, then withdraws it on a separate path.
 for letter,key,adult,x,trunc,baseTime in [('a','note_creased','adulta',-.82,-1.30,0),('b','note_stickers','adultb',.26,.62,2.35)]:
  t=baseTime;sleeve=rows((0,x,.65,.68),(1.5+t,x,.61,.785),(2.7+t,x,.48,.916),(3.55+t,x,.33,.978),(4.23+t,x,.31,.990),(4.85+t,x,.355,.963),(5.5+t,x,.49,.883),(6.4+t,x,.65,.69),(19,x,.65,.69))
  props['small_sleeve_'+letter]=tr(*sleeve)
  prop=[]
  for f in [0,1.5+t,2.7+t,3.55+t,4.23+t]:
   xx,yy,z=at(sleeve,f);prop.append([f,xx-.005,yy-.082,z+.040,0,0,0])
  prop+=rows((4.8+t,x-.016,.180,1.021,1,1,-2),(5.65+t,x-.021,.095,1.012,4,1,-3),(7.30+t,(x+trunc)/2,-.03,.968,9,1,-7),(9.15+t,trunc,-.08,.930,14,0,-9),(13+t,trunc-.01,-.08,.907,22,0,-11),(19,trunc-.01,-.08,.905,22,0,-11))
  props[key]=tr(*prop);keys=[]
  for zt in sorted({i/7 for i in range(134)}|{p[0] for p in prop}|{2.8+t,3.55+t,4.23+t}):
   if zt>19:continue
   xx,yy,z=at(prop,zt)[:3];w=at([(0,0),(2.7+t,0),(3.55+t,.63),(4.23+t,1),(19,1)],zt)[0];keys.append([zt,xx+.014,yy-.016,z-.010,w])
  hand(a[adult],'r' if letter=='a' else 'l',keys,rows((0,.06),(3.2+t,.1),(4.23+t,.64),(19,.66)))
 # Public obsolete card leaves the top rail; the subsequent microphone change is physical, not an overlay.
 card=rows((0,.49,.326,.865,0,0,0),(9.10,.49,.326,.865,0,0,0),(10.1,.50,.30,.904,12,2,-3),(11.3,.51,.22,.994,31,3,-7),(12.4,.55,.09,.969,42,2,-13),(14.6,.59,-.044,.921,49,1,-18),(19,.59,-.044,.921,49,1,-18));props['wrong_lane_card']=tr(*card)
 hh=[]
 for t in sorted({i/7 for i in range(134)}|{p[0] for p in card}):
  if t<=19:
   x,y,z=at(card,t)[:3];w=at([(0,0),(8.55,0),(9.12,1),(19,1)],t)[0];hh.append([t,x+.040,y-.022,z+.005,w])
 hand(a['adultb'],'r',hh,rows((0,.08),(8.5,.08),(9.45,.78),(19,.72)))
 mic=rows((0,1.05,1.10,.005),(10.4,1.05,1.10,.005),(12.1,1.05,1.10,.005),(13.7,.98,1.10,.005),(15,.82,1.18,.005),(16.25,.78,1.33,.005),(17.5,.75,1.45,.005),(19,.75,1.45,.005));props['quiet_mic_foot']=tr(*mic)
 arm=[[t,x,y,z+.889,0,0,at([(0,2),(11,2),(13,11),(15,29),(17,46),(19,46)],t)[0]] for t,x,y,z in mic];props['quiet_mic_arm']=tr(*arm)
 nh=[]
 for t in sorted({i/7 for i in range(134)}|{p[0] for p in mic}):
  if t<=19:
   x,y,z=at(mic,t);w=at([(0,0),(10,0),(11.8,1),(16.3,1),(17.8,0),(19,0)],t)[0];nh.append([t,x-.018,y,z+.83,w])
 hand(a['nina'],'l',nh,rows((0,.08),(10.4,.09),(11.8,.74),(16.4,.74),(17.8,.08),(19,.08)))
 for act in a.values():bake(act,19)
 return a,props

def create(root=ROOT):
 root=Path(root);a,p=action();out={};cams=[
 [[0,-1.63,-1.46,1.29,-.48,.37,.90,40],[1.5,-1.87,-.41,1.48,-.76,.39,.91,38],[3,-1.56,.25,1.49,-.77,.27,.99,45],[4.3,-1.48,.24,1.47,-.81,.20,1.02,47],[5.3,-1.12,.21,1.61,-.50,.24,1.0,41],[6.8,-.32,.19,1.59,.23,.22,1.01,47],[8.6,-.24,.15,1.59,.26,.15,1.02,46],[10.5,-.35,-.84,1.34,.32,.24,.99,40],[13,-.49,-1.02,1.41,.14,.35,.98,38],[16,-.71,-1.45,1.45,.05,.59,1.06,38],[19,-.98,-1.55,1.46,.13,.60,1.06,39]],
 [[0,2.53,-1.41,1.34,.55,.63,1.10,38],[3.6,2.40,-1.28,1.31,.18,.42,1.06,36],[6.2,2.16,-1.09,1.35,.23,.36,1.03,39],[8.6,2.06,-1.04,1.42,.51,.41,.99,37],[11.3,1.88,-.53,1.32,.95,1.0,.95,42],[13.2,1.78,-.31,1.30,.94,1.03,.95,43],[15.4,1.68,-.06,1.27,.85,1.13,.95,43],[17.4,1.64,.07,1.29,.79,1.27,.95,42],[19,1.87,-.06,1.37,.64,1.34,1.07,40]]]
 for n,seat,cam in zip((5,6),'dv',cams):
  key=f'E03.S02.P0{n}';dress=V+f'e03_s02_notes_{seat}.glb';clip=V+f'clips/ce03s02p0{n}.json';geometry(seat).emit(root/dress);write(root/clip,dict(version=1,clock='shot',baked=True,duration=19,camera=cam,actors=a,props=p));out[key]=dict(set='courtyard',setup='measured',model=WORLD,dressing={'model':dress},cast=[dict(role=r,model=V+MODELS[r]+'.glb') for r in a],clip=clip)
 merge(root,'E03',dict(schema=1,shots=out),out,replace=True)
if __name__=='__main__':create()
