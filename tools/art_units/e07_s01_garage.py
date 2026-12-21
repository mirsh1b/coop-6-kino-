"""Parking bay E07.S01.P17/18; add the existing unbranded car with car assembly script."""
from pathlib import Path
from math import degrees
import argparse,random
from e09_print_set import model,painted,face,top
from e04_score import rows
from e04_final_tracks import xform
from e04_balance import bake
from e05_s04_transfer_open import stance,hands,write,ROOT,V,O
from merge_unit import write as merge
D,VV,G='denis','vera','gleb'
def bay(root):
 w=model()
 for n,col,r,m in [('garage_cement','888982',.84,0),('garage_green','596961',.78,0),('garage_salt','a8a49a',.91,0),('garage_red','9e6142',.74,0),('garage_line','c5ae6c',.84,0),('garage_tape','aeb8a9',.64,.015),('garage_tiretrace','59594e',.86,0),('garage_safety','c99442',.58,.12),('garage_reflector','dce5d8',.32,.68)]:w.mat(n,col,r,m)
 r=random.Random(1376);n='garage_bay';B=lambda m,p,s:w.box(n,m,p,s)
 B('garage_cement',(0,-.29,-.064),(11.8,18.3,.127))
 for i,x in enumerate((-5.6,-2.8,0,2.8,5.60)):
  for j in range(10):
   y=-8.0+j*1.6;B(('garage_green','garage_cement','garage_salt')[1 if (i+j*3)%11 else 0],(x,y,-.021),(2.791,1.591,.041))
 B('garage_cement',(0,7.17,1.71),(11.36,.27,3.43));B('garage_green',(0,7.006,.523),(11.3,.077,1.04))
 for x in (-5.58,5.58):
  B('garage_cement',(x,.44,1.74),(.27,13.43,3.48));B('garage_green',(x-(.148 if x>0 else -.148),.41,.532),(.055,13.51,1.064))
  for j in range(7):
   y=-5.51+j*1.91;B('darkmetal',(x*.967,y,1.647),(.20,.29,3.284))
  for y in (-2.67,1.34,4.87):
   for j in range(4):B('garage_red',(x*.966,y,.205+j*.14),(.025,.34,.047))
 for x in (-2.46,2.46):B('garage_cement',(x,-6.27,1.66),(.556,.894,3.32))
 B('garage_cement',(0,-6.26,3.35),(5.11,.90,.38))
 B('garage_cement',(0,.52,3.37),(11.42,13.43,.18))
 for j in range(8):
  y=-5.87+j*1.68;B('darkmetal',(0,y,3.227),(11.21,.13,.16))
  if j%2==0:
   for x in (-2.29,1.71):
    B('steel',(x,y+.24,3.115),(1.78,.179,.088));B('garage_reflector',(x,y+.243,3.061),(1.68,.112,.03))
 for j in range(21):
  y=-6.66+j*.519
  for x in (-1.18,1.18):
   B('garage_line',(x+.007*sinx(j),y,.006),(.046,.438,.005))
  for x in (-.87,.87):
   B('garage_tiretrace',(x+r.uniform(-.041,.041),y+r.uniform(-.14,.14),.001),(.050+r.uniform(0,.097),.15+r.uniform(0,.3),.0025))
 # Coarse vent banks, a flexible conduit, both role identifiers on wholly separate dressing models.
 for x in (-3.81,3.78):
  B('darkmetal',(x,6.85,2.37),(1.383,.15,.687))
  for j in range(13):B('steel',(x,6.76,2.08+j*.048),(1.30,.079,.026))
  w.tube(n,'steel',(x,6.86,.94),(x,6.86,2.04),.036,12);w.tube(n,'steel',(x,6.86,2.72),(x,6.86,3.21),.036,12)
 for x in (-3.65,3.66):
  B('darkmetal',(x,3.93,.464),(1.21,.81,.931));B('oak',(x,3.94,.97),(1.28,.88,.067))
  for j in range(6):
   z=.15+j*.129;B('garage_green',(x,3.511,z),(1.046,.029,.10));B('steel',(x,3.487,z+.016),(.20,.031,.023))
 # Protected daylit skylight band and yellow abrasion strips at mid gate.
 B('window',(0,6.95,2.84),(2.36,.047,.59))
 for x in (-1.18,-.60,0,.60,1.18):B('steel',(x,6.912,2.84),(.039,.081,.651))
 for x in (-1.78,1.77):
  w.tube(n,'garage_safety',(x,-2.61,.0),(x,-2.61,.86),.059,18)
  w.tube(n,'darkmetal',(x,-2.61,.66),(x,-2.61,.75),.060,18)
 for j in range(7):
  y=-1.52+j*.57;w.box(n,'steel',(-3.321,y,.003),(.199,.52,.008))
  for i in range(6):w.box(n,'darkmetal',(-3.319,y-.208+i*.075,.009),(.156,.026,.004))
 w.box('garage_pass','garage_tape',(0,0,0),(.31,.081,.014));painted(w,'garage_temp_pass',[('ВРЕМЕННЫЙ ОСМОТР',25)],('cac6ac','344546'),(350,48))
 top(w,'garage_pass','garage_temp_pass',0,0,.0078,.30,.075)
 # Sealed tag bridges the lid seam while the glass remains independently reflective.
 w.box('garage_seal','garage_tape',(0,0,0),(.106,.132,.004));w.box('garage_seal','garage_red',(0,0,.003),(.079,.003,.001))
 for j in range(5):w.box('garage_seal','type',(-.024+j*.012,-.039,.003),(.006,.021,.0007))
 w.emit(root/(V+'e07_garage_bay.glb'))
def sinx(j):
 from math import sin
 return sin(j*12.101)
def local(root,seat):
 w=model();n='garage_ref_d' if seat==D else 'garage_ref_v';w.mat('clip','899391',.49,.62)
 if seat==D:
  # Public inspection record with a seat-local still only of packing tape (not the opposite worksheet).
  w.box(n,'darkmetal',(-2.086,1.03,1.14),(.455,.071,.314));painted(w,'garage_d_record',[('СНИМОК СТОЯНКИ',31),('ПЛОМБА / ЛИСТ 06',26)],('a9ae9e','314b4a'),(420,151));face(w,n,'garage_d_record',-2.085,.990,1.145,.414,.272)
 else:
  w.box(n,'darkmetal',(2.30,.75,1.14),(.52,.08,.381));painted(w,'garage_v_record',[('ЖУРНАЛ',32),('ВЕНТИЛЯЦИЯ • № 42',24)],('bdbd9f','344c45'),(450,164));face(w,n,'garage_v_record',2.30,.705,1.145,.484,.344)
 for s in (-1,1):
  x=(-2.086 if seat==D else 2.30)+s*.18;y=1.03 if seat==D else .75
  w.tube(n,'clip',(x,y,1.02),(x,y,.0),.014,10)
 path=V+'e07_garage_'+seat[0]+'_local.glb'
 w.emit(root/path);return path
def motion():
 w={}
 roots={D:[(0,-2.83,-4.05,100),(2.1,-2.82,-3.95,101),(4.33,-2.62,-3.34,74),(6.16,-2.39,-2.60,48),(7.81,-2.16,-2.06,54),(9.05,-1.89,-1.60,61),(10.32,-1.56,-1.51,80),(11.79,-1.42,-.98,107),(13.51,-1.55,-.45,102),(16,-1.67,-.29,99)],
  VV:[(0,2.50,-3.72,-87),(2.20,2.51,-3.75,-93),(4.51,2.38,-3.51,-62),(6.35,2.26,-2.45,-51),(7.75,2.20,-1.680,-53),(9.20,2.26,-.799,-61),(10.55,2.36,-.084,-37),(11.72,2.10,.176,-12),(13.76,2.07,.227,-9),(16,2.11,.29,-14)],
  G:[(0,2.63,3.25,-137),(2.23,2.64,3.17,-137),(4.88,2.53,3.00,-134),(7.03,2.37,2.94,-112),(9.35,2.15,2.64,-106),(11.15,1.79,2.36,-106),(13.55,1.66,2.19,-105),(16,1.66,2.19,-101)]}
 for i,(r,pts) in enumerate(roots.items()):
  w[r]=stance(r,pts,[(0,1,7-i*4,0),(3.3,1,6,0),(6.21,6,-6,1),(9.16,15,2-i,0),(11.72,17,5,0),(13.5,12,8,-1),(16,9,2,0)],[(0,2,0,0),(7.44,6,0,0),(10.76,9,1,0),(13.4,6,-1,0),(16,2,0,0)],[(0,0),(7.55,-.015),(10.13,-.04),(14.6,-.012),(16,0)])
  w[r].pop('costume',None)
  bake(w[r],16)
 hands(w[D],'l',[(0,-2.66,-3.98,1.11,.3,.11),(4,-2.59,-3.27,1.13,.37,.11),(7.21,-2.110,-2.19,1.13,.53,.13),(9.41,-1.53,-1.37,1.10,.74,.15),(10.42,-1.249,-1.151,1.05,.86,.12),(11.31,-1.261,-1.280,1.08,.82,.16),(12.47,-1.316,-.75,1.09,.58,.13),(16,-1.46,-.20,1.01,.31,.10)])
 hands(w[VV],'r',[(0,2.28,-3.60,1.12,.28,.14),(4.20,2.19,-3.36,1.10,.24,.14),(8.64,2.08,-1.29,1.12,.52,.16),(10.05,2.29,-.047,1.16,.71,.13),(11.52,2.303,.606,1.08,.98,.14),(12.45,2.311,.698,1.14,1,.18),(14.29,2.31,.696,1.20,1,.18),(16,2.22,.47,1.102,.67,.13)])
 hands(w[G],'r',[(0,2.47,3.18,1.084,.24,.11),(3.5,2.46,3.02,1.11,.34,.13),(6.43,2.32,2.93,1.23,.57,.13),(9.1,2.02,2.53,1.18,.59,.14),(12.13,1.54,2.14,1.08,.38,.12),(16,1.54,2.13,1.006,.25,.13)])
 car=[(0,-5.43),(1.25,-4.78),(2.41,-3.63),(3.32,-2.69),(4.54,-1.52),(5.3,-.56),(6.17,.23),(6.82,.51),(7.49,.58),(16,.58)]
 driver=stance('driver',[(t,.405,y+.053,180)for t,y in car],[(0,1,-9,0),(2.65,3,7,0),(7.7,4,-3,1),(14,10,-10,0),(16,7,3,0)],[(0,4,0,0),(6.1,4,0,0),(7.65,7,1,1),(16,3,0,0)],[(0,-.489),(7.25,-.489),(7.71,-.478),(16,-.489)])
 driver['feet']={s:rows(*[(t,.405+i*.123,y+.75,.383)for t,y in car]) for s,i in [('l',-1),('r',1)]}
 for s,i in [('l',-1),('r',1)]:
  from e04_reels import at
  hands(driver,s,[(t,.405+i*.133,at(car,t)[0]+.373,.906,1,.54) for t in (j/10 for j in range(161))])
 driver['costume']='everyday';w['driver']=driver
 p={'garage_car':xform(O,*[(t,0,y,0,0,0,180) for t,y in car]),
  'garage_pass':xform(O,*[(t,0,y+.826,.815,59,0,180)for t,y in car]),
  'garage_seal':xform(O,*[(t,-.36,y-1.835,.946,0,0,180)for t,y in car])}
 # Each tyre moves by the integrated travel distance, not time or screen FPS. Parent already follows the chassis.
 for i in range(4):p['garage_wheel'+str(i)]=xform(O,*[(t,0,0,0,-degrees((y-car[0][1])/.33),0,0)for t,y in car])
 return w,p
def garage(root=ROOT,activate=False):
 root=Path(root);bay(root);a,p=motion();g={}
 d=((0,-4.33,-5.59,1.97,-.37,-3.86,1.01,39),(3.0,-4.04,-4.21,1.79,-.08,-2.43,.93,38),(4.75,-3.88,-3.07,1.65,-.08,-.90,.89,40),(6.71,-3.71,-2.73,1.55,-.22,-1.14,.90,39),(8.74,-2.93,-2.254,1.42,-.48,-1.163,.95,43),(10.54,-2.23,-2.60,1.29,-.36,-1.255,.95,44),(12.16,-2.85,-1.808,1.56,-1.18,-.10,.92,47),(14.02,-3.07,-1.251,1.70,-1.67,.644,1.08,44),(16,-3.05,-1.238,1.68,-1.67,.688,1.10,42))
 v=((0,4.27,-4.84,1.84,.105,-3.852,.93,38),(3.35,4.18,-3.19,1.71,.19,-2.42,1.00,39),(5.44,4.10,-2.31,1.64,.41,-.46,1.04,40),(7.71,3.54,-1.981,1.56,.90,.75,1.05,40),(9.45,3.22,-1.229,1.59,1.04,.81,1.07,44),(11.20,3.09,-1.04,1.48,2.21,.651,1.09,44),(13.13,3.98,-.40,1.60,2.27,.703,1.11,42),(14.73,3.98,-.41,1.60,2.27,.704,1.12,42),(16,2.96,-.901,1.50,2.15,.85,1.13,40))
 for i,s in enumerate((D,VV)):
  fp=V+f'clips/e07_garage_{s[0]}.json'
  write(root/fp,{'version':1,'clock':'shot','baked':True,'duration':16,'actors':a,'props':p,'camera':rows(*(d,v)[i])})
  g[f'E07.S01.P{17+i}']={'set':'e07_garage','setup':'measured','model':V+'e07_garage.glb','cast':[{'role':r,'model':V+f'actor{k:02}.glb',**({'when':{'eq':['state.'+r,'healthy']}} if r in (D,VV) else {})} for r,k in [(D,1),(VV,2),(G,11),('driver',4)]],'dressing':{'model':local(root,s)},'clip':fp}
 if activate:merge(root,'E07',{'schema':1,'shots':g},list(g),replace=True)
 return g
if __name__=='__main__':
 arg=argparse.ArgumentParser();arg.add_argument('--root',type=Path,default=ROOT);arg.add_argument('--activate',action='store_true');q=arg.parse_args();garage(q.root,q.activate)
