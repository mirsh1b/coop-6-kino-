"""E10.S02, existing C grants, 0–14 s. Same room and two distinct witnesses.
The paper really accumulates the signer's ink. The dry parcel stays put.
This generator never writes existing common room or character models.
"""
from pathlib import Path
from math import sin, pi
from e02_street_reels import load,write,rig,tr
from e04_balance import bake
from e04_reels import at
from e06_relief_transfer import prop_start
from e10_reinforced import make_actor,lock
from e10_competition_hall import tools,V,ROOT
from e07_key_return import combine_static
from merge_unit import write as merge
# The signed leaf lies on the north table; the parcel remains on the south intake desk.
PAPER=(.17,4.18,.905); Z=.9094
INK=[(.128,4.17),(.134,4.192),(.15,4.194),(.137,4.188),(.141,4.165),(.149,4.178),(.154,4.165),(.164,4.18),(.17,4.167),(.188,4.175),(.203,4.176)]
STROKE=[(3.90+.235*i,*p,Z) for i,p in enumerate(INK)]
PEN=[(0,.27,4.10,1.095),(2.2,.226,4.12,1.06),(3.36,.137,4.17,.943),*STROKE,(6.95,.234,4.208,.953),(8.2,.263,4.212,.917),(9.05,.271,4.223,.914),(14,.271,4.223,.914)]
BOX=[(0,2.02,1.55,.907),(7.7,2.02,1.55,.907),(8.15,2.02,1.55,.907),(8.73,2.02,1.57,1.005),(9.3,2.05,1.62,1.034),(10.4,2.11,1.83,1.035),(11.3,2.22,2.06,1.04),(12.48,2.33,2.31,1.035),(14,2.49,2.49,1.025)]
TRACKS={
 'marina':[(1.1,-3.47,3.0,75),(2.5,-2.36,2.83,82),(4.1,-1.00,2.76,82),(5.59,.18,2.50,76),(6.85,1.33,2.28,62),(7.75,2.02,1.995,0),(8.68,2.02,1.995,0),(9.3,2.05,2.045,-3),(10.4,2.11,2.255,0),(11.3,2.22,2.485,0),(12.48,2.33,2.735,0),(14,2.49,2.915,0)],
 'major':[(1.12,-.28,3.49,-36),(2.9,-.60,3.72,77),(4.6,-.63,3.89,90),(7.13,-.65,3.96,110),(9.8,-.52,4.02,106),(12.19,-.57,3.99,124),(14,-.67,4.11,145)],
 'denis':[(1.35,1.88,2.83,-55),(3.12,1.07,3.26,-64),(4.85,.89,3.45,-49),(6.83,.88,3.48,-55),(9.32,1.15,3.54,10),(11.72,1.43,3.65,86),(14,1.48,3.73,154)],
 'vera':[(1.2,-1.42,1.98,-90),(3.0,-1.32,1.91,-14),(5.4,-.79,1.99,88),(7.68,-.10,2.09,85),(9.65,.03,2.35,102),(11.42,-.50,3.01,-142),(14,-1.13,3.69,157)]}
CAMS=[[(1.3,1.73,3.10,1.71,.19,4.00,1.26,36),(2.86,1.07,3.43,1.49,.18,4.17,.99,35),(3.78,.74,3.78,1.33,.16,4.18,.934,30),(6.5,.695,3.82,1.30,.16,4.18,.93,29),(7.34,.83,3.76,1.38,.26,4.13,1.10,33),(9.7,1.53,3.50,1.59,2.08,1.83,1.10,37),(11.7,1.65,3.62,1.61,2.29,2.30,1.24,39),(14,3.02,3.84,1.82,.06,6.409,2.16,35)],
 [(1.31,-.82,2.41,1.67,-3.35,3.01,1.36,36),(3.16,-.63,1.57,1.62,-1.82,2.82,1.29,38),(5.17,-.41,1.24,1.55,.08,2.57,1.37,40),(7.02,.52,1.22,1.45,1.61,2.15,1.20,39),(8.11,.84,.97,1.38,2.02,1.56,1.108,35),(9.64,.95,.98,1.42,2.07,1.78,1.23,36),(11.16,.85,1.24,1.51,2.21,2.05,1.23,37),(12.44,-.01,2.41,1.64,2.34,2.39,1.28,39),(14,-1.10,3.75,1.55,.06,6.409,2.16,37)]]
def make_dressing(out,base):
 m=tools();m.mat('crew_indigo','253753',.8,.02);m.mat('crew_pen_shell','405660',.39,.38)
 m.tube('crew_pen','crew_indigo',(0,0,0),(.007,-.009,.028),.0008,9,r2=.0032)
 m.tube('crew_pen','crew_pen_shell',(.007,-.009,.028),(.026,-.036,.117),.0042,11)
 m.tube('crew_pen','zinc',(.017,-.024,.084),(.021,-.031,.109),.0014,7)
 for i,(a,b) in enumerate(zip(INK,INK[1:])):m.tube('crew_ink_'+str(i),'crew_indigo',(a[0],a[1],Z-.0003),(b[0],b[1],Z-.0003),.0012,7)
 m.emit(out);combine_static(out,base)
def animate_rain(base,pre):
 # The old one-frame end transforms would leave beads hanging mid-air for the full shot.
 for n,p in pre['props'].items():
  if n.startswith('contest_rain_drop'):
   i=int(n[-1]);knots=[];vis=[];t=-(i*.21)%1.21-1.21;x,y=p['transform'][-1][1:3]
   while t<15:
    for dt,z,on in [(0,2.515,1),(.26,2.16,1),(.50,.951,1),(.52,.945,0),(1.205,.945,0)]:
     knots.append((t+dt,x,y,z));vis.append((t+dt,on))
    t+=1.21
   tt=sorted({0,14}|{round(k[0],6) for k in knots if 0<k[0]<14});base[n]=tr(*[(s,*at(knots,s)) for s in tt]);base[n]['visible']=[[s,at(vis,s)[0]]for s in tt]

def create(root=ROOT,attach=False):
 root=Path(root);ep=load(root/'art/units/E10.json')['shots'];units={}
 ticks=sorted({i/8 for i in range(113)}|{k[0]for k in PEN+BOX})
 for ix,s in enumerate(('denis','vera')):
  src=ep[f'E10.S01.P{7+ix:02}'];pre=load(root/src['clip']);a={n:make_actor(o,TRACKS.get(n,[]),14,k)for k,(n,o)in enumerate(pre['actors'].items())}
  # The writer is already at the list beyond the outgoing camera, not inserted at the signing beat.
  g=rig([(0,.34,3.86,163),(1.7,.32,3.85,165),(3.3,.28,3.83,168),(6.5,.28,3.83,168),(8.72,.32,3.86,165),(11.8,.38,3.83,110),(14,.39,3.85,148)],[(0,7,-4,0),(2.3,15,3,1),(4.7,22,3,2),(6.35,19,-2,0),(9,9,10,0),(14,3,-4,0)],[(0,5,0,0),(3.5,12,1,1),(6.41,14,1,1),(9.33,5,0,0),(14,2,0,0)],[(0,-.013),(3.64,-.084),(6.46,-.085),(9,-.02),(14,0)]);bake(g,14);a['gleb']=g
  base={n:prop_start(p)for n,p in pre['props'].items()};animate_rain(base,pre)
  for n,sample in [('contest_active_box',BOX),('crew_pen',PEN)]:base[n]=tr(*[(t,*at(sample,t))for t in ticks])
  for i,q in enumerate(STROKE[1:]):base['crew_ink_'+str(i)]={'visible':[[0,0],[round(q[0]-.07,3),0],[q[0],1],[14,1]]}
  for side,dx in [('l',.207),('r',-.207)]:
   lock(a['marina'],side,[[t,x+dx,y+.085,z+.15,at([(0,0),(7.12,0),(7.76,1),(14,1)],t)[0]]for t in ticks for x,y,z in [at(BOX,t)]],[[0,.12],[7.2,.19],[8.46,.63],[14,.64]])
  lock(g,'r',[[t,x+.012,y-.016,z+.051,at([(0,1),(8.12,1),(9.18,0),(14,0)],t)[0]]for t in ticks for x,y,z in [at(PEN,t)]],[[0,.49],[3.82,.64],[6.62,.58],[9.1,.04],[14,.07]])
  lock(g,'l',[[t,.23,4.14,.919,at([(0,.12),(3.2,1),(6.62,1),(7.32,0),(14,0)],t)[0]]for t in ticks],[[0,.12],[4.4,.15],[6.6,.15],[14,.11]])
  cam=[(0,*pre['camera'][-1][1:]),*CAMS[ix]];cam=[[t,*at(cam,t)]for t in sorted(set(ticks)|{q[0]for q in cam})];cp=V+f'clips/e10_s02_crew_{s[0]}.json';dr=V+f'e10_crew_{s[0]}.glb'
  write(root/cp,dict(version=1,clock='shot',baked=True,duration=14,camera=cam,actors=a,props=base));make_dressing(root/dr,root/src['dressing']['model']);units[f'E10.S02.P0{3+ix}']={**src,'cast':[*src['cast'],{'role':'gleb','model':V+'actor11.glb'}],'clip':cp,'dressing':{'model':dr}}
 if attach:merge(root,'E10',{'schema':1,'shots':units},units)
 return units
if __name__=='__main__':
 import sys
 create(attach='--attach'in sys.argv)
