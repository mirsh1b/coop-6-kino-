"""Assemble E02.S02's two parallel 19-second street cuts, in Blender metres.
One world-space performance crosses the edit at 35s. This offline file has no
player permissions or hints; the role's own camera/props are projected separately.
"""
import json,sys,math
from pathlib import Path
from copy import deepcopy
from e04_balance import bake,vector
from e04_reels import window,at
from e02_street_blocking import block_approach
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/art'))
from reel_helpers import MODELS
from e02_free_arm_settles import directing as direct_free_arms
def load(path):return json.loads(Path(path).read_text())
def write(path,x,pretty=False):
 p=Path(path);p.parent.mkdir(parents=True,exist_ok=True)
 p.write_text(json.dumps(x,ensure_ascii=False,allow_nan=False,indent=2 if pretty else None,separators=None if pretty else (',',':'))+'\n')
def rows(*a):return [list(x) for x in a]
def tr(*a):return {'transform':[[t,*(list(x)+[0]*6)[:6],1] for t,*x in a]}
def rig(track,neck=None,spine=None,drop=None):
 v={'root':rows(*track)}
 for k,t in [('neck',neck),('spine',spine),('drop',drop)]:
  if t is not None:v[k]=rows(*t)
 return v
def hand(a,side,trk,grip):
 a.setdefault('hands',{})[side]={'space':'world','pad':'palm','keys':trk,'grip':grip}
def postimes(*times):return sorted(set(times))
def make(root=ROOT):
 root=Path(root);visual='assets/visual/';folder=root/(visual+'clips')
 incoming=load(folder/'ce02s02p02.json');actor=incoming['actors']
 # x displacement and suspension while the truck pulls level with the signal.
 travel=rows((0,0,0,0),(2.6,.02,0,0),(4.1,.22,-.018,.004),(6.4,1.31,-.049,0),(9.0,2.77,-.083,.009),(11.8,4.14,-.098,.004),(13.8,4.59,-.106,0),(14.6,4.63,-.106,-.004),(15.0,4.64,-.106,0),(19,4.64,-.106,0),(38,4.64,-.106,0))
 travel=[[t,x,-y,z] for t,x,y,z in travel]  # neighbouring municipal bus uses the separate near lane
 # The runtime intentionally interpolates baked IK targets linearly. Dense
 # samples of the same smooth suspension prevent riders sliding on the moving bed.
 realTravel=[[t,*at(travel,t)] for t in postimes(*[q[0] for q in travel],*[i/8 for i in range(121)])]
 actors={}
 for n in ('portera','porterc','porterd'):
  x,y,yaw=actor[n]['root'][-1][1:];aa=rig([(t,x+dx,y+dy,yaw) for t,dx,dy,dz in travel],
   [(0,3,0,0),(2.2,0,-8,2),(4.4,4,8,-2),(7.9,6,12,1),(10.2,1,-1,0),(14.45,8,-8,1),(15.7,3,-6,0),(19,3,-6,0),(31,1,-12,1),(38,3,-6,0)],
   [(0,0,0,0),(2.6,0,0,0),(4.1,2,-1,0),(11.8,3,-2,0),(14.6,-4,1,0),(15.8,0,0,0),(38,0,0,0)])
  aa['elevation']=[[t,.728+dz] for t,dx,dy,dz in realTravel]
  aa['feet']={side:[[t,x0+dx,y0+dy,z0+dz] for t,dx,dy,dz in realTravel] for side,vals in actor[n]['feet'].items() for x0,y0,z0 in [vals[-1][1:]]}
  # No hover/walk inside the bed; a hand lands on the padded rail, not mid-air.
  sx,sy={'portera':(3.12,2.74),'porterc':(2.94,1.36),'porterd':(2.57,2.74)}[n]
  side={'portera':'l','porterc':'r','porterd':'l'}[n]
  aa['hands']={side:{'space':'world','pad':'palm','keys':[[t,sx+dx,sy+dy,1.401+dz,min(1,t/2.2)] for t,dx,dy,dz in realTravel],'grip':[[0,.03],[2.5,.51],[14.5,.60],[16.4,.31],[38,.31]]}}
  actors[n]=aa
 actors['porterb']=rig([(0,1.22,1.61,146),(1.2,1.16,1.72,120),(3.8,.89,2.05,87),(6.1,.62,2.15,78),(9,.52,2.18,68),(19,.52,2.18,72),(22,.47,2.59,152),(25,.34,2.95,-171),(28,.33,2.96,160),(38,.35,2.97,145)],[(0,3,0,0),(1.8,7,10,1),(4.1,-3,14,2),(9.5,-1,4,0),(16,2,-1,0),(31,4,8,2)])
 actors['portere']=rig([(0,1.27,1.74,115),(1.0,1.40,1.98,125),(3.3,1.58,2.29,102),(5.4,1.73,2.50,56),(9,1.76,2.58,70),(19,1.76,2.58,78),(22,2.28,2.63,86),(25,3.10,2.72,85),(29,4.41,2.70,94),(33,4.82,2.69,133),(38,4.82,2.69,139)],[(0,3,0,0),(2.9,-1,-8,1),(8.2,5,8,0),(13,1,3,1),(27,3,12,-2)])
 den=rig([(0,-2.07,1.39,-69),(.7,-2.05,1.37,-101),(2.4,-1.82,1.26,107),(4.4,-1.44,1.26,60),(5.6,-1.16,1.25,28),(7.1,-.94,1.27,-8),(10.6,-.65,1.26,-13),(12.4,-.43,1.25,26),(15.2,-.04,1.28,71),(19,.34,1.30,79),(21.2,.52,1.30,80),(23.6,.77,1.37,74),(26.2,.96,1.40,13),(29.2,1.09,1.42,-27),(32.4,1.10,1.43,-40),(35.5,1.10,1.43,-33),(38,1.10,1.43,-34)],
  [(0,3,0,0),(1.6,-4,16,2),(4.5,3,-15,-1),(6.8,14,-16,2),(8.2,19,-9,4),(10.8,17,-8,1),(12.3,1,17,0),(16.8,1,20,-2),(19,5,7,2),(21.1,19,-12,1),(24.5,11,-18,-2),(27.2,5,-12,0),(31.3,-1,14,1),(34.5,0,7,2),(36,8,-13,-2),(38,2,-5,0)],
  [(0,0,0,0),(4.5,2,-3,0),(8.3,8,-3,2),(11.1,7,-4,1),(13.5,1,6,-1),(19,1,3,0),(24.1,6,2,1),(31.2,0,-3,0),(38,1,-1,0)])
 vera=rig([(0,1.18,.74,136),(1.1,1.17,.73,153),(3.5,.86,.54,-139),(6.5,.55,.31,-104),(9.1,.34,.19,-72),(12.8,.34,.18,-65),(15.3,.43,.13,-53),(19,.59,.096,-69),(22.1,.65,.13,-74),(25,.73,-.04,-72),(29.6,.79,-.23,-84),(33.7,.78,-.26,-87),(38,.78,-.26,-87)],
  [(0,3,0,0),(2.9,2,7,-2),(5,-1,20,0),(6.55,17,-18,-3),(8.4,26,-13,1),(12,20,-8,2),(16.6,-5,24,-1),(19,9,-11,0),(23.7,17,-13,2),(28.2,4,13,-1),(31.2,-3,8,2),(34.5,5,-8,4),(38,0,-3,1)],
  [(0,0,0,0),(4.5,4,1,0),(7.3,16,1,3),(10.3,9,-1,2),(16,1,3,0),(19,4,1,0),(23.2,8,1,2),(30,2,2,0),(38,1,1,0)])
 actors.update(denis=den,vera=vera)
 asya=rig([(0,-3.65,1.51,84),(10,-3.65,1.51,84),(13.4,-2.86,1.29,101),(15.95,-2.28,.96,100),(19,-1.68,.46,67),(21.1,-1.28,.01,52),(22.45,-1.15,-.17,55),(24.55,-1.15,-.17,59),(26.5,-1.12,-.16,63),(28.1,-1.1,-.09,70),(30.75,-1.08,-.028,79),(32.5,-1.07,.01,83),(34.4,-1.11,.03,86),(36.1,-1.18,-.045,77),(38,-1.18,-.045,74)],
  [(0,-2,4,1),(11,6,12,-2),(16.2,13,-10,1),(19,14,-8,1),(22.8,21,-4,4),(24.9,16,1,1),(26,4,10,0),(28.8,2,6,-3),(31.5,11,-8,1),(33.6,4,-3,0),(34.8,-2,12,2),(38,2,8,0)],
  [(0,0,0,0),(19,3,1,0),(21.2,14,-3,3),(22.5,33,-7,8),(24.5,39,-5,7),(26.1,19,1,4),(27.5,8,-2,2),(30.1,13,-4,3),(32.2,9,-3,1),(33.9,3,1,0),(38,1,1,0)],
  [(0,0),(19,0),(21.15,-.07),(22.5,-.48),(23.55,-.68),(24.5,-.68),(25.65,-.42),(27.1,-.15),(28.3,-.08),(30.2,-.10),(32.5,-.10),(33.9,-.03),(35.5,0),(38,0)])
 tim=rig([(0,.19,3.0,-37),(11,.19,3,-37),(14.4,.18,2.29,-29),(17,.13,1.50,-24),(19,.09,1,-41),(21.4,-.01,.50,-38),(23.55,-.12,.13,-45),(25.6,-.18,-.085,-52),(27.6,-.20,-.11,-59),(30.3,-.17,-.03,-67),(32.5,-.16,.025,-74),(34.6,-.10,.09,-76),(36.65,-.07,.10,-79),(38,-.07,.10,-77)],
  [(0,2,5,0),(12,-1,8,1),(18,14,-8,2),(21,19,-4,-1),(24,17,6,1),(25.2,20,-8,1),(27.4,7,2,-2),(31,6,-6,1),(34.1,-1,5,2),(35.5,2,-4,-1),(38,0,6,0)],
  [(0,0,0,0),(19,2,3,0),(23.5,12,3,2),(25.7,27,6,-7),(27.4,19,2,-3),(29.4,7,-4,1),(31.8,11,-4,3),(34,4,3,1),(38,0,0,0)],
  [(0,0),(19,0),(23.1,-.04),(24.7,-.31),(25.4,-.44),(26.5,-.35),(28.5,-.12),(31,-.105),(32.5,-.085),(34.4,-.03),(36,0),(38,0)])
 actors.update(asya=asya,timur=tim)
 for n,a in actors.items():
  if 'feet' in a:continue
  old=actor.get(n,{}).get('feet');previous={k:tuple(v[-1][1:]) for k,v in old.items()} if old else None;bake(a,38,previous)
 board=rows((0,-.70,.147,.708,78),(4.8,-.70,.147,.708,78),(5.32,-.70,.128,.709,74),(5.60,-.70,.085,.681,68),(5.96,-.70,-.018,.579,58),(6.22,-.70,-.142,.474,45),(6.44,-.70,-.282,.339,31),(6.63,-.70,-.425,.166,13),(6.76,-.70,-.507,.049,-2),(6.86,-.70,-.514,.077,6),(7.02,-.70,-.512,.049,-1),(7.16,-.70,-.510,.043,0),(19,-.70,-.510,.043,0),(23.7,-.70,-.510,.043,0),(24.20,-.70,-.505,.082,5),(24.65,-.699,-.485,.165,26),(25.32,-.700,-.444,.346,53),(26.25,-.708,-.370,.562,73),(27.4,-.715,-.241,.735,83),(28.55,-.715,-.12,.801,86),(29.7,-.71,-.031,.804,87),(31,-.705,.074,.768,83),(32.10,-.70,.131,.728,79),(32.7,-.70,.147,.715,78),(33.15,-.70,.147,.715,78),(38,-.70,.147,.715,78))
 props={'fallen':tr(*[(t,x+.70,y+.51,z-.07,theta,0,0) for t,x,y,z,theta in board])}
 def atBoard(t,ox,oy):
  x,y,z,a=at(board,t);theta=math.radians(a);return (x+ox,y+oy*math.cos(theta)-.014*math.sin(theta),z+oy*math.sin(theta)+.014*math.cos(theta))
 def contact(a,side,ox,oy,weights,grips):
  # Palm and the object are sampled on the same curved lift. Dense samples
  # only during touch; do not generate histories for the other role's data.
  times=set([0,19,38,*[v[0] for v in weights],*[v[0] for v in board if 23<=v[0]<=35]])
  times.update(22+i/8 for i in range(108));track=[]
  for t in sorted(times):
   x,y,z=atBoard(t,ox,oy);track.append([round(t,4),round(x,5),round(y,5),round(z,5),round(at(weights,t)[0],5)])
  hand(a,side,track,grips)
 contact(asya,'r',-.283,.116,rows((0,0),(19,0),(21.9,0),(23.3,.72),(23.7,1),(32.7,1),(33.2,.97),(33.84,.20),(34.2,0),(38,0)),rows((0,.10),(23.22,.13),(23.69,.75),(32.5,.73),(33.2,.58),(34.1,.03),(38,.02)))
 contact(asya,'l',-.215,-.128,rows((0,0),(19,0),(22.1,0),(23.45,.85),(23.82,1),(30.2,.99),(31.1,.83),(32.74,.81),(33.43,0),(38,0)),rows((0,.03),(23.7,.66),(32.67,.61),(33.4,.04),(38,.04)))
 contact(tim,'l',.28,-.132,rows((0,0),(19,0),(24.38,0),(25.22,.53),(25.78,1),(32.9,1),(33.4,.76),(34.02,0),(38,0)),rows((0,.025),(25.01,.13),(25.81,.69),(32.95,.66),(33.50,.24),(34.19,.03),(38,.03)))
 # Use a physical receiver rather than an overlay at positions the leading hand
 # can actually reach. Both sides see its casing; only D's authorized GLB has waves.
 dev=[];grips=[]
 # Carry in front of the torso even while walking or turning, instead of a fixed
 # world offset which previously made the device pass behind the actor's back.
 # Tilt the screen upwards, in the space between his gaze and the side camera.
 gripTimes=postimes(*[q[0] for q in den['root']],0,.8,2.4,4.4,5.65,6.85,7.23,8.35,10.5,12.15,15.2,17.1,19,21.2,23.6,26.2,29.2,32.4,35.5,38,*[i*.25 for i in range(153)],*[.60+i*.05 for i in range(40)])
 for t in gripTimes:
  x,y,yaw=vector(den['root'],t);ang=math.radians(yaw);reach=.313;left=.105
  px=x+reach*math.sin(ang)+left*math.cos(ang);py=y-reach*math.cos(ang)+left*math.sin(ang)
  z=at(rows((0,1.04),(3.8,1.04),(6.0,1.11),(7.22,1.22),(10.5,1.24),(12.2,1.18),(17,1.04),(19,1.04),(23.6,1.05),(26.4,1.14),(30.0,1.20),(35,1.03),(38,1.03)),t)[0]
  tilt=-51.0;az=yaw-25
  if dev:az=dev[-1][-1]+((az-dev[-1][-1]+180)%360-180)
  dev.append([t,px,py,z,tilt,0,az])
  # Natural support from the underside of the near bezel, not from its lit face.
  dx,dy,dz=.062,.015,-.044;aa=math.radians(az);rx=math.radians(tilt);dyy=dy*math.cos(rx)-dz*math.sin(rx);dzz=dy*math.sin(rx)+dz*math.cos(rx)
  grips.append([t,px+dx*math.cos(aa)-dyy*math.sin(aa),py+dx*math.sin(aa)+dyy*math.cos(aa),z+dzz,1])
 props['street_reader']=tr(*dev);hand(den,'l',grips,rows((0,.29),(6.85,.47),(12.2,.46),(19,.40),(38,.40)))
 for n in ('truck','street_driver','chair','trolley','street_cover'):
  start=incoming['props'].get(n,{}).get('transform',[[0,0,0,0,0,0,0,1]])[-1]
  if n=='street_cover':
   pts=postimes(*[q[0] for q in travel],3.2,4.5,5.0,5.43,5.78,6.62,7.02,7.48,7.9,8.7,10.8,12.4,13.2,14.4,14.85,16.3)
   flap=rows((0,0),(2.6,.6),(4.1,-2),(4.5,1),(5,8),(5.43,-3),(5.78,2),(6.62,11),(7.02,-2),(7.48,6),(7.9,-1),(8.7,2.5),(10.8,4),(12.4,-2),(13.2,1),(14.4,4),(14.85,-1),(16.3,0),(38,0))
   props[n]=tr(*[(t,*at(travel,t),at(flap,t)[0],0,0) for t in pts])
  else:props[n]=tr(*[(t,start[1]+dx,start[2]+dy,start[3]+dz,*start[4:7]) for t,dx,dy,dz in travel])
 for wheel in ('lf','lr','rf','rr'):
  props['street_hub_'+wheel]=tr(*[(t,dx,dy,dz,0,round(math.degrees(dx/.366),3),0) for t,dx,dy,dz in travel])
 props['street_bus']=tr((0,0,0,0),(1.0,.03,0,0),(2.0,.23,0,0),(3.4,1.53,.014,.006),(4.6,3.81,.018,.009),(6.3,7.55,.012,0),(9.3,13.8,.008,0),(12.9,20.0,.010,0),(19,21.0,.010,0),(38,21.0,.010,0))
 for j in range(3):
  n='street_ring'+str(j);t=6.76+j*.075;props[n]={'transform':[[0,0,0,0,0,0,0,.05],[t,0,0,0,0,0,0,.05],[t+.26,0,0,0,0,0,0,.46],[t+.62,0,0,0,0,0,0,.92],[t+1.00,0,0,0,0,0,0,1.11]],'visible':[[0,0],[t,0],[t+.002,1],[t+.95,1],[t+1,0],[38,0]]}
 props['street_red_echo']={'visible':[[0,0],[5.3,0],[5.48,1],[7,1],[7.28,0],[7.73,1],[8.46,0],[12.68,0],[13.2,1],[17.31,1],[17.60,0],[38,0]]}
 props['street_prints']={'visible':[[0,1],[38,1]]}
 lenses=load(root/'tests/client/authoring/e02_s02_cameras.json')['tracks'];chapter={'schema':1,'shots':{}};out={}
 for i,(start,end,role) in enumerate(((0,19,'denis'),(0,19,'vera'),(19,38,'denis'),(19,38,'vera')),3):
  sid='E02.S02.P%02d'%i;path=visual+'clips/ce02s02p%02d.json'%i;seat=role[0];cast=[{'role':n,'model':visual+MODELS[n]+'.glb'} for n in actors]
  chapter['shots'][sid]={'set':'courtyard','setup':'measured','model':visual+'set06.glb','dressing':{'model':visual+'e02_street_'+seat+'.glb'},'cast':cast,'clip':path}
  own={n:v for n,v in props.items() if not (role=='denis' and n in ('street_red_echo','street_prints'))}
  out[path]={'version':1,'baked':True,'clock':'shot','duration':19,'camera':lenses[sid]['camera'],'actors':window(actors,start,end),'props':window(own,start,end)}
  if start==0:block_approach(out[path])
  direct_free_arms(path,out[path])
 # Continue the initial pose in the two existing clips; no new entry or overwrite
 # in the old art/catalog.json. The attachment point is present even when off-camera.
 for n in (1,2):
  path=visual+'clips/ce02s02p%02d.json'%n;old=load(root/path);old['props']['fallen']={'transform':[[0,*props['fallen']['transform'][0][1:]],[16,*props['fallen']['transform'][0][1:]]]};out[path]=old
 return chapter,out
if __name__=='__main__':
 unit,reels=make()
 for name,x in reels.items():write(ROOT/name,x)
 write(ROOT/'art/units/E02.json',unit,True)
 print('4 new stage views; 2 incoming board poses preserved; 38 s shared action')
