"""Printed labels are non-secret. Same quay, boarding insert and props across both lenses.
E06.S05 15–34s, R3 only. Radio performer stays offscreen in the canonical recording."""
from pathlib import Path
from copy import deepcopy
from math import sin,pi,cos
from e02_street_reels import ROOT,MODELS,load,rig,rows,hand,tr,write
from e04_balance import bake
from e06_relief_square import V,printed
from e09_print_set import model,top
from e04_reels import at
from merge_unit import write as merge
D=19
def assets(path):
 m=model()
 for n,col,r,me in [('quayoak','77755f',.78,.02),('quaysteel','5d6e6c',.48,.46),('quaywheel','353e3e',.87,0),('quaytone','313b3d',.54,.12),('quayLED','9eca8a',.26,.06),('quayready','d7a866',.29,.17),('quaymat','586961',.92,0),('quaylining','7e8578',.86,0)]:
  m.mat(n,col,r,me)
 n='quay_monitor_table'
 m.box(n,'quayoak',(-1.83,-.75,.985),(.91,.607,.071))
 m.box(n,'quaysteel',(-1.83,-1.050,.985),(.921,.019,.045))
 for dx in (-.376,.374):
  for dy in (-.238,.238):
   x=-1.83+dx;y=-.75+dy;m.tube(n,'quaysteel',(x,y,.046),(x,y,.969),.020,14);m.box(n,'quaywheel',(x,y,.029),(.061,.070,.057))
  for q in range(3):m.tube(n,'steel',(-1.83+dx,-.986+.233*q,.945),(-1.83+dx,-.986+.233*q,.979),.006,9)
 for j in range(10):
  x=-2.247+j*.092;m.tube(n,'quaylining',(x,-1.047,.973),(x+.065,-1.047,.973),.0014,7)
 for k in range(22):
  y=-1.54+k*.041;xx=-2.716+sin(k*1.1)*.008;m.box('quay_entrance_mat','quaymat',(xx,y,.006),(.55+.02*sin(k*.85),.038,.011))
 n='quay_recorder'
 m.box(n,'quaytone',(0,0,.045),(.405,.235,.09));m.box(n,'quaysteel',(0,0,.092),(.396,.227,.006))
 for x in (-.175,.174):
  for y in (-.095,.095):m.tube(n,'darkmetal',(x,y,.094),(x,y,.100),.007,12)
 for x in (-.106,.102):
  m.box(n,'ink',(x,.014,.096),(.160,.083,.012))
  for j in range(8):m.box(n,'quaysteel',(x-.058+j*.015,.015,.103),(.006,.054,.0018))
 printed(m,'quay_channels',[('КАНАЛ А  /  КАНАЛ Б',42,82)],size=(640,157));top(m,n,'quay_channels',0,-.076,.097,.238,.053)
 for i,x in enumerate((-.112,.097)):
  node='quay_state_'+str(i)
  m.box(node,'quayLED',(x,.014,.006),(.127,.003,.0015));m.box(node,'quayready',(x+.066,.014,.006),(.007,.005,.002))
 for x in (-.164,.163):m.tube(n,'quaysteel',(x,-.078,.095),(x,-.078,.112),.012,16)
 n='quay_receiver'
 m.box(n,'quaytone',(0,0,.024),(.068,.131,.047));m.box(n,'rubber',(0,-.032,.049),(.061,.049,.004))
 for i in range(7):m.box(n,'quaysteel',(0,.018+.005*i,.049),(.043,.002,.003))
 m.tube(n,'rubber',(.016,.052,.040),(.021,.117,.127),.004,10)
 m.box(n,'quayready',(-.015,.009,.052),(.006,.006,.003))
 q=(-.021,-.039,.056)
 for j in range(24):
  a=j/24;b=(j+1)/24
  def pos(i):return (i*.144-.026,-.074-.052*sin(i*pi),.013+.011*sin(i*25*pi))
  m.tube(n,'ink',pos(a),pos(b),.0025,8)
 m.emit(path)
ROOTS={
 'denis':[(0,-2.61,-2.68,-174),(1.2,-2.60,-2.14,-177),(2.6,-2.58,-1.60,166),(3.68,-2.46,-1.17,121),(5.4,-2.433,-1.084,108),(7.2,-2.43,-1.075,108),(10.67,-2.43,-1.09,108),(12.8,-2.43,-1.12,102),(15.1,-2.45,-1.08,101),(16.64,-2.376,-1.079,98),(17.65,-2.38,-1.27,119),(19,-2.30,-1.44,103)],
 'vera':[(0,-1.85,-3.20,157),(1.2,-1.60,-2.63,156),(2.56,-1.22,-1.99,152),(3.8,-1.13,-1.44,-178),(5.20,-1.20,-1.08,-129),(7.61,-1.18,-1.07,-108),(9.8,-1.16,-1.04,-112),(12.05,-1.17,-1.08,-106),(14.6,-1.19,-1.09,-113),(16.85,-1.27,-1.027,-121),(17.86,-1.20,-1.22,-104),(19,-1.14,-1.32,-126)]
}
# Both hands approach real props through measured endpoints. On capture enable only
# lights in the common layer; no private testimony or version-dependent sheet is baked in.
TAKES={
 7:[(0,-2.88,-1.91,1.50,-2.41,-2.17,1.48,43),(1.4,-2.93,-1.47,1.51,-2.49,-1.96,1.42,43),(3.68,-2.79,-.56,1.46,-2.34,-1.16,1.39,46),(4.38,-2.05,-1.44,1.47,-2.137,-.827,1.10,42),(5.8,-1.99,-1.45,1.47,-2.10,-.836,1.12,42),(7.8,-1.98,-1.47,1.46,-2.09,-.852,1.11,42),(9.42,-2.73,-.60,1.39,-2.38,-1.09,1.44,44),(11.8,-2.77,-.63,1.50,-2.36,-1.10,1.48,42),(13.7,-2.42,-1.83,1.51,-1.25,-1.07,1.45,53),(15.5,-2.39,-1.72,1.48,-1.21,-1.11,1.46,50),(16.35,-2.01,-1.61,1.41,-1.82,-.79,1.112,47),(17.44,-2.01,-1.64,1.43,-1.838,-.79,1.15,41),(18.14,-2.03,-1.66,1.45,-1.85,-.76,1.115,43),(19,-2.62,-1.68,1.55,-.34,1.50,1.27,36)],
 8:[(0,-.57,-1.99,1.60,-1.72,-2.88,1.44,43),(1.40,-.57,-1.87,1.52,-1.52,-2.56,1.43,41),(3.41,-.69,-.74,1.52,-1.36,-1.59,1.40,40),(4.72,-.70,-.83,1.51,-1.32,-1.19,1.45,44),(6.92,-.70,-.73,1.54,-1.34,-1.09,1.46,45),(8.4,-1.23,-1.63,1.39,-1.822,-.735,1.117,42),(10.12,-1.23,-1.62,1.40,-1.838,-.752,1.115,39),(11.74,-1.28,-1.66,1.40,-1.838,-.75,1.118,38),(13.62,-.69,-.67,1.53,-1.25,-1.11,1.48,44),(15.30,-.69,-.72,1.50,-1.28,-1.09,1.48,45),(16.5,-1.35,-1.62,1.43,-1.84,-.743,1.118,37),(17.45,-1.43,-1.71,1.42,-1.843,-.74,1.111,36),(18.22,-1.50,-1.74,1.43,-1.896,-.744,1.112,35),(19,-.87,-1.65,1.52,.47,1.65,1.25,36)]
}
def master(root):
 prods={};props={}
 # These passengers are quiet in the background. At the edit (34s) both match the 
 # exact feet, grip, hips and blanket transform of the established embarkation.
 previous=load(root/(V+'clips/e06_s05_p09_transit.json'))
 for i,(who,actor) in enumerate(previous['actors'].items()):
  new={}
  for k,key in actor.items():
   if k=='hands':
    new[k]={}
    for side,v in key.items():
     new[k][side]={**v,'keys':rows(v['keys'][0],[D,*v['keys'][0][1:]]),'grip':rows(v['grip'][0],[D,*v['grip'][0][1:]])}
   elif k=='feet':new[k]={s:rows([0,*v[0][1:]],[D,*v[0][1:]])for s,v in key.items()}
   else:new[k]=rows([0,*key[0][1:]],[D,*key[0][1:]])
  n0=new['neck'][0][1:];new['neck']=rows([0,*n0],[2.5,6-i,3+i*5,-1],[6.5+i,8,2,1],[9.4+i,3,-4-i,0],[12.1,5,0,1],[15.2,2,-5,-1],[D,*n0])
  prods[who]=new
 props['municipal_launch']=deepcopy(previous['props']['municipal_launch']);props['municipal_launch']['transform']=[props['municipal_launch']['transform'][0],[D,*props['municipal_launch']['transform'][0][1:]]]
 props['folded_blanket']=deepcopy(previous['props']['folded_blanket'])
 for h in props['folded_blanket']['holdChain']:h['weight']=[h['weight'][0],[D,*h['weight'][0][1:]]]
 for who,track in ROOTS.items():
  dn=who=='denis';sign=1 if dn else -1
  prods[who]=rig(track,[(0,1,-7*sign,0),(2.2,8,4*sign,1),(3.95,6,-13*sign,0),(5.45,15,4*sign,-1),(7.25,12,10*sign,0),(9.8,10,-8*sign,1),(11.5,16,5*sign,-1),(13.8,6,9*sign,0),(15.50,2,8*sign,1),(16.86,14,-4*sign,0),(19,5,12*sign,0)],[(0,1,1,0),(2.4,6,3*sign,0),(4.9,9,4*sign,1),(6.91,8,2*sign,0),(10.4,5,-2*sign,1),(12.3,9,1,0),(15.12,4,0,1),(17.25,9,1,0),(19,0,0,0)],[(0,0),(3.81,-.019),(5.1,-.05),(8,-.028),(12.6,-.015),(17,-.032),(19,0)])
  bake(prods[who],D)
 props['quay_recorder']=tr((0,-1.873,-.727,1.021),(D,-1.873,-.727,1.021))
 props['quay_receiver']=tr((0,-2.113,-.846,1.021),(D,-2.113,-.846,1.021))
 for i,x in enumerate((-.112,.097)):
  p=tr((0,-1.873+x,-.727,1.119),(D,-1.873+x,-.727,1.119))
  t=16.48+i*.54;p['visible']=[[0,0],[t-.001,0],[t,1],[D,1]];props['quay_state_'+str(i)]=p
 for who,side,keys,g in [
 ('denis','r',[(0,-2.57,-2.58,1.01,0),(3.8,-2.25,-.98,1.074,.44),(4.51,-2.147,-.882,1.084,.98),(6.43,-2.138,-.89,1.084,1),(7.64,-2.161,-.873,1.082,.83),(8.26,-2.243,-.93,1.049,.5),(9.47,-2.39,-.96,1.03,0),(14.85,-2.30,-.921,1.03,0),(15.87,-2.16,-.835,1.14,.86),(16.46,-2.043,-.814,1.145,1),(16.72,-2.043,-.804,1.121,1),(17.14,-2.050,-.809,1.136,.90),(17.75,-2.23,-.815,1.10,.47),(19,-2.21,-1.27,1.01,0)],[(0,.13),(4.51,.37),(7.7,.34),(9.4,.15),(16.1,.16),(16.72,.25),(17.9,.13),(19,.13)]),
 ('vera','l',[(0,-1.93,-3.11,1.012,0),(4.1,-1.29,-1.16,1.045,0),(8.35,-1.38,-.948,1.076,.50),(9.48,-1.50,-.873,1.119,.85),(10.34,-1.57,-.819,1.135,.94),(12.42,-1.40,-.945,1.10,.32),(14.1,-1.32,-.95,1.03,0),(15.7,-1.36,-.94,1.10,.52),(16.65,-1.495,-.849,1.148,.83),(17.04,-1.710,-.805,1.121,1),(17.29,-1.710,-.805,1.123,.97),(18.1,-1.40,-.961,1.09,.25),(19,-1.28,-1.18,1.04,0)],[(0,.12),(10.4,.21),(13.2,.15),(17.04,.26),(19,.12)])]:
  hand(prods[who],side,rows(*keys),rows(*g));prods[who]['hands'][side]['pad']='palm_locked'
 return prods,props
def emit(root=ROOT,attach=False):
 root=Path(root);a,p=master(root);dr=V+'e06_quay_outbox.glb';assets(root/dr);unit={'schema':1,'shots':{}}
 for n in (7,8):
  s='E06.S05.P%02d'%n;fn=V+'clips/e06_quay_p%02d_r3.json'%n
  write(root/fn,{'version':1,'clock':'shot','duration':D,'camera':rows(*TAKES[n]),'actors':a,'props':p})
  unit['shots'][s]={'set':'e06_launch','setup':'measured','model':V+'e06_launch.glb','dressing':{'model':dr},'cast':[{'role':k,'model':V+MODELS[k]+'.glb'}for k in a],'variantOnly':True,'performances':{'R3':{'clip':fn}}}
 write(root/'tools/art_units/e06_quay_review_map.json',unit)
 if attach:merge(root,'E06',unit,unit['shots'])
if __name__=='__main__':
 import sys
 emit(attach='--attach'in sys.argv)
