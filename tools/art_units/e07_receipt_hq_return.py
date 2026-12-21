"""E07.S04 final 14s: two on-duty substitute cameras, one uncut physical return.
Spare recorders leave the transport tray and go into separate real charging
slots. A worn camera never records itself being removed. No absent lead appears.
"""
from pathlib import Path
from math import hypot,sin,cos,pi
import sys
from e02_street_reels import ROOT,MODELS,rig,hand,tr,write
from e03_court_model import Model
from e04_balance import bake
from e06_relief_square import palettes
from e07_civic_take import curve,rn
from merge_unit import write as merge
V='assets/visual/';D=14
X={'timur':-2.95,'asya':-2.22};Y=3.10;Z=1.09
def kit(p):
 m=palettes(Model());n='return_dock_frame'
 def b(mat,pos,sz):m.box(n,mat,pos,sz)
 def tube(mat,a,c,r):m.tube(n,mat,a,c,r,10)
 # Narrow return bench, tray lips, inset charging pockets with clear space
 # above each device and separate amber/green practical LED surface.
 b('enamel',(-2.60,3.105,1.008),(1.59,.66,.09));b('oak',(-2.60,3.10,1.065),(1.58,.65,.028))
 for x in [-3.32,-1.89]:
  for y in [2.83,3.36]:
   tube('rail',(x,y,.04),(x,y,.98),.021);b('rubber',(x,y,.025),(.074,.073,.04))
 tube('rail',(-3.31,3.36,.42),(-1.89,3.36,.42),.016)
 b('cloth',(-2.60,2.96,1.086),(1.36,.22,.011));b('black',(-2.60,3.174,1.090),(1.37,.19,.021))
 for i,r in enumerate(['timur','asya']):
  x=X[r];b('rail',(x,3.174,1.103),(.11,.09,.013))
  for sg in (-1,1):
   b('rubber',(x+sg*.057,3.179,1.13),(.017,.108,.073));b('sill',(x+sg*.041,3.223,1.107),(.008,.018,.012))
  b('black',(x,3.229,1.138),(.109,.015,.083));b('paper',(x+.085,3.114,1.103),(.059,.045,.002))
  for j in range(i+1):b('enamel',(x+.078+j*.012,3.114,1.105),(.004,.033,.002))
  led='return_led_'+r;m.box(led,'skinblue',(x+.09,3.184,1.107),(.022,.016,.005))
  # A separate, nonfunctional movie prop without trademarks or identifying text.
  unit='return_rec_'+r;m.box(unit,'rubber',(0,0,0),(.080,.041,.105));m.box(unit,'black',(0,-.024,.005),(.067,.009,.087))
  m.tube(unit,'steel',(0,-.025,.024),(0,-.031,.024),.014,18);m.tube(unit,'glass',(0,-.032,.024),(0,-.033,.024),.010,16)
  m.box(unit,'cloth',(0,.023,.005),(.042,.012,.073));m.box(unit,'sill',(.027,-.03,-.032),(.011,.005,.008))
  for j in range(3+i):m.tube(unit,'sill',(-.027+j*.007,-.029,-.021+j*.004),(-.009+j*.007,-.029,-.015+j*.004),.0008,6)
 # Backstop with cable clips and two spare coils, never a blank featureless wall.
 b('rail',(-2.58,3.47,1.34),(1.60,.045,.49));b('enamel',(-2.58,3.435,1.37),(1.49,.018,.382))
 for i in range(12):
  for j in range(3):b('black',(-3.21+i*.113,3.423,1.246+j*.083),(.036,.008,.015))
 for j,x in enumerate([-3.12,-2.06]):
  for i in range(18):
   a=2*pi*i/18;d=2*pi*(i+1)/18;tube('rubber',(x+.073*cos(a),3.397,1.387+.092*sin(a)),(x+.073*cos(d),3.397,1.387+.092*sin(d)),.006)
  tube('black',(x-.016,3.397,1.28),(x-.03,3.34,1.15),.005)
 m.emit(p)
def keyset(r):
 # The centre of each recorder's rubber body is just above the cloth or dock
 # floor; the palm supports its near side, not a point underneath the table.
 x=X[r];offset=0 if r=='timur' else 4.25
 pts=[(0,x,2.950,1.145),(2.,x,2.950,1.145),(2.48,x,2.98,1.246),(3.34,x+.016,3.02,1.337),(4.23,x+.007,3.142,1.308),(4.99,x,3.171,1.244),(5.60,x,3.172,1.164),(6.09,x,3.172,1.164)]
 if offset:pts=[pts[0],*[(t+offset,x,y,z) for t,x,y,z in pts[1:]]]
 return [*pts,(D,*pts[-1][1:])]
def build():
 actors={};props={};paths={'timur':[(0,-3.18,2.40,-153),(1.12,-3.12,2.56,-153),(1.82,-3.11,2.64,-158),(5.8,-3.11,2.64,-158),(7.84,-3.22,2.63,-159),(10.1,-3.23,2.65,-157),(12.3,-3.18,2.57,-148),(14,-3.10,2.55,-132)],
 'asya':[(0,-2.07,2.39,150),(2.45,-2.04,2.50,151),(5.6,-2.06,2.60,156),(6.15,-2.07,2.64,158),(10.10,-2.07,2.64,158),(11.83,-2.06,2.64,158),(13.1,-2.0,2.53,145),(14,-1.99,2.49,136)]}
 for r in paths:
  timeline=keyset(r);delta=0 if r=='timur' else 4.25;side='r' if r=='timur' else 'l'
  x=X[r];a=rig(paths[r],[(0,7,5,0),(1.2+delta,15,-5,-1),(3.37+delta,17,-2,1),(5.35+delta,13,7,0),(7+delta,6,9,1),(14,3,-7,0)],[(0,3,-1,0),(1.8+delta,10,1,1),(4.93+delta,11,0,1),(6.8+delta,3,1,0),(14,2,-1,0)])
  # Slight pelvis drop accompanies the reach to an actual supported shelf.
  a['drop']=[[0,0],[1.77+delta,-.058],[4.98+delta,-.064],[6.76+delta,0],[14,0]]
  bake(a,D);reach=[(0,0),(1.65+delta,1),(5.65+delta,1),(6.50+delta,0),(14,0)]
  times=sorted({i/8 for i in range(113)}|{p[0] for p in timeline+reach})
  grip=[[0,.10],[1.66+delta,.38],[2.+delta,.75],[5.55+delta,.73],[5.93+delta,.29],[6.5+delta,.12],[14,.12]]
  hand(a,side,[rn([t,*[v+s for v,s in zip(curve(timeline,t),[.012 if r=='timur' else -.012,-.034,.006])],curve(reach,t)[0]]) for t in times],grip);a['hands'][side]['pad']='palm_locked';actors[r]=a
  props['return_rec_'+r]=tr(*[(t,x,y,z,0,0,0) for t,x,y,z in timeline]);t0=5.61+delta;props['return_led_'+r]={'visible':[[0,0],[t0,0],[t0+.016,1],[D,1]]}
 return actors,props,paths
def lens(r,paths):
 a=keyset('timur');b=keyset('asya');own=paths[r];aim=[]
 for t,p,l in [(0,'a',27),(1.68,'a',36),(3.30,'a',36),(5.57,'a',38),(6.72,'b',27),(7.65,'b',32),(9.40,'b',33),(10.0,'b',37),(11.4,'score',30),(12.65,'both',27),(14,'room',25)]:
  if p in ['a','b']:x,y,z=curve(a if p=='a' else b,t)
  elif p=='score':x,y,z=(X['asya']+.085,3.174,1.109) if r=='asya' else (X['timur']+.085,3.174,1.109)
  elif p=='both':x,y,z=-2.56,3.166,1.17
  else:x,y,z=((-2.00,2.54,1.51) if r=='timur' else (-3.10,2.57,1.52))
  aim.append((t,x,y,z,l))
 out=[]
 for t in sorted({i/8 for i in range(113)}|{p[0] for p in aim}|{p[0] for p in own}):
  px,py,_=curve(own,t);x,y,z,l=curve(aim,t);dx=x-px;dy=y-py;d=hypot(dx,dy);relief=.301 if r=='timur' else .285
  eye=(1.552 if r=='timur' else 1.518)+.003*sin(t*2.7)-.033*max(0,sin(pi*t/13))
  out.append(rn([t,px+relief*dx/d,py+relief*dy/d,eye,x,y,z,l]))
 return out
def create(root=ROOT):
 root=Path(root);a,p,paths=build();f=V+'e07_return_charger.glb';(root/f).parent.mkdir(exist_ok=True,parents=True);kit(root/f);d={}
 for n,r in [(7,'timur'),(8,'asya')]:
  k=f'E07.S04.P0{n}.HQ';s=V+f'clips/e07_receipt_hq0{n}.json'
  write(root/s,dict(version=1,clock='shot',baked=True,duration=D,camera=lens(r,paths),actors=a,props=p));d[k]=dict(set='e07_garage',setup='measured',model=V+'e07_garage.glb',dressing={'model':f},cast=[{'role':who,'model':V+MODELS[who]+'.glb'} for who in a],clip=s)
 merge(root,'E07',{'schema':1,'shots':d},d)
if __name__=='__main__':create(*sys.argv[1:])
