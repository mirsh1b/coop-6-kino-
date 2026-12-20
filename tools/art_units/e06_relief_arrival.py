"""E06.S01 first thirteen seconds, two live POVs. Rank tabs are invented costume detail; no diagrams or operational material."""
from pathlib import Path
from math import sin,pi
from e06_relief_square import ROOT,V,printed,palettes,shelter,drizzle
from e03_court_model import Model
from e02_street_reels import MODELS,rows,tr,rig,hand,write
from e04_balance import bake
from e04_reels import at
from merge_unit import write as merge

def kit(s):
 m=palettes(Model());m.mat('tabcloth','3e535c',.97,0);m.mat('thread','a2b3ad',.92,0);m.mat('display','334f54',.24,.15);m.mat('strap','4b5651',.84,0)
 for letter in 'dv':
  n='shelter_tablet_'+letter;m.box(n,'rubber',(0,0,0),(.235,.162,.015));m.box(n,'display',(0,0,.009),(.208,.134,.003));
  for x in (-.099,.099):
   for y in (-.064,.064):m.box(n,'black',(x,y,0),(.040,.034,.023))
  m.tube(n,'steel',(.114,.016,0),(.119,.016,0),.006,9);m.box(n,'amber',(.090,.076,.008),(.008,.002,.001));m.box(n,'strap',(0,0,-.014),(.083,.138,.012));
  n='shelter_tab_'+letter;m.box(n,'tabcloth',(0,0,0),(.072,.009,.025));
  for x in (-.027,.027):m.box(n,'thread',(x,.0055,0),(.002,.003,.018));
  for j in range(2):m.box(n,'thread',(-.014+.025*j,.0055,0),(.011,.002,.002));
 if s=='d':
  printed(m,'d_shift_roster',[('МОЯ СМЕНА',52,69),('Д. КЛИМОВ  ·  КЛЁН',42,159),('ТИМУР  ·  МАЯК',40,239)],(44,61,61),(190,201,187));m.quad('d_roster_surface','d_shift_roster',(-.100,-.064,0),(.100,-.064,0),(.100,.064,0),(-.100,.064,0),[(0,1),(1,1),(1,0),(0,0)])
 return m

def take(s):
 tracks={'denis':[(0,-.65,-.48,165),(2,-.63,-.44,170),(4.7,-.64,-.42,173),(7,-.64,-.41,171),(9.8,-.66,-.41,165),(13,-.69,-.38,161)],'vera':[(0,.62,-.52,-164),(2,.62,-.48,-166),(4.7,.64,-.43,-172),(7,.66,-.42,-164),(9.8,.72,-.38,166),(13,.81,-.32,158)],'major':[(0,-.05,.60,-18),(1,-.28,.43,-32),(2.3,-.48,.29,-24),(3.0,-.26,.34,17),(4.3,.22,.33,34),(4.7,.33,.31,19),(5.4,.21,.33,-11),(6.1,-.05,.36,-21),(7.2,-.18,.36,-36),(8.4,.09,.38,24),(9.5,.20,.37,35),(11,.16,.51,-8),(13,.09,.58,-15)],'timur':[(0,-3.76,2.28,-77),(4,-3.68,2.29,-61),(7,-3.67,2.30,-39),(10,-3.59,2.29,-18),(13,-3.42,2.20,7)],'asya':[(0,2.56,2.66,-48),(5,2.54,2.53,-45),(8,2.47,2.42,-51),(11,2.43,2.35,-64),(13,2.37,2.30,-81)]}
 a={r:rig(t,[(0,4,i*4-7,0),(1.6,14,-7+i,0),(3.1,19,8-i,0),(4.7,12,5+i,1),(6.4,19,-9+i,-1),(7.6,4,10+i,0),(9.8,12,-7+i,1),(11.3,18,8-i,0),(13,8,-i,0)]) for i,(r,t) in enumerate(tracks.items())};times=sorted({i/8 for i in range(105)}|{1.15,2.30,2.62,3.40,4.36,4.70,5.70,6.40,6.9,7.05,7.45,7.80,8.35,8.90,9.40,10.05,11.50});p={};props={};keys={};
 def add(r,n,t,x,y,z,f):keys.setdefault((r,n),[]).append([t,x,y,z,f]);
 for l,r in [('d','denis'),('v','vera')]:
  surf=[];tab=[];typeD=l=='d';sg=-1 if typeD else 1
  for t in times:
   x,y,yaw=at(tracks[r],t);armx=x+.095*sg;depth,slant=at(([(0,.198,18),(2.3,.198,18),(4,.182,22),(6,.195,18),(8,.201,20),(10,.201,21),(12,.202,10),(13,.200,6)] if typeD else [(0,.169,5),(4.7,.167,6),(6,.182,14),(8,.165,14),(10,.140,-17),(12,.136,-25),(13,.134,-24)]),t);army=y+depth;pin=[armx,army,1.305];start,end=(1.15,2.30) if typeD else (3.40,4.70);f=at([(0,0),(start,0),(end,1),(13,1)],t)[0];mx,my,_=at(tracks['major'],t);origin=[mx+.11*sg,my-.21,1.10];pos=[origin[i]+f*(pin[i]-origin[i]) for i in range(3)];tab.append([t,*pos,0,0,f*slant]);
   # The two props travel off their own real table mats, rise, then settle in the separate recipients' hands.
   ta,tb,tc=(5.70,6.40,7.80) if typeD else (7.80,8.35,9.40);ad=at([(0,0),(ta,0),(tb,.27),(tc,1),(13,1)],t)[0];z=at([(0,.907),(ta,.907),(tb,1.015),(tc,1.13),(11.5,1.16),(13,1.10)],t)[0];px=(.231*sg)*(1-ad)+(x-sg*.077)*ad;py=.030*(1-ad)+(y+.322)*ad;surf.append([t,px,py,z]);takeW=at([(0,0),(ta,0),(tb,.40),(tc,1),(13,1)],t)[0];add(r,'l' if typeD else 'r',t,px-.101*sg,py-.035,z+.005,takeW);
   mh=[px+.103*sg,py+.033,z+.004];h=at([(0,0),(ta-.3,0),(ta,1),(tb,1),(tc-.14,.75),(tc+.18,0),(13,0)],t)[0];fpin=at([(0,1),(end,1),(end+.32,0),(13,0)],t)[0];v=h or fpin;xx,yy,zz=mh if h else (pos[0]+.022*sg,pos[1]+.003,pos[2]+.002);add('major','r' if typeD else 'l',t,xx,yy,zz,v)
  p['shelter_tablet_'+l]=tr(*surf);p['shelter_tab_'+l]=tr(*tab)
  if typeD and s=='d':p['d_roster_surface']=tr(*[[t,x,y,z+.011] for t,x,y,z in surf]);
 for i in range(3):
  x=(1.24,2.14,3.04)[i];y=1.43+.20*i;r=('worker','adulta','adultb')[i];a[r]=rig([(0,x+.27,y+.23,-9),(6.3,x+.24,y+.19,-15),(8.4,x+.25,y+.19,-12),(13,x+.32,y+.26,-19)],[(0,8,-11,0),(6,13,-8,0),(7.7,-8,-11,0),(10,-3,8,1),(13,8,11,0)]);start=7.050+.57*i;settle=start+.40;slider=[[0,x,y,1.21],[start,x,y,1.21],[start+.19,x,y,1.39],[settle,x,y,1.66],[settle+.21,x,y,1.65],[13,x,y,1.65]];p['shelter_runner_'+str(i+1)]=tr(*slider);hand(a[r],'r',[[t,xx+.014,yy+.018,zz,1 if t<=settle+.21 else 0] for t,xx,yy,zz in slider],[[0,.46],[start,.64],[settle,.71],[settle+.21,.69],[settle+.50,.08],[13,.08]]);p['shelter_canopy_'+str(i+1)]={'morph':{'spread':[[0,0],[start,0],[start+.19,.42],[settle,1],[settle+.105,.963],[settle+.210,1],[13,1]]}}
 p.update(drizzle(0,13));
 for (r,side),track in keys.items():hand(a[r],side,track,[[u[0],.57*u[4]] for u in track]);
 for act in a.values():bake(act,13)
 return a,p

def create(root=ROOT):
 root=Path(root);shelter(root);entries={};cams={'d':[[0,-.61,-.285,1.59,-.10,.44,1.47,23],[1.37,-.595,-.262,1.575,-.53,.014,1.31,24],[2.28,-.609,-.190,1.565,-.711,-.268,1.305,25],[2.65,-.609,-.190,1.565,-.711,-.268,1.305,25],[3.56,-.604,-.222,1.58,-.16,.33,1.37,24],[4.8,-.605,-.219,1.58,.22,.30,1.37,23],[6.05,-.602,-.213,1.53,-.25,.04,1.017,24],[7.35,-.61,-.209,1.524,-.48,-.005,1.12,26],[8.95,-.64,-.222,1.53,-.56,-.06,1.135,28],[10.8,-.647,-.217,1.539,-.586,-.066,1.15,28],[13,-.674,-.180,1.56,-.50,.25,1.20,23]],'v':[[0,.584,-.299,1.53,-.09,.47,1.42,23],[2.1,.60,-.275,1.53,-.48,.28,1.34,24],[3.5,.62,-.248,1.532,.20,.22,1.37,24],[4.53,.637,-.175,1.530,.737,-.265,1.305,25],[4.92,.637,-.175,1.530,.737,-.265,1.305,25],[5.7,.648,-.206,1.525,1.07,1.20,1.55,23],[6.98,.65,-.203,1.53,1.59,1.65,1.77,26],[7.59,.66,-.20,1.53,1.68,1.70,1.79,27],[8.40,.678,-.19,1.535,2.10,1.88,1.80,24],[9.63,.709,-.17,1.538,4.98,4.85,1.82,21],[11.3,.744,-.14,1.53,.35,5.89,1.65,19],[13,.803,-.105,1.52,-4.50,3.57,1.57,23]]}
 for s,n in [('d',1),('v',2)]:
  a,p=take(s);dress=V+f'e06_arrival_{s}.glb';clip=V+f'clips/ce06s01p0{n}.json';kit(s).emit(root/dress);write(root/clip,dict(version=1,clock='shot',baked=True,duration=13,camera=cams[s],actors=a,props=p));entries[f'E06.S01.P0{n}']=dict(set='courtyard',setup='measured',model=V+'e06_shelter.glb',dressing={'model':dress},cast=[dict(role=r,model=V+MODELS[r]+'.glb') for r in a],clip=clip)
 merge(root,'E06',dict(schema=1,shots=entries),entries,replace=True)
if __name__=='__main__':create()
