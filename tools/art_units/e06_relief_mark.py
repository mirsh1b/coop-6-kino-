"""E06.S02.B1: the existing 18–40s shelter beat, two independent body cameras.
Keep the hard cut continuous down to both previous footprints, all carried items,
the settled chair, and the still rotating marks on the other (folded) platform.
"""
from pathlib import Path
from math import hypot, sin, pi, degrees
from e02_street_reels import load, write, hand, rig
from e04_balance import vector, bake
from e04_reels import at
from e06_relief_transfer import along, angle, end, prop_start
from e06_relief_square import ROOT, V, drizzle
from merge_unit import write as merge

D=22
ROLL=[[0,0],[10,0],[11.3,.07],[13.2,.27],[15.2,.51],[16.65,.61],[22,.61]]
MOVES={
 'anton':[(.65,.74,3.83,134),(2.6,1.22,3.86,91),(3.75,1.32,3.62,8),(5.15,1.31,3.14,-4),(6.35,1.18,2.77,-57),(7.7,.76,2.68,-113),(9.05,.72,2.65,-177),(10,.72,2.65,-180),(11.3,.72,2.72,-180),(13.2,.72,2.92,-180),(15.2,.72,3.16,-180),(16.65,.72,3.26,-180),(22,.72,3.26,-180)],
 'porterb':[(1.45,1.52,3.20,74),(3.0,1.84,3.2,76),(5,1.92,3.09,33),(15,1.92,3.09,-78),(22,1.98,3.12,-80)],
 'timur':[(3.6,.68,5.08,115),(6,.66,5.13,90),(12,.68,5.15,115),(17,.70,5.10,130),(22,.70,5.10,112)],
 'denis':[(2.4,1.30,4.52,112),(5,1.01,4.67,153),(9,.59,4.57,165),(12,.13,4.65,128),(16,-.16,4.73,114),(19,-.22,4.81,122),(22,-.22,4.81,125)],
 'vera':[(2.6,2.68,4.54,140),(5.4,2.53,4.31,120),(8.2,2.42,4.16,135),(14.6,2.30,4.28,122),(18.7,2.24,4.43,112),(22,2.24,4.43,113)],
 'major':[(5,-1.23,1.48,145),(12,-1.37,1.93,146),(22,-1.39,2.03,143)],
 'adulta':[(4,2.92,6.70,-129),(13,2.80,6.67,-112),(22,2.75,6.66,-103)],
 'porterc':[(4,1.53,5.45,101),(9,1.83,5.38,91),(15,2.14,5.27,93),(22,2.19,5.24,106)],
 'porterd':[(5,1.24,6.05,131),(12,1.58,6.35,122),(18,1.95,6.42,81),(22,2.03,6.43,84)],
}
def framed(previous,tag,root):
 focus={
 'd':[(0,.74,3.69,.67,25),(2.45,1.27,3.82,1.30,25),(5.4,1.30,3.08,.87,25),(8.55,.724,3.208,.347,27),(10,.735,3.20,.35,27),(12.3,.722,3.34,.36,28),(14.6,.81,3.48,.63,26),(16.8,.87,3.63,.843,26),(18.9,.72,3.25,1.38,25),(22,.80,3.49,1.05,26)],
 'v':[(0,1.14,3.39,.50,26),(2.2,1.23,3.8,1.27,25),(5,1.30,3.11,.94,25),(7.1,1.04,2.73,1.15,25),(10,.87,3.02,.85,27),(12.8,.87,3.23,.85,27),(15.5,.87,3.56,.84,27),(17.2,.73,3.27,1.27,25),(19.9,.70,5.10,1.52,26),(22,.78,3.47,1.07,26)]}[tag]
 out=[end(previous['camera'])]
 for t in sorted({k[0] for k in focus}|{i*.25 for i in range(89)})[1:]:
  x,y,_=vector(root,t);u,v,h,f=at(focus,t);dist=max(.001,hypot(u-x,v-y));z=(1.552 if tag=='d' else 1.515)+.009*sin((t+18)*1.72)
  out.append([t,x+.19*(u-x)/dist,y+.19*(v-y)/dist,z,u,v,h,f])
 return out
def cast(previous):
 old=previous['actors'];a={}
 for ix,(r,prev) in enumerate(old.items()):
  s=end(prev['root']);p=MOVES.get(r,());route=[s,*p]; 
  if route[-1][0]!=D: route.append([D,*route[-1][1:]])
  neck=[end(prev['neck']),(2.3+ix%3*.45,3+(ix*2)%9,-10+ix,1),(6.1+ix%4*.22,9+ix%5,6-ix,2),(10.7+ix%3*.18,5,11-ix,-2),(15.3+ix%4*.37,7,9-ix,1),(19.6-ix%3*.3,3,2-ix,-1),(22,6+ix%3,4-ix%7,0)]
  spine=[end(prev['spine']),(4.5+ix%5*.23,2+ix%4,-1,1),(11,4,0,1),(16.8,5+ix%3,2,-1),(22,3,0,0)]
  drop=[end(prev['drop']),[D,*prev['drop'][-1][1:]]] if 'drop' in prev else None
  if r=='anton':
   spine=[end(prev['spine']),(1.2,9,-3,1),(3,3,-2,0),(6,3,-1,0),(8.2,12,-2,1),(9.55,26,-2,1),(13.5,26,0,0),(16.65,23,-2,0),(19.5,17,-2,0),(22,21,-1,0)]
   drop=[end(prev['drop']),(2,-.01),(6,0),(8.1,-.064),(9.5,-.189),(13.5,-.20),(16.65,-.19),(19.5,-.155),(22,-.18)]
  q=rig(route,neck,spine,drop);a[r]=q
  feet={s:tuple(v[-1][1:]) for s,v in prev['feet'].items()}
  if len(route)==2 and route[0][1:]==list(route[-1][1:]):q['feet']={s:[[0,*p],[D,*p]] for s,p in feet.items()}
  else:bake(q,D,feet)
  for side,h in prev.get('hands',{}).items():
   assert h['space']=='world'
   q.setdefault('hands',{})[side]={**h,'keys':[end(h['keys']),[D,*h['keys'][-1][1:]]],'grip':[end(h['grip']),[D,*h['grip'][-1][1:]]]}
 return a
def props(previous,a):
 p={k:prop_start(v) for k,v in previous['props'].items()}
 for n in ('shelter_folded_platform','board_axle_f','board_axle_r','wash_mark','holder_pencil'):
  base=p[n]['transform'][0][1:];rows=[]
  for t,dy in ROLL:
   v=base.copy();v[1]+=dy
   if 'axle' in n:v[3]-=degrees(dy/.092)
   rows.append([t,*v])
  p[n]['transform']=rows
 times=sorted({i/4 for i in range(89)}|{v[0] for v in ROLL}|{8,8.75,9.5})
 st=[]
 for t in times:
  dy=at(ROLL,t)[0];w=at([[0,0],[7.7,0],[8.6,.34],[9.6,1],[22,1]],t)[0]
  st.append([t,.87,3.02+dy,.855,w])
 hand(a['anton'],'r',st,[[0,.03],[7.65,.03],[9.6,.60],[16.65,.62],[22,.51]])
 a['anton']['hands']['r']['pad']='palm_locked'
 for r,side,items in [('denis','l',['shelter_tablet_d','shelter_tab_d','d_call_card']),('vera','r',['shelter_tablet_v','shelter_tab_v'])]:
  prior=previous['actors'][r];x0,y0,j=prior['root'][-1][1:]
  def carry(v,t):
   x,y,k=vector(a[r]['root'],t);u,b=along(x,y,angle(j,k),v[0]-x0,v[1]-y0);return u,b,angle(j,k)
  for name in items:
   if name not in p:continue
   v0=p[name]['transform'][0][1:];track=[]
   for t in times:
    u,b,de=carry(v0,t);track.append([t,u,b,*v0[2:5],v0[5]+de,*v0[6:]])
   p[name]['transform']=track
  hk=a[r]['hands'][side]['keys'][0][1:];a[r]['hands'][side]['keys']=[[t,*carry(hk,t)[:2],*hk[2:]] for t in times]
 p.update(drizzle(60,D));return p
def create(root=ROOT,attach=True):
 root=Path(root);gr={};units=load(root/'art/units/E06.json')['shots']
 for num,tag,r in [(5,'d','denis'),(6,'v','vera')]:
  old=units[f'E06.S02.P{num-4:02}'];source=load(root/old['clip']);a=cast(source);p=props(source,a)
  path=V+f'clips/ce06s02p{num:02}.json';write(root/path,{'version':1,'clock':'shot','baked':True,'duration':D,'camera':framed(source,tag,a[r]['root']),'actors':a,'props':p});gr[f'E06.S02.P{num:02}']={**old,'clip':path}
 if attach:merge(root,'E06',dict(schema=1,shots=gr),gr)
if __name__=='__main__':
 import sys
 create(attach='--clips-only' not in sys.argv)
