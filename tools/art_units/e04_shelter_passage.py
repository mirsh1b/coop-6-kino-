"""E04.S04, local 19..37s: authorial street passage to a municipal van.
Common bodies/van timings; genuine editable wet street/performers from the project,
different tied-to-world evidence per role. No store of secrets or added choices.
"""
from pathlib import Path
from copy import deepcopy
from math import sin,cos,radians,pi
import argparse,io,json
from PIL import Image,ImageDraw,ImageFont
from e03_court_model import Model
from e04_reels import at
from e04_score import rows,hand
from e04_balance import bake,simplify
from e04_final_tracks import xform
from merge_unit import write as merge
ROOT=Path(__file__).resolve().parents[2];V='assets/visual/'
PP={ 'van':(6.7,-.64,0),'door':(6.72,.079,.45),'umbrella':(-3.04,2.50,1.25),'folder':(5.54,1.10,.88)}
ROLE={'denis':1,'vera':2,'older':12,'asya':8,'daughter':17}
IDS=('E04.S04.P05','E04.S04.P06')
def write(path,o):path.write_text(json.dumps(o,separators=(',',':'),ensure_ascii=False,allow_nan=False)+'\n')
def printleaf():
 """The codified 13 with/without a suffix and one/two arches were witnessed by Vera in E04.S01–02. No invented address, date or private call."""
 m=Model();m.mat('sheet','f0ece1',.84);m.mat('inkpaper','ffffff',.83,0,'imprint');m.mat('staple','8f9692',.34,.66)
 im=Image.new('RGB',(456,640),(221,219,205));dr=ImageDraw.Draw(im)
 def font(n,b=False):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',n)
 ink=(47,61,64);faint=(128,139,134);blue=(60,86,106)
 dr.rectangle((22,20,434,620),outline=faint,width=2);dr.rectangle((23,20,433,78),fill=(83,101,103))
 dr.text((40,34),'СХЕМА ПЕРЕНОСА',font=font(25,1),fill=(246,243,229))
 for j,t in enumerate(('ПРЕЖНЯЯ СХЕМА','НОВАЯ СХЕМА')):
  y=96+j*241;dr.text((41,y),t,font=font(22,1),fill=ink);dr.text((40,y+36),'13',font=font(70,1),fill=blue)
  if not j:dr.text((149,y+57),'+ литера',font=font(26),fill=ink)
  dr.line((51,y+150,378,y+150),fill=faint,width=4)
  for i in range(j+1):
   x=186+i*78;dr.arc((x,y+106,x+55,y+163),180,360,fill=blue,width=9);dr.line((x,y+132,x,y+152),fill=blue,width=7);dr.line((x+55,y+132,x+55,y+152),fill=blue,width=7)
  dr.line((40,y+190,415,y+190),fill=faint,width=2)
 dr.text((42,588),'Служебная копия',font=font(16),fill=ink)
 buf=io.BytesIO();im.save(buf,'PNG',optimize=True);m.maps['imprint']=('image/png',buf.getvalue())
 n='shelter_copy_insert';m.box(n,'sheet',(0,.001,.0152),(.18,.243,.002))
 m.quad(n,'inkpaper',(-.088,-.119,.0164),(.088,-.119,.0164),(.088,.121,.0164),(-.088,.121,.0164),[(0,1),(1,1),(1,0),(0,0)])
 m.tube(n,'staple',(-.053,.114,.017),(-.040,.114,.017),.001,7)
 return m
def actor(root,neck,spine=None,drop=None):
 v={'root':rows(*root),'neck':rows(*neck)}
 if spine:v['spine']=rows(*spine)
 if drop:v['drop']=rows(*drop)
 return v
def fingers(a,s,points):
 hand(a,s,[p[:5] for p in points],[(p[0],p[5]) for p in points]);a['hands'][s]['pad']='palm_locked'
def localPoint(x,y,yaw,side,fwd,z):
 a=radians(yaw);return (x+cos(a)*side+sin(a)*fwd,y+sin(a)*side-cos(a)*fwd,z)
def stepup(feet,up):
 for side,track in feet.items():
  for p in track:p[3]=round(p[3]+at(up,p[0])[0],5)
def driveway():
 """Rocking body is unnecessary: the open door, hand, separate rising feet and seated guest occupy measured GLB slots."""
 old=actor([(0,-4.08,4.0,-8),(.65,-4.10,3.54,-8),(1.32,-4.25,2.89,-9),(2.03,-4.29,2.11,18),(2.62,-3.93,1.89,78),(4.18,-2.14,1.78,86),(5.85,-.13,1.71,87),(7.5,1.86,1.55,83),(9.05,3.72,1.33,83),(10.23,5.05,1.05,75),(11.24,6.17,.69,68),(11.88,6.83,.56,63),(12.20,7.02,.52,49),(12.50,7.03,.49,20),(12.93,7.18,.48,34),(13.50,7.54,.48,32),(13.81,7.66,.47,15),(14.16,7.55,.47,-46),(14.68,6.94,.39,-58),(15.04,6.75,.28,-13),(15.43,6.71,.075,-8),(15.90,6.69,-.20,-7),(16.31,6.58,-.32,-90),(16.78,6.34,-.33,90),(17.16,6.32,-.34,88),(18,6.32,-.34,89)],
 [(0,1,1,-1),(.72,5,7,0),(1.69,7,-4,-1),(2.62,-2,4,0),(4.4,-5,9,1),(6.1,-3,3,1),(8.2,1,-8,0),(9.35,-4,12,1),(10.67,-4,7,2),(11.47,6,-5,0),(12.11,16,2,-1),(13.15,10,7,1),(14.22,7,-11,0),(15.28,21,0,1),(16.19,16,7,0),(17.22,4,-21,-1),(18,0,-13,0)],
 [(0,3,-1,1),(2.4,6,0,-1),(5.8,5,2,1),(9.8,3,-1,1),(11.5,8,2,1),(12.47,12,-5,-2),(13.74,9,3,-2),(14.4,11,-4,0),(15.18,26,-2,1),(15.68,33,1,-2),(16.29,28,-6,0),(16.84,16,2,-1),(17.32,7,-3,0),(18,4,2,1)],
 [(0,0),(14.46,0),(15.01,-.11),(15.38,-.31),(15.77,-.48),(16.2,-.53),(16.43,-.41),(16.81,-.44),(17.16,-.50),(18,-.50)])
 old['elevation']=rows((0,0),(15.01,0),(15.43,.16),(15.84,.32),(16.24,.375),(16.77,.323),(17.14,.271),(18,.271))
 # The adult daughter already sits in the moving van, facing the door, in an ochre jacket.
 travel=[(0,-3.85),(.69,-2.64),(1.65,-1.23),(2.58,-.33),(3.27,-.036),(3.57,0),(18,0)]
 dau=actor([(t,7.23+x,-.96,-65) for t,x in travel]+[],[(0,0,0,0),(2.82,-2,12,-1),(4.12,-4,19,1),(8.24,-3,7,-1),(10.89,-6,17,1),(12.8,-1,22,-1),(15.78,8,9,0),(16.89,1,-12,1),(18,1,-12,0)],[(0,2,1,-1),(8.36,5,2,0),(12.06,9,-3,0),(15.67,7,2,1),(17.7,4,0,0)],[(0,-.50),(18,-.50)])
 dau['elevation']=rows((0,.271),(18,.271))
 # She responds with an open palm from her own seat. It is not a second hand
 # controlling the latch; her father chooses when to bring his foot aboard.
 for side,knots in [('l',[(0,7.23,-.76,.88,.68,.18),(3.57,7.23,-.76,.88,.68,.18),(6.09,7.20,-.73,.92,.73,.11),(7.13,7.20,-.70,1.13,.91,.08),(7.50,7.17,-.70,1.17,.92,.09),(8.48,7.18,-.71,1.11,.88,.13),(10.02,7.22,-.76,.91,.80,.18),(14.6,7.22,-.76,.91,.80,.18),(15.88,7.13,-.65,1.02,1,.17),(16.53,7.09,-.61,1.031,1,.18),(17.16,7.07,-.62,1.021,1,.18),(18,7.18,-.74,.90,.86,.17)]),('r',[(0,7.02,-1.08,.87,.72,.24),(3.57,7.02,-1.08,.87,.72,.24),(7.25,7.05,-1.07,.91,.82,.22),(12.48,7.04,-1.07,.89,.76,.20),(16.35,7.02,-1.05,.96,.78,.28),(18,7.06,-1.08,.89,.75,.19)])]:
  other=[(t,x+at(travel,t)[0],y,z,w,g) for t,x,y,z,w,g in knots]
  # While the van approaches, the body/feet/arms move on one identical rail.
  first=knots[0];other[1:1]=[(t,first[1]+offset,*first[2:]) for t,offset in travel[1:-2]]
  fingers(dau,side,other)
 dau['feet']={s:[[t,7.00+dx+off,-.76+dy,.657] for t,off in travel] for s,dx,dy in [('l',-.01,.05),('r',.13,-.04)]}
 d=actor([(0,-4.60,4.38,29),(1.91,-4.60,4.36,35),(2.81,-4.04,4.02,17),(3.38,-4.01,3.49,-4),(3.94,-4.00,3.04,74),(4.74,-3.22,3.01,84),(6.05,-1.48,3.03,88),(7.72,.56,2.95,86),(9.50,2.91,2.78,73),(11.18,4.30,2.12,57),(12.54,4.68,1.67,56),(13.44,4.75,1.61,64),(15.49,4.76,1.61,96),(17.08,4.77,1.61,94),(18,4.77,1.61,81)],
 [(0,0,5,0),(1.60,6,9,0),(3.37,5,-11,-1),(5.48,2,-7,0),(6.8,-3,14,0),(9.33,3,-6,1),(11.3,-1,16,-1),(13.45,3,14,0),(15.52,12,-9,0),(17.43,8,4,0),(18,5,3,1)])
 ve=actor([(0,-3.60,4.10,-99),(.58,-3.84,4.08,-84),(1.31,-4.02,4.02,-8),(2.11,-4.00,3.59,-3),(2.67,-3.88,3.16,77),(4.26,-2.14,3.11,88),(6.12,-.11,3.16,86),(7.97,1.96,2.98,81),(9.65,3.92,2.58,64),(10.91,4.73,2.03,68),(11.97,5.54,1.89,84),(12.51,5.93,1.86,30),(13.08,6.06,1.91,1),(15.26,6.07,1.91,5),(16.62,6.10,1.92,-18),(18,6.10,1.93,-26)],
 [(0,2,-13,1),(1.40,5,3,1),(3.25,0,-17,-1),(5.28,3,-11,0),(7.3,1,-5,0),(9.85,3,9,-1),(11.25,10,5,0),(12.35,20,5,1),(13.17,28,2,0),(15.07,21,-4,1),(16.33,18,-6,0),(17.47,3,-13,1),(18,2,-14,0)],
 [(0,2,4,2),(3,3,1,-1),(7.1,4,0,0),(11.76,9,3,-1),(12.67,26,-5,-2),(13.15,34,-4,-2),(13.55,28,0,2),(14.11,13,0,1),(14.71,4,2,0),(16.47,3,-1,1),(18,3,1,0)],
 [(0,0),(12.12,0),(12.65,-.13),(13.09,-.30),(13.47,-.25),(14.22,-.045),(14.63,0),(18,0)])
 a=actor([(0,-5.15,4.68,53),(2.93,-5.10,4.65,72),(3.49,-4.62,4.41,66),(4.21,-4.08,4.02,14),(4.86,-4.08,3.33,1),(5.27,-3.84,3.15,69),(6.89,-2.17,3.19,86),(8.97,.05,3.24,88),(10.29,1.81,3.10,79),(12.41,3.00,3.02,88),(14.68,3.92,2.94,82),(16.03,4.05,2.90,81),(18,4.05,2.90,74)],
 [(0,2,7,-1),(1.40,3,-1,0),(2.12,-1,15,0),(3.1,-2,19,1),(4.7,0,-16,0),(6.26,2,10,1),(7.4,-3,18,-1),(9.7,1,-6,0),(12.5,4,10,2),(15.78,5,15,0),(18,1,10,0)])
 people={'older':old,'vera':ve,'denis':d,'asya':a,'daughter':dau}
 # The palm runs directly along the actual translating outer bar, never across its glass.
 slider=[(0,0),(12.44,0),(12.65,.034),(12.96,.21),(13.42,.61),(13.78,.79),(16.89,.79),(17.18,.68),(17.62,.31),(17.92,.025),(18,0)]
 times=sorted({i/6 for i in range(109)}|{q[0] for q in slider+travel}|{0,1.21,2.03,2.61,11.9,12.19,12.32,12.44,13.78,13.94,14.18,15.07,15.46,16.3,16.81,17.16,18})
 right=[];left=[];canopy=[]
 for t in times:
  x,y,yaw=at(old['root'],t);h=at([(0,1.16),(.92,1.23),(1.39,1.54),(1.74,1.67),(2.19,1.68),(2.68,1.56),(9.8,1.54),(11.4,1.54),(12.4,1.56),(13.18,1.52),(13.83,1.46),(14.5,1.16),(15.56,1.16),(16.24,1.21),(16.85,1.12),(18,1.09)],t)[0]
  reach=at([(0,0),(1.07,0),(1.61,1),(2.25,1),(2.84,0),(18,0)],t)[0]
  point=localPoint(x,y,yaw,-.21-.11*reach,.19+.055*reach,h)
  if t<.75:
   # Start on exactly the old shot's right grip, then roll the ferrule clear of the doorway.
   u=at([(0,0),(.75,1)],t)[0];point=tuple(p*(1-u)+v*u for p,v in zip((-4.235,3.89,1.16),point))
  right.append((t,*point,1,.62 if t<14.1 else .68));canopy.append([t,point[0]+.013,point[1],point[2]+.073,0,0,0])
  default=localPoint(x,y,yaw,.20,.09,.91+at(old['elevation'],t)[0]+at(old['drop'],t)[0]*.5)
  handle=(7.155+at(slider,t)[0],.114,1.100);w=at([(0,0),(11.83,0),(12.19,.74),(12.35,1),(13.80,1),(13.94,.7),(14.19,0),(18,0)],t)[0]
  point=tuple(p*(1-w)+v*w for p,v in zip(default,handle))
  left.append((t,*point,max(.16,w),at([(0,.13),(12.19,.15),(12.43,.65),(13.78,.68),(14.06,.13),(18,.12)],t)[0]))
 fingers(old,'r',right);fingers(old,'l',left)
 old['hands']['r']['grip']=[[0,.60],[1.77,.66],[9.90,.62],[13.93,.64],[14.5,.71],[18,.68]]
 old['hands']['l']['grip']=rows((0,.12),(12.19,.13),(12.43,.62),(13.78,.66),(14.06,.13),(18,.12))
 for n in ('older','vera','denis','asya'):bake(people[n],18)
 # Climb in two planted steps. Wheels are stopped and door open before either sole leaves pavement.
 for side in ('r','l'):
  f=old['feet'][side];f[:]=[k for k in f if k[0]<14.83]
  for k in ([(14.84,6.85,.40,.074),(15.02,6.85,.40,.074),(15.21,6.81,.20,.285),(15.49,6.77,-.063,.417),(15.87,6.77,-.063,.417),(16.08,6.74,-.20,.605),(16.35,6.69,-.33,.657),(17.15,6.67,-.39,.657),(18,6.67,-.39,.657)] if side=='r' else [(14.85,6.96,.46,.074),(15.37,6.92,.43,.074),(15.62,6.86,.19,.272),(15.91,6.81,-.09,.417),(16.21,6.81,-.09,.417),(16.5,6.74,-.16,.626),(16.78,6.67,-.19,.657),(18,6.67,-.19,.657)]): f.append(list(k))
  old['feet'][side]=simplify(f,.008)
 folder=[(0,6.02,1.54,.513,0,0,0),(12.90,6.02,1.54,.513,0,0,0),(13.14,6.02,1.54,.515,3,0,0),(13.53,6.045,1.55,.628,12,-2,0),(13.96,6.062,1.58,.837,18,-1,2),(14.42,6.10,1.59,1.065,23,-2,4),(14.84,6.104,1.60,1.089,26,-2,6),(15.87,6.102,1.60,1.097,27,-2,6),(16.90,6.08,1.60,1.094,25,0,2),(18,6.06,1.61,1.041,21,-1,-1)]
 def edge(row,dx,dy): # Existing folder at local origin, rotations match the player's YZX convention.
  import math
  t,x,y,z,rx,ry,rz=row;cx,sx=cos(radians(rx)),sin(radians(rx));cz,sz=cos(radians(rz)),sin(radians(rz));cy,sy=cos(radians(ry)),sin(radians(ry))
  # apply local X then local Y then global Z (angles here are small); calibration compares live pad.
  xx=cy*dx+sy*sx*dy;yy=cx*dy;zz=sx*dy*cy-sy*dx
  return (x+cz*xx-sz*yy,y+sz*xx+cz*yy,z+zz)
 for side,dx,dy in [('l',.078,.079),('r',-.078,.086)]:
  pts=[(0,-3.71,3.99,.91,0,.12),(11.91,5.78,1.82,.94,0,.12),(12.41,6.03+dx,1.71,.768,.65,.14),(12.90,*edge(folder[0],dx,dy),1,.21)]
  pts+=[(q[0],*edge(q,dx,dy),1,.55 if q[0]<14.6 else .48) for q in folder[2:]]
  fingers(ve,side,pts)
 # Asya counts neither heads nor houses: she looks at the man and speaks the already recorded line.
 # Her short open-hand cue lands well before she reaches the two unattended chairs.
 fingers(a,'l',[(0,-4.83,4.24,.89,0,.15),(2.38,-4.99,4.55,1.04,.52,.11),(2.9,-4.92,4.62,1.10,.73,.11),(3.7,-4.30,4.47,1.07,.62,.15),(4.22,-3.98,3.99,.91,0,.12),(18,4.11,2.68,.91,0,.13)])
 folderbase=xform(PP['folder'],*folder)
 pr={'e04_umbrella':dict(xform(PP['umbrella'],*canopy),morph={'fold':rows((0,1),(1.37,1),(2.01,.57),(2.53,0),(13.68,0),(14.10,.12),(14.47,.65),(14.78,1),(18,1))}),'e04_van':xform(PP['van'],*[(t,6.7+x,-.64,0) for t,x in travel]),
 'e04_van_door':xform(PP['door'],*[(t,6.72+at(travel,t)[0]+at(slider,t)[0],.079,.45) for t in sorted({k[0] for k in travel+slider})]),
 'e04_pharmacy_door':{'transform':[[0,0,0,0,0,0,74,1],[5.06,0,0,0,0,0,74,1],[5.41,0,0,0,0,0,64,1],[5.81,0,0,0,0,0,31,1],[6.26,0,0,0,0,0,2,1],[6.44,0,0,0,0,0,0,1],[18,0,0,0,0,0,0,1]]},
 'e04_wet_chair_l':{'morph':{'fold':[[0,0]]}},'e04_wet_chair_r':{'morph':{'fold':[[0,0]]}},'e04_hall_folder':folderbase}
 return people,pr,folder
def cinematography():
 d=rows((0,-5.04,1.45,1.48,-4.12,3.96,1.36,37),(.98,-5.01,1.36,1.47,-4.19,3.20,1.39,35),(1.72,-4.98,.75,1.45,-4.27,2.44,1.44,36),(2.34,-4.87,.33,1.43,-4.15,1.99,1.45,35),(3.00,-4.39,.22,1.41,-3.66,1.87,1.46,34),(4.16,-2.83,.11,1.39,-2.06,1.75,1.43,34),(6.22,-.42,-.01,1.45,.39,1.67,1.47,34),(8.26,1.96,-.24,1.46,2.71,1.48,1.46,34),(9.60,3.41,-.09,1.50,4.22,1.25,1.47,34),(10.25,4.26,.61,1.53,5.08,1.04,1.49,29),(10.70,4.98,1.45,1.53,5.59,.88,1.48,29),(11.43,6.30,2.06,1.55,6.41,.63,1.46,33),(12.03,7.73,1.41,1.47,7.03,.46,1.26,36),(12.49,7.87,1.05,1.36,7.17,.15,1.14,40),(13.78,8.48,.93,1.36,7.90,.14,1.13,38),(14.72,8.33,1.13,1.61,6.93,.35,1.29,36),(15.68,7.65,1.10,1.61,6.70,.03,1.25,33),(16.74,7.04,1.14,1.56,6.55,-.33,1.29,32),(18,6.68,2.00,1.48,6.21,.11,1.11,29))
 v=rows((0,-4.01,2.00,1.47,-4.13,4.02,1.33,39),(1.1,-4.02,1.27,1.49,-4.13,3.63,1.34,37),(2.60,-3.88,1.04,1.57,-4.13,3.32,1.48,38),(4.09,-3.28,1.11,1.53,-3.55,3.17,1.49,37),(6.03,-1.31,1.26,1.52,-1.41,3.19,1.46,38),(8.12,.84,1.34,1.51,.59,3.23,1.48,36),(9.71,3.45,1.16,1.56,3.74,2.47,1.42,33),(11.24,5.01,1.14,1.54,5.11,1.99,1.36,33),(12.42,5.84,.98,1.41,6.03,1.59,.70,34),(13.02,6.005,1.01,1.30,6.02,1.55,.533,40),(13.95,6.04,1.23,1.58,6.06,1.60,.84,42),(14.89,6.085,1.39,1.77,6.10,1.61,1.10,46),(16.26,6.096,1.41,1.76,6.10,1.61,1.10,46),(17.14,6.059,1.37,1.76,6.08,1.61,1.10,41),(18,5.47,1.13,1.66,6.05,1.83,1.37,35))
 return [d,v]
def generate(root=ROOT,activate=False):
 root=Path(root);people,props,folder=driveway();cams=cinematography();gr={};clips={}
 for role,idx in [('denis',0),('vera',1)]:
  sid=IDS[idx];fp=V+'clips/e04_s04_shelter_'+('d' if not idx else 'v')+'.json';p=deepcopy(props)
  if idx:p['shelter_copy_insert']=xform((0,0,0),*folder)
  clip={'version':1,'clock':'shot','baked':True,'duration':18,'camera':cams[idx],'actors':people,'props':p}
  entry={'set':'rain_street','setup':'measured','model':V+'e04_road.glb','cast':[{'role':k,'model':V+f'actor{ROLE[k]:02}.glb'} for k in people],'clip':fp}
  if idx:entry['dressing']={'model':V+'e04_shelter_copy_v.glb'};printleaf().emit(root/entry['dressing']['model'])
  gr[sid]=entry;clips[fp]=clip;write(root/fp,clip)
 if activate:merge(root,'E04',{'schema':1,'shots':gr},IDS)
 return gr,clips
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=ROOT);p.add_argument('--activate',action='store_true');args=p.parse_args();generate(args.root,args.activate)
