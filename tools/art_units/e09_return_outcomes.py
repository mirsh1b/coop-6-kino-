"""Alternate opening of the existing E09 return: two bodily outcomes, two witnesses.
The ordinary desk and drying shelf are unchanged. The pouch is held by a real
adult, then deposited; never run the safe take's self-recording for an absent actor.
"""
from copy import deepcopy
from math import sin,cos,pi,radians
from pathlib import Path
from e02_street_reels import ROOT,load,write,hand,tr,rig
from e04_reels import at
from e04_balance import bake
from e07_key_return import combine_static
from e09_print_set import model,V
from merge_unit import write as merge

KINDS={'wound':(3,4),'loss':(5,6)}
T=[i*.125 for i in range(81)]
def equipment(root):
 for seat in ('d','v'):
  m=model();m.mat('drill','b9b7a0',.95,0);m.mat('stitch','898e76',.88,0);m.mat('wetcotton','697871',.71,.02)
  # Low folding waiting bench beside (not through) the fallen paper frame.
  n='r7_waiting_bench';x,y=2.27,-2.62
  m.box(n,'drill',(x,y,.447),(.67,.385,.054));m.box(n,'wetcotton',(x,y+.012,.478),(.62,.346,.019))
  for dx in (-.275,.275):
   for dy in (-.145,.145):m.tube(n,'steel',(x+dx,y+dy,.413),(x+dx*1.12,y+dy*1.22,.011),.014,9)
  m.tube(n,'darkmetal',(x-.29,y+.13,.118),(x+.29,y+.13,.118),.009,8)
  # Cotton shoulder cover and rescue worker's woven sleeve tab follow the appropriate bones.
  n='r7_shoulder_throw'
  for k in range(14):
   a=k*2*pi/14;b=(k+1)*2*pi/14
   def q(phi,v):return (.077*cos(phi)*(1+.12*v),.072*sin(phi),-.061+.116*v+.003*sin(phi*3))
   m.quad(n,'drill',q(a,0),q(b,0),q(b,1),q(a,1));m.tube(n,'stitch',q(a,.13),q(b,.13),.0014,6)
  m.box('r7_sleeve_tab','drill',(0,0,0),(.059,.004,.046));m.box('r7_sleeve_tab','stitch',(.001,-.003,.009),(.044,.002,.003))
  # Water-softened, irregular curls on one side of the previous tipped frame;
  # the papers live on the floor, never float with a body or show private text.
  for i in range(6):
   x=1.94+(i%3)*.116;y=-2.46+(i//3)*.14;z=.021+i*.0007
   m.quad('r7_wet_paper','paper',(x-.07,y+.069,z),(x+.073,y+.061,z+.004),(x+.080,y-.047,z+.008),(x-.068,y-.055,z))
   m.quad('r7_wet_paper','tile',(x-.047,y-.012,z+.003),(x+.024,y-.009,z+.004),(x+.025,y-.034,z+.006),(x-.049,y-.034,z+.002))
  p=root/(V+'e09_return_care_'+seat+'.glb');m.emit(p);combine_static(p,root/(V+'e09_return_'+seat+'.glb'))

def bundle(actor,which,points,grip=.52):
 hand(actor,which,points,[[r[0],round(r[4]*grip,6)]for r in points]);actor['hands'][which]['pad']='palm_locked'
def seated_reaction(q,n):
 # Fictional patient's aftermath: the bench really supports the pelvis,
 # feet are planted forward and hands lower naturally onto the lap. Keep
 # existing character paths, record transfer, dialogue and final joining lens.
 a=q['actors']['asya'];w=q['actors']['care_worker'];a['root']=[[0,2.27,-2.678,-12],[3.6,2.28,-2.672,-14],[7.5,2.272,-2.678,-13],[10,2.27,-2.678,-15]];a['drop']=[[0,-.220],[2,-.217],[5,-.220],[10,-.219]]
 a['feet']={};a['hands']={}
 for side,sg in [('l',1),('r',-1)]:
  feet=[];palms=[]
  for t in T:
   x,y,yaw=at(a['root'],t);v=radians(yaw);u=(cos(v),sin(v));f=(sin(v),-cos(v))
   # Keep a fixed support base instead of pulling folded feet under the bench.
   feet.append([t,round(2.27+sg*.152*cos(radians(-12))+.395*sin(radians(-12)),6),round(-2.678+sg*.152*sin(radians(-12))-.395*cos(radians(-12)),6),.074])
   # A small breathing/acknowledging lift, followed by the same lap contact.
   lift=at([(0,0),(.7,0),(1.6,.04),(2.3,.09),(3.1,.07),(4.1,0),(10,0)],t)[0] if side=='r' else 0
   forward=.225+.02*lift;up=.700+lift
   palms.append([t,round(x+sg*.154*u[0]+forward*f[0],6),round(y+sg*.154*u[1]+forward*f[1],6),round(up,6),1])
  a['feet'][side]=feet;hand(a,side,palms,[[0,.20],[2.3,.35],[4.1,.19],[10,.19]]);a['hands'][side]['pad']='palm_locked'
 # The adult worker turns to the seated person and makes a small visible
 # reassuring open-hand gesture, without touching or prescribing treatment.
 grip=[(0,2.54,-2.40,1.05,0),(.75,2.54,-2.40,1.05,.25),(1.75,2.45,-2.51,1.09,1),(2.8,2.43,-2.53,1.055,1),(3.9,2.48,-2.48,1.02,.75),(5.15,2.57,-2.36,.91,.2),(6,2.57,-2.36,.91,0),(10,2.57,-2.36,.91,0)]
 bundle(w,'r',[[t,*[round(x,6)for x in at(grip,t)]]for t in T],.19)
 # Both independent witnesses can see the supported body and the interaction;
 # don't move the inherited endpoint into the following handoff shot.
 if n==3:
  rows=[(0,1.02,-4.12,1.31,2.28,-2.62,.94,42),(1.2,1.15,-3.95,1.29,2.29,-2.58,.91,40),(3.4,1.19,-3.91,1.30,2.31,-2.58,.95,41),(5.4,1.64,-3.45,1.39,2.55,-2.27,1.21,40)]
 else:
  rows=[(0,3.42,-4.08,1.40,2.37,-2.56,.94,44),(2,3.36,-3.93,1.37,2.36,-2.59,.90,42),(3.7,3.28,-3.88,1.43,2.42,-2.55,.97,43),(5.4,3.92,-3.10,1.57,2.65,-1.85,1.09,43)]
 q['camera']=[list(v)for v in rows]+q['camera'][-2:]
 return q

def camera_witness(n,old):
 if n in (3,5):
  fram=[(0,1.31,-3.63,1.37,2.24,-2.66,1.14,40),(1.2,1.39,-3.53,1.33,2.25,-2.62,1.05,35),(3.4,1.53,-3.48,1.31,2.33,-2.58,1.08,37),(5.4,1.64,-3.45,1.39,2.55,-2.27,1.21,40),(7.7,1.74,-2.53,1.49,2.76,-.55,1.12,45)]
 else:
  fram=[(0,3.54,-3.15,1.54,2.47,-2.54,1.31,44),(2,3.48,-3.22,1.47,2.25,-2.62,1.20,39),(3.7,3.39,-3.12,1.43,2.45,-2.48,1.15,35),(5.4,3.41,-2.72,1.39,2.65,-1.85,1.09,41),(7.7,3.62,-1.52,1.48,2.83,-.46,1.05,41)]
 if n in (5,6):
  # A still civilian point of view, not a reinstated victim camera. It holds
  # on the broken sightline first, then follows the carrier and the mute recorder.
  for i,row in enumerate(fram):
   if i<3:fram[i]=(row[0],row[1]+.17,row[2]+.16,row[3]-.08,2.16,-2.25,.48+i*.13,row[7]+3)
 return [list(z) for z in fram]+[old[-1]]

def clear_vera_sightline(rows):
 # Slide on the same side of the carried object. Both endpoints and all focus
 # points remain exact. The previous camera passed through the older witness.
 weights={5.25:.43,6.65:1,7.7:1,8.65:1,9.2:.82}
 return [[t,round(x+.65*weights[t],6),round(y-.35*weights[t],6),round(z+.04*weights[t],6),*tail[:-1],round(tail[-1]-8*weights[t],6)]
         if t in weights else [t,x,y,z,*tail] for t,x,y,z,*tail in rows]

def alter(root,n,kind):
 seat='d' if n%2 else 'v';base=1 if n%2 else 2;cat=load(root/'art/units/E09.json')['shots'];g=deepcopy(cat[f'E09.S06.P{base:02}']);q=load(root/g['clip']);a,p=q['actors'],q['props'];q['camera']=camera_witness(n,q['camera']);
 for name in list(p):
  if name.startswith('dry_step_'):p[name]={'visible':[[0,0],[10,0]]}
 # Other bystanders retain their previous 10s marks, and both existing lamps,
 # controllers and props keep their identity. A healthy officer is not respawned to "help".
 a.pop('asya');g['cast']=[r for r in g['cast'] if r['role']!='asya']
 sitting=kind=='wound'
 if sitting:
  a['asya']=rig([(0,2.27,-2.62,-41),(3.6,2.28,-2.613,-43),(7.5,2.272,-2.62,-42),(10,2.27,-2.62,-45)],[(0,13,-13,4),(1.65,7,5,0),(3.4,12,12,3),(5.6,6,-3,1),(8.3,9,-7,3),(10,6,-4,2)],[(0,11,-4,8),(2,14,-3,7),(4.5,7,2,4),(7.5,11,-2,7),(10,9,-2,6)],[(0,-.478),(2,-.474),(5,-.479),(10,-.477)]);bake(a['asya'],10);
  g['cast'].append({'role':'asya','model':V+'actor08.glb','when':{'eq':['state.asya','wounded']}})
  p['r7_shoulder_throw']={'worn':{'actor':'asya','bone':'upperarm_l','offset':[.006,.082,.002],'rotation':[0,0,0]}}
 else:p['r7_shoulder_throw']={'visible':[[0,0],[10,0]]}
 # An adult helper (not either player's field role) remains by the chair in W.
 # In L they emerge, pause by the record holder, then leave the witness's frame.
 pose=[(0,2.76,-2.36,-52),(2.3,2.75,-2.36,-48),(4.1,2.73,-2.34,-41),(6.1,2.77,-2.29,-53),(8.2,2.75,-2.28,-54),(10,2.73,-2.28,-56)] if sitting else [(0,2.14,-2.15,175),(1.8,2.20,-2.14,125),(3.4,2.41,-1.84,142),(5.8,2.65,-1.21,142),(6.9,2.70,-.83,155),(8.65,2.68,-.77,154),(10,2.69,-.74,146)]
 a['care_worker']=rig(pose,[(0,12,2,-2),(2.4,18,4,0),(4.2,7,-4,-1),(7.1,11,8,2),(10,7,3,-2)],[(0,11,0,2),(2,16,-3,4),(5,8,2,1),(10,5,0,0)],[(0,-.11),(2.4,-.17),(5,-.09),(10,-.06)]);bake(a['care_worker'],10)
 g['cast'].append({'role':'care_worker','model':V+'actor04.glb'});p['r7_sleeve_tab']={'worn':{'actor':'care_worker','bone':'upperarm_l','offset':[.067,.095,0],'rotation':[0,82,0]}}
 # In W the existing witness keeps a dry sleeve round the record; in L the
 # medic stops with the wet sleeve. The recorder itself remains switched off.
 carrier='older' if sitting else 'care_worker';wr=a[carrier];rows=[];contact=[]
 for t in T:
  x,y,ang=at(wr['root'],t);rad=radians(ang);u,v=cos(rad),sin(rad);xx=x-.21*u+.27*v;yy=y-.21*v-.27*u;z=1.10+.014*sin(t*1.5)
  release=at([(0,0),(3.2 if sitting else 7.15,0),(4.9 if sitting else 9.35,1),(10,1)],t)[0];xx+=(2.782-xx)*release;yy+=(-.319-yy)*release;z+=(1.064-z)*release
  rot=(ang-20)*(1-release);rows.append([t,xx,yy,z,0,0,rot]);f=at([(0,1),(5 if sitting else 9.35,1),(5.55 if sitting else 9.91,0),(10,0)],t)[0];contact.append([t,xx-.038*cos(radians(rot)),yy-.038*sin(radians(rot)),z-.012,f]);
 p['record_pouch']=tr(*rows);bundle(wr,'r',contact)
 end=p['field_recorder']['transform'][-1][1:];p['field_recorder']={'transform':[[0,*end],[10,*end]]}
 if not sitting:
  # Swing with the object as the worker brings it out through the group. The
  # first witness sees the outer knuckles and the wet sleeve; the second keeps
  # a wider three-quarter view of the pause and the shelf beyond it.
  lens=q['camera'][:2];end=q['camera'][-1]
  for t in (2.65,3.8,5.25,6.65,7.7,8.65,9.20):
   x,y,ang=at(wr['root'],t);px,py,pz,*_=at(p['record_pouch']['transform'],t);u,v=cos(radians(ang)),sin(radians(ang));fwd=(v,-u)
   across,forward=(-.80,.97) if n==5 else (.10,1.48)
   ex=x+across*u+forward*fwd[0];ey=y+across*v+forward*fwd[1];gx=(px*.70+x*.30);gy=(py*.70+y*.30)
   lens.append([t,round(ex,6),round(ey,6),1.43 if n==5 else 1.57,round(gx,6),round(gy,6),1.26 if n==5 else 1.35,40 if n==5 else 46]);
  q['camera']=clear_vera_sightline(lens+[end]) if n==6 else lens+[end]
 # Corpses do not animate and there is no revived point of view or private portrait.
 if sitting:seated_reaction(q,n)
 g['dressing']={'model':V+'e09_return_care_'+seat+'.glb'};g['variantOnly']=True;g['performances']={('W' if sitting else 'L'): {}};name=V+f'clips/e09_return_care_{n:02}.json';write(root/name,q);g['clip']=name;return g

def make(root,kind):
 root=Path(root);equipment(root);rows={f'E09.S06.P{n:02}':alter(root,n,kind)for n in KINDS[kind]};merge(root,'E09',{'schema':1,'shots':rows},rows);return rows
if __name__=='__main__':
 import argparse
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('kind',choices=KINDS);ap.add_argument('--root',type=Path,default=ROOT);o=ap.parse_args();make(o.root,o.kind)
