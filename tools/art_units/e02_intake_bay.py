"""Neutral public intake bay. Same municipal fixtures as the first duty room; no baked evidence or guest.
One receiving table belongs to the role-scoped dressing, not the set. All dimensions in metres."""
import io,math,random
from pathlib import Path
from PIL import Image,ImageDraw
from e03_court_model import Model,texture_from_set
ROOT=Path(__file__).resolve().parents[2]
def room():
 w=Model();w.maps.update(render=texture_from_set('plaster-albedo'),wood=texture_from_set('oak-albedo'))
 for k,h,r,m,t in [('paint','d1cbc0',.86,0,'render'),('oak','c2a982',.65,0,'wood'),('green','71857d',.56,0,None),('joint','716f67',.90,0,None),('tile','b0a999',.81,0,None),('dark','474945',.54,.12,None),('chrome','aba99d',.32,.68,None),('rubber','535855',.85,0,None),('glass','809b9b',.21,.43,None),('cream','c3bca9',.71,0,None),('lamp','efe2b3',.27,0,None),('mail','b09c77',.86,0,None),('water','9daba6',.22,.18,None)]:w.mat(k,h,r,m,t)
 B=w.box;T=w.tube
 # Ordinary shared bones of the office. Not the earlier printer desk that occupies the same coordinates.
 B('public_floor','joint',(.02,.85,-.056),(9.05,9.12,.11))
 for i in range(-6,7):
  for j in range(-4,9):B('terrazzo','tile',(i*.69,j*.69,-.003),(.685,.685,.013))
 B('side_wall','paint',(-4.46,.75,1.53),(.20,8.7,3.06))
 for x,width in [(-3.87,.98),(.19,1.50),(3.45,2.38)]:B('return_wall','paint',(x,3.72,1.53),(width,.21,3.06))
 for x,width in [(-2.01,2.79),(1.60,1.27)]:
  B('window_header','paint',(x,3.72,2.94),(width,.22,.24));B('sill_wall','green',(x,3.72,.59),(width,.21,1.18));B('sills','cream',(x,3.64,1.18),(width+.04,.28,.05))
  for j in range(3):
   xx=x-width/2+(j+.5)*width/3;B('frosted','glass',(xx,3.714,2.0),(width/3-.030,.021,1.54));B('glazing_slats','chrome',(xx+width/6-.006,3.67,2.0),(.032,.077,1.66))
  for zz in (1.22,2.40,2.79):B('glazing_slats','chrome',(x,3.67,zz),(width,.077,.037))
 for x,width in [(-3.9,.98),(.17,1.48),(3.4,2.39)]:
  B('wall_guard','green',(x,3.608,.64),(width,.044,1.28));B('kickplate','rubber',(x,3.581,.063),(width,.033,.116));B('border','chrome',(x,3.58,1.28),(width,.026,.032))
 # Shallow public document boxes and a low radiator. No legible story words in this common GLB.
 B('rear_counter','oak',(-2.11,3.07,.812),(2.24,.55,.062))
 for xx in (-3.10,-1.15):
  for yy in (2.845,3.30):B('tubes','chrome',(xx,yy,.397),(.049,.053,.794))
 for i in range(7):
  x=-3.07+i*.24;B('public_trays','green',(x,3.11,.856),(.226,.294,.024))
  for yy in (2.97,3.25):B('public_trays','green',(x,yy,.89),(.226,.013,.081))
  for xx in (x-.104,x+.104):B('public_trays','green',(xx,3.11,.89),(.014,.29,.081))
  if i%2:B('blank_files','mail',(x,3.10,.878),(.174,.236,.018))
 for z in (.29,.71):T('heat_pipe','chrome',(-.52,3.44,z),(1.16,3.44,z),.019)
 for j in range(17):B('heater_fins','cream',(-.43+j*.085,3.39,.52),(.055,.122,.56))
 # Original fixtures are positioned at the actual common light rig's metres.
 for x,y,z in [(-3.13,2.53,1.22),(-1.27,2.02,1.46)]:
  T('task_stem','dark',(x,y+.17,.86),(x,y+.17,z+.06),.010);T('task_stem','chrome',(x,y+.17,z+.06),(x,y,z+.064),.011)
  B('practical','green',(x,y,z+.053),(.161,.122,.074));B('practical_diffuser','lamp',(x,y,z+.012),(.136,.102,.008))
 B('strip_can','green',(-.62,.12,2.828),(.17,.95,.083));B('strip_lens','lamp',(-.62,.12,2.781),(.134,.91,.016))
 # Period hardware and handwriting-free numbered pigeonhole tabs in the far soft middle ground.
 for j in range(3):
  B('mailrack','oak',(2.79,3.49,1.05+j*.23),(1.04,.285,.032))
  for i in range(5):B('mail_sep','cream',(2.28+i*.25,3.48,1.16+j*.23),(.022,.258,.21))
 B('clock_body','green',(.23,3.58,2.35),(.49,.08,.46));B('clock_face','cream',(.23,3.525,2.35),(.434,.026,.403))
 for j in range(12):
  q=j*math.pi/6;T('clock_ticks','dark',(.23+.175*math.sin(q),3.507,2.35+.175*math.cos(q)),(.23+.150*math.sin(q),3.507,2.35+.150*math.cos(q)),.0052,6)
 T('clock_hands','dark',(.23,3.501,2.35),(.13,3.501,2.42),.006);T('clock_hands','dark',(.23,3.5,2.35),(.283,3.5,2.21),.0042)
 # A few broken droplets left at the edge where visitors walk; none lie under the table legs.
 rr=random.Random(236)
 for i in range(24):
  x=rr.uniform(.65,1.35);y=rr.uniform(-1.0,1.4);rrx=rr.uniform(.008,.028)
  T('floor_drop','water',(x,y,.004),(x,y,.0047),rrx,9)
 return w
if __name__=='__main__':room().emit(ROOT/'assets/visual/e02_intake_bay.glb')
