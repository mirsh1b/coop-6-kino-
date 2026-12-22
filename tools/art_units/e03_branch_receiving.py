"""E03.S02: two causal endings to the same 15-second practical handoff.
Episode clocks, legal responses, and existing world-state predicates stay untouched.
World metres Z up. The authored prop contact coincides with the +4.50s Foley hit.
"""
from e03_court_entry import WORLD
from pathlib import Path
from math import sin,pi
from e03_court_model import Model
from e02_street_reels import ROOT,MODELS,write,rig,rows,tr,hand
from e04_balance import bake
from e04_reels import at
from merge_unit import write as merge

V='assets/visual/'
FIX=(-.52,-1.13,.91)
def dressing(ok,seat):
 m=Model()
 for n,h,r,met in [('zinc','989c91',.49,.62),('rim','4c5956',.63,.40),('rubber','453f3b',.89,.02),('canvas','536a59',.94,0),('wet','374e47',.42,0),('seam','bda77c',.79,0),('oak','c29a6d',.87,0),('grain','896442',.86,0),('mark','407bba',.67,.05)]:m.mat(n,h,r,met)
 n='ramp_trestle';x,y,z=FIX
 # Transport stand on three rubber shoes, with a separate shelf for the equipment case.
 m.box(n,'zinc',(x,y,.46),(.055,.078,.90));m.box(n,'rim',(x,y,.887),(.19,.109,.114))
 for dx,dy in [(-.30,-.24),(.29,-.20),(0,.31)]:
  m.tube(n,'zinc',(x,y,.35),(x+dx,y+dy,.035),.023,12);m.box(n,'rubber',(x+dx,y+dy,.021),(.095,.075,.042))
 for off in (-.22,.22):m.tube(n,'rim',(x,y,.58),(.44+off,-.64,.675),.018,10)
 m.box(n,'oak',(.44,-.64,.685),(.61,.35,.037))
 # A damp stitched clamshell instrument case with corner guards, two catches and a real handle.
 n='ramp_wet_case';m.box(n,'canvas',(0,0,0),(.47,.195,.28));m.box(n,'wet',(0,-.099,-.059),(.45,.005,.107));m.box(n,'rim',(0,-.001,.098),(.473,.199,.014))
 for xx in (-.195,.195):
  for zz in (-.116,.114):m.box(n,'rubber',(xx,0,zz),(.075,.204,.044))
 for xx in (-.117,.117):m.box(n,'zinc',(xx,-.102,.088),(.028,.010,.039))
 for xx in (-.062,.062):m.tube(n,'rim',(xx,0,.138),(xx,0,.205),.010,10)
 m.tube(n,'rubber',(-.068,0,.205),(.068,0,.205),.016,12)
 for i in range(19):m.box(n,'seam',(-.204+i*.022,-.102,-.101),(.009,.004,.003))
 if ok:
  n='ramp_clasp';m.box(n,'zinc',(0,0,0),(.146,.039,.037));m.tube(n,'rim',(-.076,0,0),(-.076,0,.015),.013,10)
  if seat=='d':
   # Two different stripes on the lock face, not HUD or textures granted to the opposite seat.
   for xx,width in [(-.034,.010),(.026,.015)]:m.box(n,'mark',(xx,-.022,0),(width,.009,.038))
 else:
  n='ramp_wood_wedge';p=[(-.089,-.039,-.026),(.088,-.039,-.026),(.088,-.039,.028),(-.089,.039,-.026),(.088,.039,-.026),(.088,.039,.028)]
  for ids in [(0,2,1),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)]:m.mesh[n]['oak'].face([p[i] for i in reversed(ids)])
  m.box(n,'grain',(.050,-.040,-.009),(.049,.003,.004))
  if seat=='d':
   for xx in (-.037,.016):m.box('ramp_trestle','mark',(x+xx,y-.056,z-.008),(.008,.003,.037))
 return m

def physical(ok):
 # Everyone starts with the same case on a real shelf; each route ends at a different side of the arch.
 c=rows((0,.44,-.64,.844),(4.5,.44,-.64,.844),(5.5,.44,-.64,.844),
        (6.1,.46,-.62,.873),(6.7,.50,-.59,.929),(7.5,.56,-.52,.940))
 if ok:c+=rows((9.1,.77,-.30,.905),(10.8,1.18,.13,.913),(12.3,1.46,.60,.899),(13.7,1.70,1.06,.821),(14.6,1.74,1.12,.808),(15,1.74,1.12,.808))
 else:c+=rows((9.1,.46,-.22,.917),(10.8,.26,.23,.885),(12.3,.10,.64,.895),(13.7,-.02,1.02,.824),(14.6,-.015,1.08,.801),(15,-.015,1.08,.801))
 # Items carried by earlier actors have physical parking positions, never phantom meshes at origin.
 props={'court_bundle':tr((0,-2.16,1.41,.57),(15,-2.16,1.41,.57)), 'court_deck':tr((0,-3.15,2.77,.061),(15,-3.15,2.77,.061)), 'court_register':tr((0,-1.04,1.72,.51,-86),(15,-1.04,1.72,.51,-86)), 'ramp_wet_case':tr(*c)}
 if ok:
  clasp=rows((0,-.52,-1.226,1.011,0,0,-13),(2.4,-.52,-1.226,1.011,0,0,-13),(3.8,-.52,-1.21,.965,0,0,-8),(4.33,-.52,-1.202,.934,0,0,-4),(4.5,-.52,-1.201,.913,0,0,0),(4.64,-.52,-1.201,.913,0,0,0),(15,-.52,-1.201,.913,0,0,0));props['ramp_clasp']=tr(*clasp)
 else:
  # At release the block has actual free-fall, contact and a small returning bounce.
  wedge=rows((0,-.52,-1.204,.914),(3.8,-.52,-1.204,.914),(4.075,-.535,-1.220,.914))
  for i in range(1,18):
   f=i/17;t=4.075+.425*f;wedge.append([round(t,5),-.535-.135*f,-1.220-.105*f,.914-(.914-.027)*f*f,0,0,19*f])
  for i in range(1,7):
   f=i/6;wedge.append([round(4.5+.12*f,5),-.670-.024*f,-1.325-.014*f,.027+.0175*4*f*(1-f),0,0,19+7*f])
  wedge+=rows((4.84,-.707,-1.345,.027,0,0,28),(15,-.707,-1.345,.027,0,0,28));props['ramp_wood_wedge']=tr(*wedge)
 # The near mover only reaches into the trestle from the back, outside the detail lens.
 actors={}
 def person(n,path,neck,spine=None):actors[n]=rig(path,neck,spine);return actors[n]
 tech=person('adulta',[(0,-.65,-.42,168),(2.5,-.62,-.54,169),(4.4,-.64,-.64,168),(5.4,-.64,-.64,161),(7,-.81,-.43,119),(9.5,-.94,-.24,64),(15,-.95,-.20,75)],[(0,10,8,0),(2.5,23,2,2),(4.5,31,-5,-1),(6.8,3,16,0),(10,10,-10,1),(15,6,6,0)],[(0,2,0,-1),(3.4,6,1,-1),(4.5,10,2,-1),(5.7,5,0,0),(8,1,0,0),(15,0,1,0)])
 target=( -.52,-1.201,.913) if ok else (-.52,-1.14,.905)
 hand(tech,'r',rows((0,-.70,-.55,.91,0),(2.6,-.55,-.91,1.02,.72),(3.70,-.52,-1.18,.97,1),(4.33,-.52,-1.20,.94,1),(4.50,*target,1),(4.77,*target,1),(5.65,-.62,-.85,.94,.18),(7,-.75,-.51,1.01,0),(15,-.94,-.29,1,0)),rows((0,.08),(3.8,.77),(4.59,.86),(5.60,.14),(15,.04)))
 carrier='anton' if ok else 'marina'
 cp=[(0,.64,-.03,168),(3.35,.67,-.04,166),(5.50,.66,-.08,166)]
 for row in c[3:]:t,x,y,z=row;cp.append((t,x+.19,y+.40,161 if t<8 else (125 if ok else -146)))
 carry=person(carrier,cp,[(0,6,-6,0),(3.0,12,10,1),(5.55,26,3,-2),(7.6,11,-7,0),(10,2,15,-1),(14.6,14,-4,1),(15,12,-4,1)])
 ht=[]
 for t in sorted({r[0] for r in c}|{1.6,3.8,5.25}|{i/8 for i in range(121)}):
  x,y,z=at(c,t)[:3];wt=0 if t<3.8 else .25 if t<5.25 else 1
  ht.append([t,x+.005,y,z+.204,wt])
 hand(carry,'r',ht,rows((0,.1),(3.7,.12),(5.45,.82),(14.7,.82),(15,.80)))
 if ok:
  person('marina',[(0,.81,.98,-61),(3.2,.81,1.01,-60),(5.5,.87,1.27,-31),(9.2,.98,1.76,-61),(12.5,.78,2.28,13),(15,.69,2.40,-13)],[(0,5,-12,0),(4.3,14,16,0),(8.2,6,6,0),(11,4,-18,1),(15,6,1,0)])
 else:
  anton=person('anton',[(0,-.03,-.39,-127),(3.70,-.07,-.45,-128),(4.62,-.13,-.65,-121),(5.30,-.16,-.71,-131),(10,-.18,-.71,-132),(13,-.18,-.67,-126),(15,-.17,-.65,-125)],[(0,5,10,0),(3.9,19,0,-3),(4.59,32,-4,0),(5.5,13,5,0),(10.4,8,-2,0),(15,14,4,1)],[(0,0,0,0),(4.20,3,-3,1),(4.7,10,-7,1),(11,6,-4,0),(15,4,0,0)])
  hand(anton,'l',rows((0,-.15,-.63,.92,0),(3.9,-.24,-.81,1.03,0),(4.58,-.41,-1.04,.846,.88),(4.90,-.46,-1.11,.842,1),(13,-.46,-1.11,.842,1),(15,-.46,-1.11,.842,1)),rows((0,.06),(4.6,.33),(13,.37),(15,.35)))
 for a in actors.values():bake(a,15)
 return actors,props

def cameras(ok):
 end=(1.74,1.12,.93) if ok else (-.015,1.08,.93)
 d=[[0,-2.44,-3.03,1.36,-.40,-1.04,.97,42],[1.8,-2.11,-2.76,1.27,-.49,-1.05,.95,39],[3.3,-1.35,-2.34,1.14,-.51,-1.13,.95,34],[4.30,-1.12,-1.98,1.07,-.52,-1.19,.945,31]]
 if ok:d += [[4.64,-1.10,-1.94,1.06,-.52,-1.19,.915,31],[6.8,-1.12,-2.00,1.12,-.49,-1.12,.94,34],[8.8,-1.65,-2.41,1.31,-.28,-.89,1.06,38]]
 else:d += [[4.66,-1.22,-2.05,.87,-.67,-1.32,.19,32],[5.60,-1.27,-2.00,.72,-.70,-1.32,.056,32],[7.1,-1.32,-2.06,.73,-.65,-1.29,.17,34],[8.8,-1.65,-2.41,1.31,-.34,-.98,1.06,38]]
 d += [[11.3,-1.90,-2.49,1.45,-.04,-.48,1.16,40],[15,-2.00,-2.16,1.45,.08,.19,1.16,42]]
 v=[[0,2.61,-2.95,1.48,.46,-.47,.99,43],[2.5,2.43,-2.77,1.49,.52,-.43,1.10,41],[4.5,2.32,-2.46,1.43,.44,-.54,1.02,40],[6.2,2.15,-2.13,1.35,.47,-.59,.92,38],[7.6,1.96,-1.98,1.30,.52,-.51,1.02,38],[9.2,2.10,-1.82,1.36,.63 if ok else .40,-.15,1.10,40],[11.3,2.44,-1.47,1.48,1.30 if ok else .24,.34,1.09,39],[13.2,2.46 if ok else 1.65,-1.02,1.36,end[0],end[1]-.16,1,38],[15,2.46 if ok else 1.65,-.98,1.35,*end,38]]
 return d,v

def create(root=ROOT):
 root=Path(root);grants={}
 for ok,base in [(True,1),(False,3)]:
  cast,props=physical(ok)
  for letter,cam,n in zip('dv',cameras(ok),(base,base+1)):
   ident=f'E03.S02.P{n:02}';clip=V+f'clips/ce03s02p{n:02}.json';dress=V+f'e03_s02_{"latched" if ok else "wedge"}_{letter}.glb'
   dressing(ok,letter).emit(root/dress);write(root/clip,dict(version=1,clock='shot',baked=True,duration=15,camera=cam,actors=cast,props=props))
   grants[ident]=dict(set='courtyard',setup='measured',model=WORLD,dressing={'model':dress},cast=[dict(role=r,model=V+MODELS[r]+'.glb') for r in cast],clip=clip)
 merge(root,'E03',dict(schema=1,shots=grants),grants,replace=True)
if __name__=='__main__':create()
