"""Preserve the earned east-side outcome through E08.S04 + its genuine S05 excerpt.
The western party continues the existing safe performance. Every frame spans
90–135 on the one original clock; S05 points into this file, not a reconstruction.
"""
from pathlib import Path
import math,json,argparse
from copy import deepcopy
from e05_s04_transfer_open import ROOT,V,write
from e08_take_middle_wound import rnd
from e08_court_reels import spin
from e04_reels import at
def next_pose(d):
 if isinstance(d,dict):return {k:next_pose(v) for k,v in d.items()}
 if isinstance(d,list) and d and isinstance(d[0],list):return [[90,*d[-1][1:]],[135,*d[-1][1:]]]
 return deepcopy(d)
def advance(old,keys):return [old[-1],*keys]
def continued(safe,prev,nstat):
 actors=deepcopy(safe['actors']);props=deepcopy(safe['props']);original=prev['actors']['nina'];n=next_pose(original);actors['nina']=n
 if nstat=='wound':
  n['root']=advance(original['root'],[[95,3.048,4.361,-344],[101.8,3.045,4.361,-340],[108.4,3.052,4.36,-344],[113.8,3.048,4.365,-349],[121,3.050,4.361,-351],[128.4,3.045,4.359,-346],[135,3.04,4.361,-344]])
  n['drop']=advance(original['drop'],[[95,-.475],[101.8,-.491],[108.4,-.49],[113.8,-.481],[121,-.495],[128.4,-.485],[135,-.477]])
  n['spine']=advance(original['spine'],[[95,19,0,-6],[101.8,16,2,-5],[108.4,21,-4,-7],[113.8,14,-3,-5],[121,19,0,-6],[128.4,16,2,-5],[135,16,-2,-4]])
  n['neck']=advance(original['neck'],[[94.8,-8,14,2],[99.3,3,7,-1],[104.2,17,-4,1],[108.8,5,-11,0],[114.1,-3,-8,1],[119.4,3,6,0],[125.3,9,-3,1],[130.4,-2,11,0],[135,3,4,0]])
  for side,extra in [('l',.139),('r',-.151)]:
   hand=n['hands'][side];orig=original['hands'][side]
   k=orig['keys'][-1];g=orig['grip'][-1];offset=[k[1]-3.045,k[2]-4.363]
   hand['keys']=[k];hand['grip']=[g]
   for i,rr in enumerate(n['root'][1:]):
    t,x,y,yaw=rr;d=at(n['drop'],t)[0]+.485
    hand['keys'].append(rnd((t,x+offset[0]+math.sin(i*1.3)*.008,y+offset[1],k[3]+d+math.sin(i*1.73)*.008,k[4])));hand['grip'].append(rnd([t,g[1]+.025*math.sin(i*1.1)]))
 elif nstat=='loss':
  for k in ('night_nina_page','take_graphite','take_sill_board'):props[k]=next_pose(prev['props'][k])
  # Without the transfer there is no mysterious page in the recipient's hand.
  # Her free palm stays at shoulder-elbow height before opening to the departing group.
  old=prev['actors']['adultb']['hands']['r'];h=actors['adultb']['hands']['r'];h['keys']=[old['keys'][-1]];h['grip']=[old['grip'][-1]]
  for t,l,w in ((95,.15,.41),(103.3,.19,.53),(110.4,.28,.69),(116.4,.21,.65),(121,.15,.44),(128,.18,.51),(135,.13,.34)):
   x,y,yaw=at(actors['adultb']['root'],t);px,py=spin(x,y,yaw,-.168,-l)
   h['keys'].append(rnd([t,px,py,1.10+math.sin(t*.51)*.035,w]));h['grip'].append(rnd([t,.19+.045*math.sin(t*.45)]))
 else:raise ValueError(nstat)
 return actors,props
def view(base,c,prev,ns):
 if c in 'KM':return base['camera']
 x0,y0,z0=prev['camera'][-1][4:7]
 if c=='V':
  focus=([(90,x0,y0,z0),(94.2,3.05,4.35,1.03),(99,3.02,4.33,1.04),(105,3.05,4.34,1.00),
           (109,3.045,4.34,1.02),(114,3.058,4.32,.99),(119,3.05,4.32,1.03),(124,2.64,3.06,1.28),(128,2.36,2.97,1.31),(135,2.24,2.91,1.32)]
          if ns=='wound' else [(90,x0,y0,z0),(95,2.48,3.67,1.44),(99,2.42,3.61,1.43),(104.5,2.4,3.57,1.40),
           (109,2.24,3.32,1.41),(113,1.72,3.12,1.38),(118,1.14,3.23,1.37),(123,.82,3.74,1.36),(127,.7,4.12,1.38),(131,.56,4.28,1.43),(135,.54,4.31,1.41)])
 else:focus=( [(90,x0,y0,z0),(94,3.05,4.34,1.02),(98,3.045,4.345,1.03),(102,2.79,4.04,1.10),(107,0,4.04,1.38)] if ns=='wound' else [(90,x0,y0,z0),(94,2.25,4.62,1.13),(97,1.78,4.41,.63),(101,1.55,4.30,.29),(107,0,4.04,1.38)] )
 out=[]
 for row in base['camera']:
  t,x,y,z,tx,ty,tz,f=row
  if t==90:out.append(prev['camera'][-1]);continue
  if c=='V' or t<107:
   xx,yy,zz=at(focus,t);w=1 if c=='V' else at([(90,1),(98.4,1),(107,0)],t)[0]
   tx,ty,tz=[o+(q-o)*w for o,q in zip((tx,ty,tz),(xx,yy,zz))]
  if c=='V' and ns=='loss':
   # Asya crosses Vera's original optical axis. Keep the centre ahead of
   # the standing wearer's jacket: otherwise she looks through her own hair.
   vx,vy,_=at(base['actors']['vera']['root'],t);angle=math.atan2(ty-vy,tx-vx)
   side=at([(90,.10),(96,.03),(108,.13),(111,.90),(114,1.30),(116.4,1.29),(119,.65),(123,.40),(127,.23),(132,.06),(135,0)],t)[0]
   w=at([(90,0),(94,1),(135,1)],t)[0];x+=(vx+.252*math.cos(angle+side)-x)*w;y+=(vy+.252*math.sin(angle+side)-y)*w
  out.append(rnd((t,x,y,z,tx,ty,tz,f)))
 return out
def produce(root=ROOT,activate=False,nstat='wound'):
 root=Path(root);f=root/'art/catalog.json';cat=json.loads(f.read_text());rows=cat['shots'];key='N'+nstat+'_Tsafe';suffix={'wound':'ws','loss':'ls'}[nstat]
 def read(c,k):return json.loads((root/rows['E08.T01.'+c]['performances'][k]['clip']).read_text())
 previous='N'+nstat+'_Tpre';a,p=continued(read('M','Nsafe_Tsafe'),read('M',previous),nstat)
 for c in 'MKRV':
  base=read(c,'Nsafe_Tsafe');prev=read(c,previous);name=V+f'clips/e08_t01_{c.lower()}_3{suffix}.json'
  write(root/name,{**base,'actors':a,'props':p,'camera':view(base,c,prev,nstat)})
  if activate:rows['E08.T01.'+c]['performances'][key]={'clip':name}
 if activate:write(f,cat)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=ROOT);p.add_argument('--nstat',choices=['wound','loss'],required=True);p.add_argument('--activate',action='store_true');args=p.parse_args();produce(args.root,args.activate,args.nstat)
