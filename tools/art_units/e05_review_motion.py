"""Common E05.S03 east-wing shots P07–10, all three choices, private lenses.
29 seconds of authored motion, not a cutscene/audio acceptance report."""
from copy import deepcopy
from math import degrees
from e05_witness_perform import ROOT,V,load,from_last,palm,obj,loc,stillprops,rows,write,merge
from e04_reels import window,at
from e04_balance import foot
from e05_review_station import WHEELS
import sys
# Seconds from global 17; pause on the rail, roll south, short glide to a stop.
CART=[(0,.30),(4.2,.30),(5.8,.18),(7.7,-.02),(10,-.27),(11.7,-.49),(13.7,-.73),(15.1,-.78),(29,-.78)]
ROOTS={
'denis':[(1.2,2.77,1.98,60),(2.65,3.24,2.04,73),(3.8,3.70,1.92,36),(5.10,3.79,1.45,3),(7.7,3.73,.86,-16),(8.8,3.69,.75,-48),(10.75,3.34,.74,-83),(12.2,2.70,.73,-66),(13.1,2.65,.17,-8),(14.30,2.62,-.51,0),(15.3,2.58,-1.16,-5),(16,2.67,-1.43,44),(17.65,3.36,-1.56,86),(19.2,3.68,-1.48,92),(21.2,3.71,-1.46,92),(22.5,3.68,-1.46,114),(24,3.72,-1.40,119),(25.45,3.90,-1.18,163),(26.75,3.91,-.57,179),(27.65,3.79,-.23,-153),(28.45,3.24,-.22,-146),(29,3.24,-.22,-146)],
'vera':[(.65,3.56,1.42,-27),(2.10,3.78,.92,6),(3.6,3.89,.38,23),(5.5,3.82,.095,82),(8.7,3.82,.09,84),(12,3.80,.095,86),(15,3.75,.11,80),(16,3.73,.11,82),(18.1,3.70,.10,82),(20.3,3.72,.095,81),(21.7,3.66,.102,71),(22.7,3.67,.16,-15),(24.0,3.52,.14,-88),(25.10,3.08,.17,-79),(26.6,2.68,.20,-38),(27.6,2.43,-.15,-29),(28.45,2.31,-.56,59),(29,2.31,-.56,59)],
'archivist':[(.72,2.66,.76,112),(1.54,2.86,.75,83),(2.60,3.13,.785,48),(3.61,3.34,.83,9),(4.20,3.35,.829,0),*[(t,3.35,y+.529,0)for t,y in CART[2:-1]],(16,3.35,-.251,0),(17.67,3.07,-.19,-71),(19.02,2.86,-.10,-55),(20.14,2.87,.28,175),(21.56,3.10,.66,132),(22.7,3.39,.83,107),(23.60,3.65,.81,-137),(24.8,3.66,.79,-137),(26.4,3.58,.72,-128),(28.45,3.61,.71,-128),(29,3.61,.71,-128)]}
END={'denis':((4,-8,0),(3,-2,0),-.01),'vera':((1,-9,-1),(2,1,1),0),'archivist':((1,8,0),(2,2,0),0)}
# A left/right hand on the physical rail, not the cargo. Heroes do not touch the private faceplate.
def cast(prev):
 ac={}
 for who,(pn,ps,pd) in END.items():
  dn=who=='denis';ve=who=='vera';sgn=1 if ve else -1
  neck=[(.70,8,sgn*10,1),(3.0,4,sgn*8,-2),(4.3,14,sgn*4,1),(6.25,8,sgn*13,0),(9.0,4,sgn*-7,-2),(11.2,11,sgn*4,1),(13.9,6,sgn*12,-1),(16,9,sgn*8,0),(17.2,2,sgn*5,1),(19.5,14 if dn or ve else 5,sgn*4,0),(21.6,8,sgn*-6,0),(23.1,6,sgn*-11,1),(25.5,5,sgn*6,-1),(27.5,3,sgn*7,0),(28.45,*pn),(29,*pn)]
  spine=[(1,4,sgn*2,-1),(3.21,6,sgn*-3,1),(4.2,16 if not(dn or ve)else 5,sgn*2,0),(10,14 if not(dn or ve)else 6,1,-1),(14.6,13 if not(dn or ve)else 5,sgn*3,0),(16,12 if not(dn or ve)else 5,1,1),(18.1,7,0,-1),(20.62,10,sgn*3,-1),(23,4,sgn*-2,1),(26,4,0,1),(28.45,*ps),(29,*ps)]
  old=prev['actors'][who];a=from_last(old,ROOTS[who],neck,spine,[(2,-.019),(4.2,-.12 if who=='archivist'else -.012),(10,-.12 if who=='archivist'else -.015),(14.6,-.12 if who=='archivist'else -.018),(15.5,-.102 if who=='archivist'else -.018),(17.8,-.012),(19.6,-.025),(22.8,-.007),(28.45,pd),(29,pd)],29)
  # Transfer settles in the independently measured next-scene plant, one foot at a time.
  for side,st in [('r',28.43),('l',28.70)]:
   track=a['feet'][side];target=tuple(round(q,5)for q in foot(ROOTS[who][-1][1:],side));was=at(track,st);track[:]=[q for q in track if q[0]<st];track.append([st,*was])
   if max(abs(x-y)for x,y in zip(was,target))>.004:track.append([round(st+.12,2),(was[0]+target[0])/2,(was[1]+target[1])/2,.099])
   track.extend([[round(st+.245,3),*target],[29,*target]])
  ac[who]=a
 a=ac['archivist'];o=prev['actors']['archivist']
 for side,x,dx in [('l',3.55,.18),('r',3.15,-.18)]:
  seq=[(.90,2.75+dx,.70,1.01,0),(2.7,3.19+dx,.72,1.045,.24),(3.52,x,.632,1.007,.82),*[(t,x,y+.265,.978,1)for t,y in CART if 4.2<=t<=15.1],(15.7,x,-.515,.978,1),(16.4,x,-.49,1.004,.69),(17.30,x,-.34,1.04,.20),(18.5,3.43,-.01,1.04,0),(29,3.56,.60,1.02,0)]
  palm(a,o,side,(x,.63,1.01),seq,[(2.4,.15),(4.2,.61),(15.7,.61),(16.66,.21),(19.0,.12),(29,.12)])
 for who,side,seq in [('denis','r',[(.55,2.44,1.79,1.01,0),(16,2.50,-1.44,1.03,0),(17.80,3.68,-1.62,1.13,.31),(19.28,3.94,-1.49,1.221,.90),(20.08,3.97,-1.47,1.23,.94),(21.0,3.95,-1.50,1.21,.80),(22.30,3.73,-1.61,1.09,.24),(23.0,3.62,-1.60,1.04,0),(29,3.028,-.31,1,0)]),('vera','l',[(.5,3.49,1.32,1,0),(3.5,3.85,.30,1.03,.15),(5.62,3.974,.16,1.181,.87),(7.0,3.951,.175,1.205,.83),(8.8,3.889,.231,1.11,.36),(10.1,3.83,.24,1.04,0),(16.0,3.82,.25,1.04,0),(17.85,3.94,.18,1.19,.88),(19.24,3.973,.145,1.209,.95),(20.32,3.940,.184,1.179,.75),(21.70,3.85,.22,1.085,.25),(22.40,3.77,.25,1.01,0),(29,2.44,-.50,.95,0)])]:
  palm(ac[who],prev['actors'][who],side,tuple(seq[0][1:4]),seq,[(1,.15),(6,.25),(14,.14),(19.18,.27),(22,.15),(29,.13 if who=='denis'else .11)])
 return ac
# P09 holds the role-specific waveform insert unchanged. Its second camera move
# pulls back across the exit path, keeping both people separate after the reading.
CAM={
7:[(0,3.55,1.82,1.56,2.95,1.56,1.42,49),(1.7,3.51,1.32,1.55,2.96,.79,1.40,46),(3.7,3.0,-.24,1.24,3.34,.63,1.04,47),(5.1,2.61,-.35,1.12,3.42,.40,1.01,42),(8,2.57,-.80,1.13,3.37,.13,1.00,46),(10.8,2.76,-1.09,1.20,3.32,-.07,1.17,44),(12.2,3.62,-1.25,1.48,3.974,-.68,1.34,44),(13.5,3.55,-1.10,1.46,4.007,-.69,1.35,37),(14.3,3.63,-1.19,1.45,4.03,-1.28,1.27,43),(16,3.56,-1.49,1.37,4.054,-1.40,1.263,35)],
8:[(0,3.02,1.67,1.49,3.54,1.37,1.53,43),(1.7,3.18,1.24,1.55,3.74,.90,1.48,46),(3.85,3.53,.85,1.51,4.02,.08,1.28,41),(5.47,3.86,.54,1.42,4.06,.08,1.25,36),(7.60,3.86,.54,1.42,4.054,.097,1.24,31),(9.15,3.86,.58,1.42,4.051,.105,1.25,35),(11.50,3.08,-1.16,1.33,3.42,-.19,1.12,51),(13.1,2.68,-1.23,1.21,3.35,-.56,.97,45),(14.8,2.67,-1.39,1.11,3.37,-.69,.99,43),(16,2.73,-1.48,1.18,3.35,-.70,1.03,46)],
9:[(0,3.14,-1.92,1.48,3.93,-1.42,1.31,45),(1.45,3.84,-1.91,1.42,4.05,-1.4,1.263,38),(2.4,3.87,-1.91,1.41,4.056,-1.395,1.263,34),(4.55,3.87,-1.91,1.41,4.057,-1.4,1.26,32),(5.85,3.87,-1.94,1.41,4.052,-1.4,1.27,37),(6.34,3.41,-2.32,1.53,3.88,-1.26,1.31,37),(7.02,2.13,-2.46,1.66,3.66,-0.94,1.29,32),(7.75,1.8,-2.56,1.7,3.59,-0.84,1.29,31),(8.52,1.78,-2.5,1.72,3.52,-0.65,1.27,30),(9.41,1.83,-2.45,1.72,3.51,-0.47,1.26,29),(10.6,1.83,-2.38,1.71,3.42,-0.27,1.27,30),(11.58,1.81,-2.42,1.71,3.2,-0.26,1.27,31),(12.45,1.79,-2.51,1.72,2.96,-0.24,1.27,32),(13,1.8,-2.54,1.72,2.88,-0.23,1.28,32)],
10:[(0,3.43,-.36,1.48,4.052,.07,1.263,39),(1.90,3.57,-.25,1.36,4.058,.084,1.26,34),(3.54,3.58,-.26,1.37,4.057,.08,1.263,31),(5.70,3.59,-.30,1.38,4.056,.08,1.263,35),(6.74,3.30,-.46,1.48,3.73,.13,1.46,42),(7.65,3.18,-.66,1.53,3.57,.28,1.44,47),(9.5,2.92,-.55,1.51,3.0,.32,1.40,47),(11.5,2.25,-.98,1.44,2.48,-.17,1.41,49),(13,1.72,-1.30,1.46,2.43,-.48,1.42,49)]}
def make(root=ROOT):
 prev=load(root/(V+'clips/e05_witness_p01_r1.json'));ac=cast(prev);past=stillprops(prev['props']);keep={k:v for k,v in past.items()if not k.startswith('witness_')or k in ('witness_bench','witness_drawer','witness_radio','witness_wet','witness_pen')}
 # No overpaint from a prior private choice is disclosed once routes reconverge.
 for n,off,rot in [('review_trolley',(3.35,0,0),False),('review_blue_case',(3.26,0,.872),False),('review_blue_lid',(3.26,.120,.980),False)]+[(k,(3.35+x,y,z),True)for k,(x,y,z)in WHEELS.items()]:
  keep[n]=obj([(t,*loc((off[0],y+off[1],off[2]),(round(degrees((.30-y)/.084),6)if rot else 0,0,0)))for t,y in CART])
 for q in ('review_console_d','review_console_v','review_headset_d','review_headset_v','review_speaker'):keep[q]={'visible':[[0,1]]}
 base=load(root/'art/units/E05.json')['shots']['E05.S03.P01'];ctl={'schema':1,'shots':{}};clips={}
 for n,who,phase,st,en in [(7,'d','cart',0,16),(8,'v','cart',0,16),(9,'d','help',16,29),(10,'v','help',16,29)]:
  props=deepcopy(keep);props['review_monitor_'+who]={'visible':[[0,1]]}
  if n==8:props['review_rec_lamp']={'visible':[[0,0],[4.32,1],[4.85,0],[5.3,1],[8.94,1],[8.95,0],[9.2,1],[14.68,0]]}
  sid='E05.S03.P%02d'%n;path=V+'clips/e05_review_p%02d.json'%n
  ctl['shots'][sid]={**{k:deepcopy(base[k])for k in('set','setup','model','cast')},'clip':path,'dressing':{'model':V+'e05_review_'+phase+'_'+who+'.glb'}}
  clips[path]={'version':1,'clock':'shot','duration':en-st,'camera':rows(*CAM[n]),'actors':window(ac,st,en),'props':window(props,st,en)}
 return ctl,clips
def emit(root=ROOT,attach=False):
 c,cs=make(root)
 for p,x in cs.items():write(root/p,x)
 write(root/'tools/art_units/e05_review_motion_map.json',c)
 if attach:merge(root,'E05',c,c['shots'])
if __name__=='__main__':emit(attach='--attach'in sys.argv)
