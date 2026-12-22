"""Small physical composing / paper-drying annexes behind nine restored lights.
No billboard/window picture. All play, cameras, actor and private prop tracks are unchanged.
"""
import json,struct
from math import cos,sin,pi
from e03_court_model import align
def finish(path):
 raw=path.read_bytes();n=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+n]);buffer=raw[28+n:]
 glass=next(m for m in g['materials'] if m.get('name')=='clear_glass')
 glass['alphaMode']='BLEND';glass['doubleSided']=True;glass['pbrMetallicRoughness']['baseColorFactor'][3]=.085
 b=align(json.dumps(g,ensure_ascii=False,separators=(',',':')).encode(),b' ');path.write_bytes(struct.pack('<III',0x46546c67,2,28+len(b)+len(buffer))+struct.pack('<I4s',len(b),b'JSON')+b+struct.pack('<I4s',len(buffer),b'BIN\0')+buffer)
def architecture(w):
 for name,c,r,m in [('clear_glass','9fc4c0',.18,.12),('press_green','516963',.59,.22),('oxide','934f35',.72,.05),('pulp','d4c199',.92,0),('rail','748087',.42,.51),('brass','a38d55',.53,.39),('lime','a6a99b',.93,0)]:
  w.mat(name,c,r,m)
 wall='handoff_back_wall';inside='annex_letterpress';storage='annex_paper_store'
 # u is horizontal along the relevant facade; d grows from the old working
 # room into the annex. Datum is the original interior face (unchanged sill).
 for east,centres,half,u0,u1,base,height in [(False,(-4.45,-2.47,-.5,1.6,3.55,5.03),.49,-5.88,5.88,1.255,2.565),(True,(-3.31,-.92,1.42),.68,-4.18,3.35,1.22,2.68)]:
  P=lambda u,d,z:(5.69+d,u,z) if east else(u,-4.085-d,z)
  def box(n,m,u,d,z,du,dd,dz):w.box(n,m,P(u,d,z),(dd,du,dz)if east else(du,dd,dz))
  def tube(n,m,a,b,r,v=9):w.tube(n,m,P(*a),P(*b),r,v)
  box(wall,'plaster',(u0+u1)/2,.098,base/2,u1-u0,.185,base)
  box(wall,'plaster',(u0+u1)/2,.098,(3.10+height)/2,u1-u0,.185,3.10-height)
  end=u0
  for u in centres:
   if u-half>end:box(wall,'plaster',(u-half+end)/2,.098,(base+height)/2,u-half-end,.185,height-base)
   end=u+half
   # Narrow steel sections around genuine openings; no dark back plate.
   for edge in (-1,1):
    box(wall,'darkmetal',u+half*edge,0,(height+base)/2,.035,.057,height-base+.06)
    box(wall,'darkmetal',u,0,base if edge<0 else height,2*half,.061,.036)
   for j in range(1,4 if east else 3):
    divisions=4 if east else 3;box(wall,'darkmetal',u-half+2*half*j/divisions,-.018,(base+height)/2,.018,.032,height-base)
   box(wall,'nickel',u,-.030,base+.49*(height-base),2*half,.035,.024)
   box(wall,'clear_glass',u,.026,(height+base)/2,2*half-.035,.008,height-base-.04)
   box(wall,'oak',u,-.061,base-.009,2*half+.082,.167,.044)
  if u1>end:box(wall,'plaster',(end+u1)/2,.098,(height+base)/2,u1-end,.185,height-base)
  box(wall,'tile',(u0+u1)/2,-.018,.402,u1-u0,.025,.804)
  box(wall,'darkmetal',(u0+u1)/2,-.042,.82,u1-u0,.035,.030)
  deep=1.46 if east else 1.91
  box(wall,'lime',(u0+u1)/2,deep,1.55,u1-u0,.085,3.1)
  box(wall,'tile',(u0+u1)/2,deep/2,.016,u1-u0,deep,.037)
  box(wall,'darkmetal',(u0+u1)/2,deep/2,3.02,u1-u0,deep,.065)
  # Roof/wall beams, extraction duct and suspended industrial shades.
  tube(wall,'rail',(u0,deep-.12,2.46),(u1,deep-.12,2.46),.055,12)
  for k,u in enumerate(centres):
   box(wall,'darkmetal',u-.32,deep-.065,1.50,.057,.12,3.0)
   if k%2==0:
    tube(wall,'ink',(u,.81,2.96),(u,.81,2.39),.015)
    w.tube(inside,'press_green',P(u,.81,2.40),P(u,.81,2.24),.03,14,.177)
    box(inside,'pulp',u,.81,2.228,.245,.21,.014)
   if east:continue # An actual pre-existing press and sorting cases live here; keep their coordinates.
   if not east and k in (0,2,4): # cast-iron printer with a real spoked flywheel and feed table
    box(inside,'press_green',u+.035,.88,.755,1.01,.67,1.40)
    box(inside,'ink',u,.89,1.42,1.13,.77,.13)
    for dx in (-.38,.38):box(inside,'press_green',u+dx,1.02,1.67,.11,.29,.55)
    for z,rad in ((1.55,.09),(1.72,.081),(1.87,.088)):
     tube(inside,'oxide' if z==1.72 else 'ink',(u-.39,.92,z),(u+.39,.92,z),rad,14)
    box(inside,'brass',u,.644,1.52,.68,.44,.031)
    centre=(u-.29,.54,1.30);rad=.32
    for j in range(16):
     a=j*2*pi/16;b=(j+1)*2*pi/16
     ca=(centre[0]+rad*cos(a),centre[1],centre[2]+rad*sin(a));cb=(centre[0]+rad*cos(b),centre[1],centre[2]+rad*sin(b))
     tube(inside,'oxide',ca,cb,.021,7)
     if j%2==0:tube(inside,'rail',centre,ca,.012,6)
    tube(inside,'rail',(u-.29,.48,1.30),(u-.29,.73,1.30),.032,12)
   else: # open case, type cabinets, a paper roll sitting in a cradle
    for ex in (-.43,.43):
     for de in (.78,1.23):box(storage,'oak',u+ex,de,1.12,.049,.048,2.15)
    for z in (.47,.86,1.24,1.62,2.04):
     box(storage,'oak',u,1.005,z,.93,.53,.043)
    for j,z in enumerate((.52,.91,1.29)):
     width=.59+(k+j)%3*.07;box(storage,'pulp',u-.032,1.0,z,width,.375,.078)
     for dx in (-.13,.15):box(storage,'ink',u+dx,.808,z,.030,.003,.075)
    for j in range(4):box(storage,'oxide' if j==2 else 'press_green',u-.276+.171*j,1.07,1.78,.108,.284,.254)
    tube(storage,'pulp',(u-.32,.91,2.18),(u+.29,.91,2.18),.114,14)
    tube(storage,'ink',(u-.337,.91,2.18),(u-.321,.91,2.18),.037,10)
 # Preserve the physical equipment established in the adjoining scene, not
 # fake counterparts or a second set of mullions in front of our openings.
 from e09_threshold_pressroom import stock
 old_east=stock();keep=('r10_press_proof_press','r10_press_cases')
 for name in keep:w.mesh[name]=old_east.mesh[name]
 w.mats.update({m:old_east.mats[m] for name in keep for m in old_east.mesh[name]})
 # West wall at the dispatch counter: a bolted drying rack occupies the
 # previously blank background, never the walkable area or the actor/desk.
 n='annex_proof_dryer'
 for y in (-2.65,-1.47,-.26,.91):
  for vy in (-.48,.48):w.box(n,'press_green',(-5.43,y+vy,1.23),(.103,.058,2.44))
  for z in (.42,.87,1.33,1.79,2.26):
   w.box(n,'rail',(-5.32,y,z),(.32,1.035,.035))
   w.box(n,'oak',(-5.31,y,z+.024),(.28,.99,.017))
  for k in range(3):
   w.box(n,'pulp',(-5.305,y+.039*(-1)**k,.94+.455*k),(.262,.78-k*.11,.075))
  w.tube(n,'brass',(-5.30,y-.51,2.42),(-5.30,y+.51,2.42),.021,10)
