"""Neutral work-side of a family call. Keep the receiver's authentic position and cable, never another family's picture.
A surviving coordinator or replacement can be the observer; an unavailable actor does not reappear.
"""
import json
import subprocess
from copy import deepcopy
from pathlib import Path
from math import sin,pi,sqrt,hypot,acos,degrees,atan2
from e10_call_home import rv,nook,CAM,D
from e10_quiet_call import ROOT,V,hold,spin,weight,rnd,freeze,inject
from e02_street_reels import tr,load,write,MODELS,rig
from e04_balance import bake
from e04_reels import window,at
from family_call_units import install
T=sorted({i/4 for i in range(179)}|{.3,1.4,6.3,7.63,8.2,9.3,10.5,12,12.45,17.4,18.3,28.5,30,36.3,40.5,42.1,43.2,43.7,44.25,44.5})
SURV=('timur','asya','lida');PRIVATE={'call_archive_folder','call_visitor_device','call_officer_cap'}
def neutral(root):
 w=nook()
 for n in PRIVATE:w.mesh.pop(n,None)
 for n in ('call_archive_still_safe','call_verified_marker'):
  for g in w.mesh.values():g.pop(n,None)
  w.maps.pop(n,None);w.mats.pop(n,None)
 # Placed pencil and blank slip, not a secretly prewritten promise or a record from another family.
 n='call_duty_pencil';w.tube(n,'oak',(4.497,5.367,.880),(4.590,5.411,.880),.0042,7);w.tube(n,'black',(4.591,5.412,.880),(4.606,5.419,.878),.003,7,r2=.0006)
 w.box('call_unwritten_slip','paper',(5.291,5.368,.878),(.133,.085,.002));w.box('call_unwritten_slip','black',(5.294,5.344,.880),(.098,.0013,.0009))
 dm=V+'e10_call_duty_neutral.glb';w.emit(root/dm);inject(root/dm);return dm

def clean(a,p,pre):
 for n in PRIVATE:p.pop(n,None)
 # The neutral duty room has no verifications, historical portrait or name in its material.
 for r in ('marina','gleb','lida','asya'):
  if r in a:a[r]=freeze(pre['actors'][r])
 return a,p

def source_cast(a,caller,person):
 other=('vera'if caller=='denis'else'denis') if caller in ('denis','vera')else None;real={};rows=[]
 cond=lambda ns,v:{'eq':[ns,v]}
 for seat in ('denis','vera'):
  real[seat]=deepcopy(a[seat]);rows.append({'role':seat,'model':V+MODELS[seat]+'.glb','when':{'all':[cond('actor.'+seat,seat),cond('state.'+seat,'healthy')]}})
 for n in ('major','archivist','marina','gleb'):
  real[n]=deepcopy(a[n]);rows.append({'role':n,'model':V+MODELS[n]+'.glb',**({'when':cond('state.'+n,'healthy')}if n in ('marina','gleb')else {})})
 for sub in SURV:
  if other:
   real[sub]=deepcopy(a[caller if sub==person else other]);owner=caller if sub==person else other
  else:
   # In a staff-led line, preserve each relief actor's existing physical spot.
   # Their stable model role is also used by the original decision/audio cue.
   real[sub]=deepcopy(a[sub]);owner=None
  when=cond('actor.'+owner,sub)if owner else {'any':[cond('actor.denis',sub),cond('actor.vera',sub)]};rows.append({'role':sub,'model':V+MODELS[sub]+'.glb','when':{'all':[when,cond('state.'+sub,'healthy')]}})
  if sub in ('asya','lida'):
   bg='support_'+sub;real[bg]=deepcopy(a[sub]);rows.append({'role':bg,'model':V+MODELS[sub]+'.glb','when':{'all':[cond('state.'+sub,'healthy'),{'not':cond('actor.denis',sub)},{'not':cond('actor.vera',sub)}]}})
 return real,rows

def create(root=ROOT,activate=False):
 root=Path(root);gr={};sets=load(root/'art/units/E10.json')['shots'];dm=neutral(root);key='room/field/denis/denis';stem=key.replace('/','_')
 for tag,n1,n2,prev in [('d',1,5,5),('v',2,6,6)]:
  ref=sets[f'E10.S03.P0{prev}'];pre=load(root/ref['clip']);a,p,cam=rv(pre,tag);a,p=clean(a,p,pre);real,cast=source_cast(a,'denis','denis')
  for n,b,e in [(n1,0,12),(n2,30,44.5)]:
   cp=V+f'clips/e10_call_{stem}_{n:02}.json';write(root/cp,dict(version=1,clock='shot',baked=True,duration=e-b,camera=window(cam,b,e),actors=window(real,b,e),props=window(p,b,e)));gr[f'E10.S04.P{n:02}']={key:dict(set='contest_hall',setup='measured',model=V+'e10_competition_hall.glb',dressing={'model':dm},cast=cast,clip=cp)}
 # Solve the grip and cord against this caller’s actual published skeleton; do not touch any other take.
 subprocess.run(['node',str(Path(__file__).with_name('e10_duty_handset.mjs')),str(root.resolve()),'--bake','--rows-stdin'],input=json.dumps(gr),text=True,check=True)
 subprocess.run(['node',str(Path(__file__).with_name('e10_duty_lenses.mjs')),str(root.resolve()),'--rows-stdin'],input=json.dumps(gr),text=True,check=True)
 if activate:install(root,gr)
 return gr
if __name__=='__main__':
 import sys
 create(activate='--activate'in sys.argv)
