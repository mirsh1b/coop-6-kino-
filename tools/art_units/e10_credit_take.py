"""E10.S08 paired seven-second detail montages. The signed personal text remains in the host's card, never baked into the scene."""
from pathlib import Path
import math
from e02_street_reels import MODELS,rig,hand,tr,write as dump
from e04_balance import bake
from e10_credit_set import ROOT,V,FOLDER,RADIO,DIAL,BOX,HOUR,COOK
from merge_unit import write as merge
DUR=28
TURN=[(0,-77),(1.2,-73),(2.32,-49),(3.25,-22),(4.36,-7),(4.94,0),(28,0)]
DIALS=[(0,7),(9.42,7),(9.9,37),(10.6,72),(11.20,100),(12.48,100),(28,100)]
PACK=[(0,*BOX),(14.6,*BOX),(16.4,*BOX),(17.12,-.740,.857,.963),(18.3,-.699,.870,.963),(19.2,-.606,.877,.963),(28,-.606,.877,.963)]
FOLD_PIVOT=(FOLDER[0]-.214,FOLDER[1],1.008)
def rnd(vec):return [round(float(x),6) for x in vec]
def f(seq,t,lin=False):
 for a,b in zip(seq,seq[1:]):
  if t<=b[0]+1e-8:
   u=max(0,(t-a[0])/(b[0]-a[0]));q=u if lin else u*u*(3-2*u);return [x+(y-x)*q for x,y in zip(a[1:],b[1:])]
 return seq[-1][1:]
def score():
 t=sorted({i/6 for i in range(169)}|{q[0] for q in TURN+DIALS+PACK}|{.8,1.3,1.53,4.0,5.25,8.35,8.85,9.3,11.3,11.6,12.4,14.9,16.40,19.65,20.13,22.17,26.80})
 a=rig([(0,-.55,1.345,2),(1.17,-.55,1.345,2),(3.18,-.46,1.323,5),(5.4,-.45,1.322,12),(7.2,-.18,1.39,78),(8.64,.52,1.336,7),(9.65,.69,1.245,4),(12.08,.69,1.245,4),(13.8,.46,1.345,-66),(15.5,-.35,1.39,-82),(16.8,-.52,1.30,-12),(19.09,-.509,1.31,7),(20.87,-.313,1.376,67),(22.54,-.281,1.58,168),(24.65,-.48,1.65,-80),(28,-.48,1.65,-78)],
 [(0,14,-4,0),(2.37,22,4,0),(4.02,25,5,0),(5.55,9,-2,0),(7.2,2,-14,0),(8.83,11,7,0),(10.1,23,2,0),(12.41,23,-4,0),(14.2,5,2,0),(16.5,20,1,0),(19.4,18,4,0),(21.89,6,-3,0),(25.9,4,-12,0),(28,3,7,0)],
 [(0,2,0,0),(1.3,8,-1,0),(3.1,18,-2,.8),(4.3,21,0,1.5),(5.6,6,0,0),(7.8,2,0,0),(9.35,12,-2,0),(10.1,15,-1,0),(12.2,9,0,0),(14.8,2,0,0),(16.58,22,0,-1),(19.23,17,0,0),(21.4,3,-4,0),(26.42,0,0,0),(28,0,-1,0)],
 [(0,0),(1.05,-.049),(2.75,-.124),(4.42,-.139),(5.63,-.077),(7.11,0),(9.41,-.083),(10.6,-.105),(12.1,-.068),(14.18,0),(16.21,-.104),(19.29,-.093),(20.6,0),(28,0)])
 bake(a,DUR)
 p={};rows=[];box=[];radio=[];glow=[];dark=[];fold=[];dial=[];mk=[];left=[];right=[]
 for u in t:
  amp=f(TURN,u)[0];r=-amp*math.pi/180;x,y,z=FOLD_PIVOT
  fold.append((u,x,y,z,0,amp,0));box.append((u,*f(PACK,u),0,0,180))
  n=f(DIALS,u)[0];dial.append((u,*DIAL,0,0,n));radio.append((u,*RADIO,0,0,180))
  wt=f([(0,0),(.72,.18),(1.28,1),(4.9,1),(5.55,.25),(5.98,0),(14.9,0),(16.15,.84),(16.44,1),(19.37,1),(20.11,0),(28,0)],u)[0]
  if u<8:pt=(x+.321*math.cos(r),y+.104,z+.321*math.sin(r)+.018)
  else:
   xx,yy,zz=f(PACK,u);pt=(xx,yy+.213,zz+.145)
  right.append((u,*pt,wt))
  xx,yy,zz=DIAL;wt=f([(0,0),(8.35,0),(9.05,.32),(9.41,1),(11.64,1),(12.22,.55),(12.78,0),(28,0)],u)[0]
  th=math.radians(n);left.append((u,xx+.017*math.cos(th),yy+.017*math.sin(th),zz+.034,wt))
  active=int(u<10.02)
  glow.append([u,active]);dark.append([u,1-active])
  # Clock real one-second cadence, independent of client wall time.
  sec=int(u+4);mk.append((u,HOUR[0],HOUR[1]-.024,HOUR[2],0,-6*sec,0))
 for k,v in [('credit_box',box),('credit_folder',fold),('credit_radio',radio),('credit_dial',dial),('credit_second',mk)]:p[k]=tr(*[rnd(q) for q in v])
 p['credit_folder_base']=tr((0,*FOLDER),(28,*FOLDER))
 pl=(RADIO[0]+.043,RADIO[1]+.101,RADIO[2]+.111)
 for n,g in [('credit_channel',glow),('credit_dark',dark)]:
  p[n]={'transform':[[0,*pl,0,0,0,1],[28,*pl,0,0,0,1]],'visible':g}
 slip=[(0,.676,.548,.969,0,0,-7),(20.4,.676,.548,.969,0,0,-7),(22.18,.681,.553,.972,2,0,-7),(24.53,.688,.557,.974,-6,2,-4),(26.80,.690,.559,.970,1,0,-5),(28,.693,.560,.969,0,0,-5)]
 p['credit_slip']=tr(*slip)
 for n,h in [('r',right),('l',left)]:
  hand(a,n,[rnd(q) for q in h],[[0,.20],[1.3,.57],[5.3,.26],[9.2,.19],[10.5,.40],[12.32,.21],[16.4,.63],[19.40,.61],[20.3,0],[28,0]])
  a['hands'][n]['pad']='palm_locked'
 return {'lida':a},p
def cut_track(x,lo,hi,linear=False):
 t=sorted({lo,hi}|{q[0] for q in x if lo<q[0]<hi})
 return [rnd([y-lo,*f(x,y,linear)]) for y in t]
def trim(o,lo,hi):
 if isinstance(o,list) and o and isinstance(o[0],list) and isinstance(o[0][0],(int,float)):return cut_track(o,lo,hi)
 if isinstance(o,dict):return {k:trim(v,lo,hi) for k,v in o.items()}
 return o
def lens(side,j):
 d=side=='denis'
 eyes=[([(-1.28,-.09,1.44),(-1.14,-.051,1.39),(-1.12,-.033,1.42)],[(1.36,-.17,1.489),(1.28,-.095,1.42),(1.30,-.031,1.43)]),
   ([(-.21,-.23,1.45),(-.20,-.16,1.43),(-.16,-.108,1.43)],[(1.75,.22,1.47),(1.69,.303,1.44),(1.63,.367,1.43)]),
   ([(-1.62,-.13,1.50),(-1.58,-.06,1.469),(-1.54,-.08,1.48)],[(.788,-.37,1.61),(.767,-.31,1.548),(.715,-.27,1.533)]),
   ([(-.392,-.422,1.40),(-.33,-.377,1.39),(-.26,-.341,1.38)],[(1.673,.044,1.389),(1.607,.062,1.355),(1.565,.082,1.333)])]
 focus=[([(-.41,.84,1.235),(-.397,.88,1.16),(-.426,.841,1.019)],40),
        ([(.708,.899,1.082),(.74,.855,1.14),(.718,.894,1.102)],43),
        ([(-.754,.841,1.104),(-.72,.87,1.082),(-.62,.874,1.106)],36),
        ([(.693,.690,1.00),(.696,.689,1.01),(.701,.687,1.008)],53)]
 pos=eyes[j][0 if d else 1];centers,l=focus[j]
 ce=[(0,*pos[0]),(3.14,*pos[1]),(7,*pos[2])];cf=[(0,*centers[0]),(3.14,*centers[1]),(7,*centers[2])]
 out=[]
 for i in range(29):
  t=i/4;x,y,z=f(ce,t);a,b,c=f(cf,t);dx=a-x;dy=b-y;r=math.hypot(dx,dy);right=(dy/r,-dx/r);pad=math.dist((a,b,c),(x,y,z))*18/l*.52
  out.append(rnd([t,x,y,z,a-right[0]*pad,b-right[1]*pad,c,l]))
 return out
def create(root=ROOT):
 root=Path(root);a,p=score();parts={}
 for j in range(4):
  aa,pp=trim(a,j*7,j*7+7),trim(p,j*7,j*7+7)
  for n,s in enumerate(('denis','vera')):
   i=j*2+n+1;path=V+f'clips/e10_credit_p{i:02}.json'
   p0={**pp,'credit_own_memory':tr((0,*COOK[s],0,0,(0 if s=='denis' else 26)),(7,*COOK[s],0,0,(0 if s=='denis' else 26)))}
   dump(root/path,dict(version=1,clock='shot',baked=True,duration=7,camera=lens(s,j),actors=aa,props=p0));parts[f'E10.S08.P{i:02}']=dict(set='reading_hall',setup='measured',model=V+'e10_credit_archive.glb',dressing={'model':V+'e10_credit_'+s+'.glb'},cast=[{'role':'lida','model':V+MODELS['lida']+'.glb'}],clip=path)
 merge(root,'E10',{'schema':1,'shots':parts},parts)
if __name__=='__main__':
 import sys
 create(*sys.argv[1:])
