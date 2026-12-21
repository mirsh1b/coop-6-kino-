"""E10.S02.P05–06: two continuous witness views of an unstaffed reserve aisle.
The host casts exactly one active carrier; no dead/wounded lead in the room. No world writes.
"""
from copy import deepcopy
from pathlib import Path
from e02_street_reels import load,write,tr,rig,MODELS
from e04_balance import bake
from e04_reels import at
from e06_relief_transfer import prop_start
from e10_reinforced import make_actor,lock
from e10_local_crew import animate_rain
from e10_competition_hall import tools,V,ROOT
from e07_key_return import combine_static
from merge_unit import write as merge
REPLACEMENTS=('timur','asya','lida'); REMOTE={'all':[{'eq':['state.denis','wounded']},{'eq':['actor.denis','denis']}]}
BOX=[(0,2.02,1.55,.907),(6.45,2.02,1.55,.907),(6.81,2.02,1.555,.93),(7.52,2.022,1.60,1.038),(8.2,2.08,1.69,1.027),(9.1,2.18,1.89,1.047),(10.2,2.37,2.19,1.031),(11.18,2.47,2.45,1.047),(12.3,2.64,2.65,1.028),(14,2.85,2.82,1.033)]
CARRY=[(5.15,2.025,2.026,0),(6.45,2.02,1.985,0),(6.81,2.02,1.985,0),(7.52,2.022,2.025,0),(8.2,2.08,2.115,0),(9.1,2.18,2.315,0),(10.2,2.37,2.615,0),(11.18,2.47,2.875,0),(12.3,2.64,3.075,0),(14,2.85,3.245,0)]
FIELD=[(.95,2.44,2.57,50),(2.3,2.71,2.48,35),(3.3,2.58,2.34,-41),(4.34,2.18,2.15,-47),*CARRY]
SUB=[(.88,1.47,3.63,23),(2.05,1.65,3.11,21),(3.19,1.85,2.74,22),(4.19,2.02,2.33,4),*CARRY]
# In the remote take a civilian already in the room follows instructions on a shoulder set;
# its release leaves both hands free before the box comes off the table.
HELP=[(.78,-3.16,1.05,106),(1.6,-2.36,1.31,108),(2.58,-1.34,1.62,102),(3.47,-.28,1.95,107),(4.4,.85,2.09,93),(5.15,1.59,2.13,77),(5.75,2.025,2.026,0),*CARRY[1:]]
MAJOR=[(1.0,.03,3.64,-11),(2.16,.025,3.90,155),(3.14,.06,3.92,177),(5.5,.075,3.90,175),(7.7,.075,3.87,168),(10.1,.07,3.86,125),(14,.02,3.86,155)]
CAM_D=[(1.13,2.00,3.16,1.70,.22,3.75,1.50,36),(2.58,1.17,3.44,1.58,.11,4.08,1.06,36),(3.82,.97,3.55,1.49,.18,4.18,.95,35),(5.05,1.35,3.46,1.52,1.75,2.36,1.22,40),(6.56,1.40,3.33,1.59,2.02,1.66,1.09,37),(8.13,1.33,3.12,1.52,2.08,1.70,1.22,42),(10.35,1.34,3.72,1.60,2.38,2.32,1.31,42),(12.12,1.77,3.98,1.62,2.61,2.72,1.35,39),(14,3.02,3.84,1.82,.06,6.409,2.16,35)]
CAM_V=[(1.4,-1.63,2.47,1.65,-2.30,1.40,1.37,43),(2.61,-1.11,1.88,1.58,1.43,2.34,1.29,47),(4.31,-.42,1.26,1.61,1.87,2.29,1.45,40),(5.65,1.05,.86,1.54,2.02,1.68,1.20,39),(6.65,1.25,.84,1.39,2.02,1.55,1.07,36),(8.29,1.31,.86,1.48,2.07,1.72,1.23,39),(9.87,.94,1.18,1.63,2.33,2.15,1.30,42),(11.7,.52,1.86,1.60,2.58,2.57,1.25,43),(14,-1.10,3.75,1.55,.06,6.409,2.16,37)]
def objects(path,base):
 m=tools();m.mat('shift_receiver','3e5055',.68,.22);m.mat('shift_glow','e6ba71',.30,.12)
 n='shift_lapel';m.box(n,'shift_receiver',(0,0,0),(.066,.031,.086));m.box(n,'brass',(0,-.015,.034),(.036,.004,.007));m.box(n,'shift_glow',(.018,-.016,.031),(.005,.004,.005))
 for i in range(5):m.tube(n,'iron',(-.024,-.017,-.015+i*.006),(.024,-.017,-.015+i*.006),.0014,6)
 n='shift_counterweight';m.box(n,'iron',(0,0,.011),(.074,.042,.022));m.box(n,'brass',(0,0,.027),(.062,.031,.010))
 m.emit(path);combine_static(path,base)
def create(root=ROOT,attach=False):
 root=Path(root);ep=load(root/'art/units/E10.json')['shots'];units={}
 ticks=sorted({i/8 for i in range(113)}|{k[0]for k in BOX})
 for i,s in enumerate(('denis','vera')):
  src=ep[f'E10.S01.P{7+i:02}'];pre=load(root/src['clip']);a={n:make_actor(o,{'denis':FIELD,'major':MAJOR,'vera':[(1.4,-1.38,2.14,-102),(3,-1.23,2.13,65),(5.41,-.86,2.23,84),(7.44,-.36,2.39,96),(9.4,-.23,2.73,114),(11.22,-.54,3.18,143),(14,-1.13,3.69,157)]}.get(n,[]),14,k)for k,(n,o)in enumerate(pre['actors'].items()) if n!='reserve_lead'}
  a['hall_receiver']=make_actor(pre['actors']['adultb'],HELP,14,2)
  for sub in REPLACEMENTS:
   # The successor takes the existing command position from the side desk, never the missing reserve's doorway.
   ac=rig([(0,1.29,3.92,27),*SUB],[(0,1,6,0),(3.2,4,0,0),(5.4,15,2,0),(7.62,12,4,0),(10.18,4,0,0),(14,6,-6,0)],[(0,2,0,0),(5.51,7,0,1),(7.4,11,-1,0),(10.4,6,1,1),(14,5,0,0)],[(0,0),(14,0)]);bake(ac,14);a[sub]=ac
  # Two actors sharing a visual identity never coexist: inactive civilian on normal takes, active receiver only from hospital.
  cast=[dict(q) for q in src['cast'] if q['role']!='reserve_lead'];next(q for q in cast if q['role']=='adultb')['when']={'not':REMOTE};next(q for q in cast if q['role']=='denis')['when']={'all':[{'eq':['actor.denis','denis']},{'eq':['state.denis','healthy']}]}
  for sub in REPLACEMENTS:cast.append(dict(role=sub,model=V+MODELS[sub]+'.glb',when={'all':[{'eq':['actor.denis',sub]},{'eq':['state.'+sub,'healthy']}] }))
  cast.append(dict(role='hall_receiver',model=V+'actor15.glb',when=REMOTE));base={n:prop_start(p)for n,p in pre['props'].items()};animate_rain(base,pre)
  base['contest_active_box']=tr(*[(t,*at(BOX,t))for t in ticks]);base['shift_lapel']={'worn':{'actor':'hall_receiver','bone':'upperarm_l','offset':[.028,.044,.022],'rotation':[13,0,10]}}
  wt=[(0,.27,4.207,.911),(2.25,.27,4.207,.911),(3.5,.259,4.194,.942),(4.88,.201,4.178,.947),(5.48,.183,4.177,.912),(14,.183,4.177,.912)];base['shift_counterweight']=tr(*[(t,*at(wt,t))for t in ticks]);lock(a['major'],'r',[[t,x,y,z+.03,at([(0,0),(1.9,0),(2.48,1),(5.58,1),(6.21,0),(14,0)],t)[0]]for t in ticks for x,y,z in [at(wt,t)]],[[0,.1],[2.5,.58],[5.3,.47],[6.1,.10],[14,.12]])
  for name in ('denis','hall_receiver',*REPLACEMENTS):
   for side,dx in [('l',.207),('r',-.207)]:
    p=[]
    for t in ticks:
     x,y,z=at(BOX,t);pos=(x+dx,y+.085,z+.15);w=at([(0,0),(5.62,0),(6.18,1),(14,1)],t)[0]
     if name=='hall_receiver' and side=='r' and t<3.62:
      x,y,ang=at(a[name]['root'],t);pos=(x+.02,y-.10,1.405);w=at([(0,.1),(.64,.8),(2.15,.85),(3.55,0),(14,0)],t)[0]
     p.append([t,*pos,w])
    lock(a[name],side,p,[[0,.1],[1,.25],[2.3,.25],[3.55,.10],[5.9,.26],[6.71,.62],[14,.61]])
  cam=[(0,*pre['camera'][-1][1:]),*(CAM_D,CAM_V)[i]];cam=[[t,*at(cam,t)]for t in sorted(set(ticks)|{q[0]for q in cam})];cp=V+f'clips/e10_s02_solo_{s[0]}.json';dr=V+f'e10_solo_{s[0]}.glb'
  write(root/cp,dict(version=1,clock='shot',baked=True,duration=14,camera=cam,actors=a,props=base));objects(root/dr,root/src['dressing']['model']);units[f'E10.S02.P0{5+i}']={**src,'cast':cast,'clip':cp,'dressing':{'model':dr}}
 if attach:merge(root,'E10',{'schema':1,'shots':units},units)
 return units
if __name__=='__main__':
 import sys
 create(attach='--attach'in sys.argv)
