"""Four separate households, six new voice-context directions among the approved routes.
Active everyday details; no borrowed face, phone number, address, guessed contact or private prompt.
"""
from pathlib import Path
from math import sin,cos,pi
from e10_family_interiors import room,optical,tube_line,T
from e10_printer_friends import mug
from e09_print_set import ROOT,V
from e02_street_reels import tr,write
from family_call_units import install

def shoe(w,n,x,y,flip):
 w.mat('shoe_canvas','738795',.92,0);w.mat('shoe_sole','abac9b',.94,0);w.mat('shoe_lace','ccc6ae',.95,0)
 # Low canvas shoes with toe, heel cup, stitched eyestays and separate knotted laces.
 rings=[(-.128,.0,.036,.014),(-.107,.046,.048,.025),(-.063,.055,.057,.032),(.014,.047,.069,.047),(.078,.039,.079,.049),(.113,.034,.057,.03),(.125,.0,.046,.015)]
 for (u,r,h,rz),(v,q,k,qz)in zip(rings,rings[1:]):
  for i in range(16):
   a=i*pi/8;b=(i+1)*pi/8;fo=lambda u,r,h,z,t:(x+u,y+r*cos(t)*flip,.852+h+z*sin(t));w.quad(n,'shoe_canvas',fo(u,r,h,rz,a),fo(v,q,k,qz,a),fo(v,q,k,qz,b),fo(u,r,h,rz,b))
  w.box(n,'shoe_sole',(x+(u+v)/2,y,.865),((v-u)*1.02,2*max(.015,r,q),.020))
 for i in range(4):
  u=x-.012+i*.019;w.tube(n,'shoe_lace',(u,y-.027,.949),(u+.013,y+.027,.969),.0025,7);w.tube(n,'shoe_lace',(u,y+.027,.963),(u+.013,y-.027,.956),.0024,7)
 tube_line(w,n,'shoe_lace',[(x+.045,y,.974),(x+.070,y-.038,.948),(x+.084,y-.046,.907),(x+.096,y-.052,.877)],.0024,7)

def timur(w):
 shoe(w,'swim_shoes',-.15,.25,-1);shoe(w,'swim_shoes',.097,.379,1);w.box('swim_towel','family_trim',(.252,.538,.866),(.235,.191,.029))
 for i in range(7):w.box('swim_towel','family_milk',(.16+i*.028,.541,.882),(.004,.164,.002));
 for dx in (-.03,.03):w.tube('swim_goggles','family_trim',(.255+dx,.51,.891),(.255+dx,.51,.901),.025,20)
 tube_line(w,'swim_goggles','rubber',[(.195,.51,.894),(.167,.543,.888),(.198,.562,.888),(.277,.567,.889),(.309,.536,.892),(.311,.509,.894)],.004,8);return { }

def asya(w):
 n='silent_record';w.mat('record_sleeve','8a746b',.94,0);w.mat('record_vinyl','3e4446',.4,.09);w.mat('record_spine','b4a890',.94,0)
 for i in range(3):w.box('records_stack','record_sleeve' if i%2==0 else 'record_spine',(-.045+i*.009,.386-i*.004,.858+i*.005),(.361,.326,.005))
 # The old LP remains in its sleeve: no rotation, simulated playback or unwanted music.
 w.tube(n,'record_vinyl',(-.049,.324,.877),(-.049,.324,.882),.137,48);w.box(n,'record_sleeve',(-.068,.365,.884),(.311,.258,.006));
 for i in range(6):w.box(n,'record_spine',(-.197+i*.009,.37,.889),(.003,.22,.0015));
 w.box(n,'family_milk',(-.010,.283,.889),(.097,.037,.002));w.box('turntable','family_table',(.26,.556,.876),(.260,.158,.044));w.tube('turntable','record_vinyl',(.245,.553,.901),(.245,.553,.906),.064,22);tube_line(w,'turntable','steel',[(.358,.61,.914),(.366,.588,.919),(.364,.54,.921)],.004,7)
 w.box('desk_bookmark','family_trim',(0,0,.001),(.104,.014,.002));return {'desk_bookmark':tr(*[(t,-.179,.227,.885,0,0,3+1.1*sin(t*.54))for t in T])}

def denis(w):
 w.mat('bell_brass','a38d63',.43,.57);w.mat('bell_grip','505955',.91,.03);w.mat('bell_rust','8c7156',.85,.04);n='old_bicycle_bell'
 # A worn, dismounted bell on a folded workshop cloth; its thumb return spring is visible under the dome.
 w.box('bell_cloth','family_trim',(-.058,.308,.865),(.43,.234,.025));w.box('bell_cloth','family_line',(-.202,.309,.880),(.012,.209,.0015));x,y,z=-.077,.31,.878
 for i in range(7):
  a=i*pi/14;b=(i+1)*pi/14;w.tube(n,'bell_brass',(x,y,z+.016+.055*sin(a)),(x,y,z+.016+.055*sin(b)),.088*cos(a),28,r2=max(.003,.088*cos(b)))
 w.tube(n,'bell_grip',(x,y,z+.002),(x,y,z+.014),.087,28);w.tube(n,'steel',(x,y,z+.067),(x,y,z+.077),.011,12);w.tube(n,'bell_rust',(x+.054,y-.043,z+.014),(x+.105,y-.072,z+.017),.006,9);w.box(n,'bell_grip',(x+.11,y-.08,z+.018),(.030,.022,.010));
 for j in range(13):
  a=j*.8;b=(j+1)*.8;w.tube(n,'steel',(x+.055+j*.002,y-.035+.004*cos(a),z+.015+.004*sin(a)),(x+.057+j*.002,y-.035+.004*cos(b),z+.015+.004*sin(b)),.0012,6)
 for i in range(3):w.tube('tools_near_bell','steel',(.18+i*.033,.494,.862),(.21+i*.032,.545,.862),.004,8)
 return {}

def vera(w):
 # Both objects belong to this kitchen. One blue cup is empty; only the other one is warm.
 mug(w,'sister_blue_cup');w.mat('enamel_tea','497393',.32,.11);n='sister_cream_cup';w.mat('sister_ceramic','d7caa8',.36,.06)
 for i in range(24):
  a=i*pi/12;b=(i+1)*pi/12;w.quad(n,'sister_ceramic',(.039*cos(a),.039*sin(a),.0),(.039*cos(b),.039*sin(b),.0),(.048*cos(b),.048*sin(b),.094),(.048*cos(a),.048*sin(a),.094))
 w.tube(n,'tea_inside',(0,0,.074),(0,0,.075),.043,24)
 for i in range(13):
  a=i*pi/13;b=(i+1)*pi/13;w.tube(n,'sister_ceramic',(-.043-.035*sin(a),0,.052+.027*cos(a)),(-.043-.035*sin(b),0,.052+.027*cos(b)),.0052,8)
 for x,y in [(-.195,.295),(.078,.401)]:w.tube('sister_saucers','family_milk',(x,y,.853),(x,y,.859),.078,24)
 # The original mug helper includes liquid in its shared mesh. Remove that one material only for the unoccupied blue cup.
 w.mesh['sister_blue_cup'].pop('tea_inside',None)
 return {'sister_blue_cup':tr((0,-.195,.295,.861),(18,-.195,.295,.861)),'sister_cream_cup':tr((0,.078,.401,.861),(18,.078,.401,.861))}
BUILD={'timur':(timur,(-.04,.31,.923)),'asya':(asya,(-.045,.325,.903)),'denis':(denis,(-.072,.314,.93)),'vera':(vera,(-.073,.354,.919))}
def create(root=ROOT,kin='timur',activate=False):
 root=Path(root);w,ps=room(kin);func,focus=BUILD[kin];ps.update(func(w));dm=V+f'e10_family_{kin}.glb';w.emit(root/dm);gr={}
 for i,seat in enumerate(('denis','vera'),3):
  cp=V+f'clips/e10_family_{kin}_{i:02}.json';write(root/cp,dict(version=1,clock='shot',baked=True,duration=18,camera=optical(kin,seat,focus),actors={},props=ps));gr[f'E10.S04.P{i:02}']={'family/'+kin:dict(set='reading_hall',setup='measured',model=dm,cast=[],clip=cp)}
 if activate:install(root,gr)
 return gr
if __name__=='__main__':
 import argparse
 q=argparse.ArgumentParser();q.add_argument('kin',choices=BUILD);q.add_argument('--activate',action='store_true');args=q.parse_args();create(kin=args.kin,activate=args.activate)
