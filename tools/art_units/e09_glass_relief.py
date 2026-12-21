"""E09.S04 same dry room and exterior separated at y=-1.23.
Use physical acoustic boundary and existing per-seat audio. No text/script changes."""
from pathlib import Path
from math import sin,cos,pi,hypot
from copy import deepcopy
from e02_street_reels import ROOT,MODELS,load,rig,rows,hand,tr,write
from e04_balance import bake,vector
from e04_reels import at,window
from e02_carbon_insert import aff
from e09_separate_accounts import source_grant,glassfile
from e09_two_lists import hardware
from merge_unit import write as merge
V='assets/visual/'
D=52
HINGE=(3.203,-1.240,.055)
def works(path,seat):
 m=hardware(seat)
 for n,col,r,me in [('sillwear','a59a80',.69,.06),('toweling','687969',.97,0),('slide_handle','9da699',.36,.55),('slideframe','546968',.54,.35),('dampchips','768e86',.27,.33),('formentry','d8cfb3',.84,0),('tracegreen','afca8b',.37,.11),('steelold','626e68',.56,.36)]:
  m.mat(n,col,r,me)
 # A low flap covers only the small frame by the existing western aperture. The
 # large return glass, chairs, room, exterior shelf and blank source mount all remain intact.
 n='press_relief_hinge'
 for z in (.18,.39,.61,.89):m.tube(n,'steelold',(3.198,-1.241,z),(3.198,-1.241,z+.031),.013,12)
 n='press_relief_flap';B=lambda s,p,d:m.box(n,s,p,d);T=lambda s,a,b,r:m.tube(n,s,a,b,r,12)
 B('toweling',(-.327,0,.524),(.646,.023,.893))
 for x in (-.658,-.010):T('slideframe',(x,0,.072),(x,0,.995),.014)
 for z in (.079,.525,.996):T('slideframe',(-.66,0,z),(-.012,0,z),.014)
 for j in range(10):B('dampchips',(-.634+.061*j,-.014,.560),(.0028,.0015,.724-.013*(j%4)))
 for j in (0,1):T('slide_handle',(-.525,-.001,.855+j*.075),(-.525,-.050,.855+j*.075),.0058)
 T('slide_handle',(-.525,-.05,.852),(-.525,-.05,.933),.0079)
 # Furniture is unaltered; the caps below are physically separate desk radios.
 for n in ('press_relief_rx_i','press_relief_rx_o'):
  m.box(n,'ink',(0,0,.036),(.153,.105,.072));m.box(n,'slideframe',(0,.008,.072),(.137,.080,.003))
  for j in range(7):m.box(n,'slide_handle',(-.049+j*.016,-.052,.049),(.006,.004,.031))
  m.tube(n,'rubber',(.051,.036,.060),(.055,.029,.251),.0041,12)
  m.tube(n,'darkmetal',(-.053,.020,.071),(-.053,.020,.095),.011,18);m.box(n,'formentry',(.012,-.018,.074),(.066,.015,.002))
 for n in ('press_relief_on_i','press_relief_on_o'):m.box(n,'tracegreen',(0,0,0),(.017,.006,.003))
 m.emit(path);glassfile(path)
PATH={
'denis':[(0,3.61,-2.98,105),(1.2,3.59,-2.98,100),(3.02,3.54,-2.90,109),(5.5,3.55,-2.81,122),(7.81,3.57,-2.75,147),(10.2,3.60,-2.78,139),(13.14,3.55,-2.77,143),(15.58,3.49,-2.75,153),(18.7,3.48,-2.68,151),(20,3.49,-2.66,148),(23.46,3.49,-2.59,141),(27.1,3.44,-2.47,157),(29.37,3.45,-2.45,154),(33.85,3.43,-2.388,150),(36,3.45,-2.38,149),(39.55,3.44,-2.41,118),(42.2,3.37,-2.48,100),(45.55,3.25,-2.56,116),(48.05,3.21,-2.56,143),(51,3.20,-2.51,149),(52,3.19,-2.51,148)],
'vera':[(0,4.11,.36,-8),(1.55,4.13,.34,4),(5.88,4.14,.32,10),(8.44,4.12,.311,6),(10.41,4.13,.285,13),(13.42,4.12,.308,9),(16.3,4.10,.36,-17),(20,4.12,.39,-22),(22.58,4.09,.32,3),(25.51,4.07,.31,8),(28.52,4.075,.298,8),(32.28,4.09,.35,-11),(36,4.08,.365,-18),(38.11,4.045,.23,-13),(40.71,4.0,-.013,-2),(43.24,3.85,-.335,-4),(45.39,3.73,-.528,-15),(48.16,3.66,-.731,-21),(51.1,3.61,-.77,-24),(52,3.61,-.78,-24)],
'older':[(0,3.83,-2.43,4),(2.12,3.84,-2.44,-7),(5.4,3.86,-2.42,-9),(8.51,3.88,-2.40,-11),(10.61,3.72,-2.24,-63),(12.48,3.41,-2.09,-57),(14.26,3.00,-1.86,-123),(15.35,2.77,-1.68,-155),(16.26,2.69,-1.842,-231),(17.36,2.905,-1.888,-245),(18.16,2.81,-1.99,85),(20,3.06,-2.10,62),(23.81,3.31,-2.05,71),(27.0,3.76,-2.14,78),(30.21,3.92,-2.17,23),(33.62,3.92,-2.20,7),(36,3.88,-2.20,9),(39.48,3.90,-2.16,-21),(45.63,3.96,-2.01,-63),(49.13,3.90,-2.10,-31),(52,3.91,-2.11,-30)],
'adultb':[(0,4.62,-3.00,-78),(3.4,4.62,-3.00,-78),(8.8,4.62,-3.00,-77),(14.4,4.62,-3.00,-81),(20,4.62,-3.00,-82),(27,4.62,-3.00,-82),(34,4.62,-3.00,-79),(36,4.62,-3.00,-78),(46,4.62,-3.00,-78),(52,4.62,-3.00,-79)],
'archivist':[(0,4.61,-.87,175),(1.94,4.63,-.88,172),(6.1,4.64,-.83,152),(9.68,4.75,-.78,141),(13.5,5.02,-.65,111),(17.12,5.51,-.42,117),(20,5.58,-.38,120),(25.4,5.64,-.35,84),(30.42,5.67,-.31,73),(36,5.67,-.30,73),(42,5.67,-.28,75),(52,5.68,-.28,77)]
}
PATH.update(
 lida=[(0,2.48,1.39,75),(3.8,2.27,1.4,-61),(7.7,1.62,1.62,-108),(13.1,.54,1.63,-83),(17.4,.15,1.31,7),(28,.12,1.24,2),(52,.10,1.25,4)],
 asya=[(0,4.03,.86,130),(2.98,3.98,.93,119),(4.59,3.92,1.08,-98),(8.2,3.66,1.31,-80),(12.3,3.20,1.38,-88),(20,2.31,1.48,-88),(36,1.81,1.63,-72),(52,1.82,1.64,-72)],
 adulta=[(0,3.53,1.04,107),(2.6,3.32,1.05,-76),(6.13,3.33,1.005,-85),(11,2.68,.83,-68),(14.6,2.1,.75,-77),(22,1.47,.67,-95),(52,1.35,.67,-97)],
 marina=[(0,4.4,1.32,-102),(3.48,4.36,1.57,-143),(7.54,4.36,1.82,178),(13.8,4.54,2.31,162),(21.2,4.54,2.44,162),(52,4.54,2.46,161)],
 gleb=[(0,4.68,1.73,-105),(3.35,4.88,1.87,146),(6.5,4.99,2.18,163),(10.2,5.02,2.49,162),(24,5.08,2.60,166),(52,5.08,2.61,166)])
GAZE={
'denis':[(0,3.84,-2.44,1.46,29),(2.05,4.57,-2.99,1.11,28),(4.55,3.87,-2.413,1.395,34),(6.85,3.86,-2.415,1.397,33),(9.45,4.59,-3.04,1.09,27),(12.5,3.41,-2.09,1.36,26),(14.7,2.61,-1.225,.976,26),(16.12,2.78,-1.46,.982,29),(17.62,2.83,-1.57,1.03,29),(20,3.0,-2.07,1.46,27),(22.5,3.79,-3.479,.885,27),(25.4,3.79,-3.478,.881,29),(29,3.79,-3.478,.892,30),(32,3.87,-2.18,1.49,26),(34.15,3.957,-2.205,1.50,25),(34.95,3.94,-2.20,1.47,26),(36,3.88,-2.21,1.46,27),(39.8,4.61,-3.0,1.07,29),(42.35,3.96,-2.19,1.37,30),(44.55,3.965,-2.073,1.382,29),(45.5,3.98,-1.25,1.325,28),(48.13,3.90,-2.066,1.33,30),(52,3.87,-2.112,1.42,29)],
'vera':[(0,4.31,-.27,1.014,29),(1.6,4.32,-.28,.970,29),(5.7,4.26,-.279,.963,30),(8.8,4.65,-.324,1.022,29),(10.79,4.69,-.32,1.02,28),(13.45,4.66,-.31,1.006,27),(15.38,3.014,-1.37,1.412,28),(17.59,2.87,-1.63,1.233,27),(20,3.056,-1.992,1.388,26),(22.0,4.320,-.282,.966,29),(24.14,4.665,-.311,1.012,29),(27.44,4.656,-.315,1.014,29),(29.7,4.25,-.28,.963,27),(33.7,3.91,-2.197,1.445,25),(36,3.876,-2.22,1.437,25),(39.45,3.78,-1.215,1.368,27),(42.2,3.65,-1.239,1.272,29),(45.9,3.4,-1.238,1.22,29),(48.78,3.42,-1.233,1.313,27),(52,3.546,-1.231,1.26,26)]}
def intro(a,k,track):
 d=a.get(k) if a else None
 if d:return [(0,*d[-1][1:]),*track[1:]]
 return track
def palette(root,seat):
 cat=load(root/'art/units/E09.json')['shots'];idx='E09.S03.P'+('09'if seat=='d'else '10');q=cat.get(idx)
 return load(root/q['clip']) if q and (root/q['clip']).is_file() else {}
def master(past):
 a={};src=past.get('actors',{})
 for i,(who,track) in enumerate(PATH.items()):
  o=src.get(who,{})
  if who=='adulta' and o and o['root'][-1][1]>3.67:o={}
  sign=1 if i%2 else -1
  neck=[(0,5,0,0),(2.3,7,-4*sign,1),(4.8,5,6*sign,0),(7.1,7,5*sign,-1),(10.7,10,-4*sign,0),(13.2,9,7*sign,1),(15.55,12,-4*sign,0),(19.8,8,2*sign,1),(23.3,15,-5*sign,0),(27.3,12,4*sign,-1),(32.35,4,7*sign,1),(36,7,-3*sign,0),(41.53,7,-3*sign,1),(46.32,5,4*sign,0),(50.66,9,4*sign,1),(52,6,2*sign,0)]
  spine=[(0,3,0,0),(6,4,3*sign,1),(11,6,1,0),(16.7,12 if who=='older'else 6,1,-1),(20,4,2*sign,1),(27,8,-2*sign,0),(32,4,1,0),(37,5,1,0),(45,6,1,0),(52,3,1,0)]
  drop=[(0,-.466 if who=='adultb'else 0),(5,-.466 if who=='adultb'else -.015),(10,-.465 if who=='adultb'else -.019),(16.9,-.466 if who=='adultb'else -.116 if who=='older'else -.03),(23.8,-.466 if who=='adultb'else -.015),(33,-.461 if who=='adultb'else -.009),(42.5,-.466 if who=='adultb'else -.012),(52,-.466 if who=='adultb'else -.01)]
  q=rig(intro(o,'root',track),intro(o,'neck',neck),intro(o,'spine',spine),intro(o,'drop',drop));a[who]=q
  if o.get('costume')or who in ('adulta','adultb'):q['costume']=o.get('costume','everyday')
  bake(q,D,{k:tuple(v[-1][1:])for k,v in o['feet'].items()}if o.get('feet')else None)
 p={name:{k:[[0,*v[-1][1:]],[D,*v[-1][1:]]]for k,v in q.items()if k in ('visible','transform') and v}for name,q in past.get('props',{}).items()}
 if 'p09_rain'in p:
  p['p09_rain']['transform']=[[t,*p['p09_rain']['transform'][0][1:3],z,0,0,0,1]for o in range(0,52,2)for t,z in [(o,.425),(o+.8,-.52),(o+1.999,-.53)] if t<52]
 flap=[(0,*HINGE,0,0,0),(15.33,*HINGE,0,0,0),(15.94,*HINGE,0,0,23),(16.64,*HINGE,0,0,56),(17.45,*HINGE,0,0,78),(D,*HINGE,0,0,78)]
 p['press_relief_flap']=tr(*flap)
 for key,xyz,on in [('i',(3.793,-3.518,.815),(23.794,31.18)),('o',(4.674,-.270,.943),(7.545,15.08))]:
  p['press_relief_rx_'+key]=tr((0,*xyz),(D,*xyz))
  a0,b=on;p['press_relief_on_'+key]={'transform':tr((0,xyz[0]+.061,xyz[1]-.052,xyz[2]+.051),(D,xyz[0]+.061,xyz[1]-.052,xyz[2]+.051))['transform'],'visible':[[0,0],[a0,0],[a0+.005,1],[b,1],[b+.001,0],[32.99,0],[33,1],[40.97,1],[40.99,0],[42.99,0],[43,1],[50.23,1],[50.25,0]]}
 for name,default in [('folded_pavel_note',(4.61,-3.590,.825)),('transfer_folio',(4.63,-.32,.958)),('receipt_book',(4.25,-.28,.946)),('p09_headset',(-.69,.78,.894)),('p09_plan',(.821,.60,.884))]:
  orig=past.get('props',{}).get(name,{}).get('transform',[[0,*default,0,0,0,1]])[-1]
  p[name]={**p.get(name,{}),'transform':[[0,*orig[1:]],[D,*orig[1:]]]}
 def choose(who,side,seq,grip):
  q=a[who];h=src.get(who,{}).get('hands',{}).get(side);keys=rows(*seq);gg=rows(*grip)
  if h:
   keys[0]=[0,*h['keys'][-1][1:]];gg[0]=[0,*(h.get('grip')or [[0,.18]])[-1][1:]]
  hand(q,side,keys,gg);q['hands'][side]['pad']='palm_locked'
 keys=[(0,3.65,-2.64,1.04,0),(11.3,3.48,-2.09,1.043,.05),(14.51,2.972,-1.62,1.039,.43),(15.15,2.752,-1.332,.962,.84)]
 for j in range(38):
  t=15.33+(17.45-15.33)*j/37
  q=at(flap,t);x,y,z=aff(q,(-.525,-.060,.908));keys.append((t,x,y,z,1))
 keys +=[(17.68,3.093,-1.794,1.026,.61),(18.64,3.04,-1.97,1.058,.25),(20,3.22,-2.02,1.064,0),(D,4.05,-2.17,1.07,0)]
 choose('older','r',keys,[(0,.16),(15.33,.59),(17.45,.59),(19.4,.15),(D,.15)])
 choose('vera','l',[(0,4.24,-.05,1.056,0),(6.92,4.36,-.122,1.125,.40),(8.42,4.576,-.19,1.08,.62),(11.12,4.598,-.11,1.097,.41),(13.63,4.284,-.019,1.115,0),(22.84,4.349,-.132,1.111,.29),(24.46,4.566,-.186,1.093,.70),(27.63,4.587,-.172,1.112,.60),(32,4.336,-.085,1.10,0),(40.97,3.98,-.49,1.11,.31),(44.03,3.864,-.791,1.12,.42),(47.86,3.835,-.99,1.242,.73),(49.15,3.789,-1.087,1.235,.76),(52,3.664,-.961,1.163,.42)],[(0,.16),(9,.32),(12,.15),(26,.30),(32,.16),(48.73,.14),(52,.15)])
 choose('denis','r',[(0,3.80,-2.88,1.025,0),(5,3.757,-2.65,1.101,.36),(7,3.74,-2.64,1.12,.35),(10,3.765,-2.604,1.076,0),(16,3.535,-2.47,1.064,.25),(20,3.636,-2.49,1.03,0),(24.7,3.69,-2.56,1.16,.52),(29,3.63,-2.37,1.128,.33),(36,3.67,-2.25,1.106,0),(39.3,3.75,-2.26,1.161,.45),(45.2,3.51,-2.44,1.099,.37),(52,3.376,-2.42,1.12,.29)],[(0,.17),(6.1,.28),(9.5,.15),(26,.22),(35,.13),(40.1,.24),(52,.15)])
 # The inner receiver is set down on the working bench. Older keeps the same
 # unmarked inside booklet in his left hand while his right pulls the flap.
 if 'p09_inner_device' in p:
  old=p['p09_inner_device']['transform'][0]
  route=[old, [1.1,3.921,-3.12,.997,-16,0,89,1],[2.5,3.870,-3.41,.907,-6,0,95,1],[4.0,4.004,-3.621,.860,0,0,94,1],[52,4.004,-3.621,.860,0,0,94,1]]
  p['p09_inner_device']['transform']=route
  if 'p09_inner_ack' in p:p['p09_inner_ack']['transform']=deepcopy(route)
  oldh=src['denis']['hands']['r']['keys'][-1][1:]
  offs=(oldh[0]-old[1],oldh[1]-old[2],oldh[2]-old[3])
  q=a['denis']['hands']['r'];q['keys']=[[k[0],*(k[i+1]+offs[i]for i in range(3)),1]for k in route[:-1]]+[[4.57,3.83,-3.50,.927,.35],[5.16,3.756,-2.655,1.101,.36],*[k for k in q['keys']if k[0]>5.2]]
  q['grip']=[[0,.40],[4,.40],[4.57,.14],*[k for k in q['grip']if k[0]>5.2]]
 if 'p09_inside_book'in p:
  old=p['p09_inside_book']['transform'][0];o=PATH['older'][0][1:];pose=a['older']['root'];pt=src['older']['hands']['l']['keys'][-1][1:4];off=(pt[0]-old[1],pt[1]-old[2],pt[2]-old[3]);keys=[];obj=[]
  for t in sorted({i/2 for i in range(105)}|{k[0]for k in pose}):
   x,y,yaw=vector(pose,t);turn=(yaw-o[2]+180)%360-180
   # Rotate the inherited object/hand in one frame from the actual entry, never from a guessed hand orientation.
   ob=aff((x,y,old[3]-.018*sin(pi*min(t,20)/20),0,0,turn),(old[1]-o[0],old[2]-o[1],0))
   dx,dy,_=aff((0,0,0,0,0,turn),(off[0],off[1],0));keys.append([t,ob[0]+dx,ob[1]+dy,ob[2]+off[2],1])
   obj.append([t,*ob,*old[4:6],old[6]+turn,1])
  p['p09_inside_book']['transform']=obj
  choose('older','l',keys,[(0,.44),(D,.44)])
 for who,q in src.items():
  if who not in a:continue
  for side,h in q.get('hands',{}).items():
   if side in a[who].get('hands',{}):continue
   key=h['keys'][-1][1:];g=(h.get('grip')or [[0,.18]])[-1][1]
   a[who].setdefault('hands',{})[side]={**h,'keys':[[0,*key],[1.0,*key[:3],0],[52,*key[:3],0]],'grip':[[0,g],[52,.15]]}
 return a,p
def camera(role,a,past,lo,hi):
 q=[]
 guide=GAZE[role];path=a[role]['root'];seed=past.get('camera')
 for t in sorted({lo,hi,*[p[0]for p in guide if lo<p[0]<hi],*[p[0]for p in path if lo<p[0]<hi],*[j/2 for j in range(lo*2,hi*2+1)]}):
  x,y,yaw=at(path,t);u,v,h,f=at(guide,t);dx=u-x;dy=v-y;r=max(.001,hypot(dx,dy));eye=.372 if role=='denis'else .375
  z=((1.56 if role=='denis'else 1.52)+.004*sin(t*3))
  shot=(x+eye*dx/r,y+eye*dy/r,z,u,v,h,f)
  if role=='denis':
   for axis in ([(0,0),(2.6,0),(4.20,1),(6.63,1),(8.2,0),(52,0)],):
    w=at(axis,t)[0];shot=tuple(v+(b-v)*w for v,b in zip(shot,(3.21,-2.61,1.48,u,v,h,f)))
  if role=='vera':
   w=at([(0,0),(13.7,0),(16.65,1),(18.34,1),(20.3,0),(52,0)],t)[0]
   shot=tuple(v0+(b-v0)*w for v0,b in zip(shot,(3.37,-.012,1.47,u,v,h,f)))
  if t<=2.6 and seed:
   w=at([(0,0),(2.6,1)],t)[0];shot=tuple(v+(b-v)*w for v,b in zip(seed[-1][1:],shot))
  q.append([round(t-lo,6),*shot])
 return q
def emit(root=ROOT,attach=False):
 root=Path(root);u={'schema':1,'shots':{}};s=load(root/'story/episodes/E09.json')['scenes']['E09.S04'];actual={q['id']:q for q in s['shots']}
 for seat,role,ids in [('d','denis',(1,5,15)),('v','vera',(2,6,16))]:
  prev=palette(root,seat);d=V+'e09_glass_relief_'+seat+'.glb';works(root/d,seat);a,p=master(prev)
  for n,b,e,variant in zip(ids,(0,20,36),(20,36,52),('ID','A','ID')):
   k='E09.S04.P%02d'%n;fn=V+'clips/e09_glass_p%02d.json'%n
   assert actual[k]['visibility']==role and actual[k]['atMs']==b*1000 and actual[k]['durationMs']==(e-b)*1000 and actual[k]['variant']==variant
   write(root/fn,{'version':1,'clock':'shot','duration':e-b,'camera':camera(role,a,prev,b,e),'actors':window(a,b,e),'props':window(p,b,e)})
   u['shots'][k]={'set':'print_canopy','setup':'measured','model':V+'e09_printworks.glb','dressing':{'model':d},'cast':[{'role':r,'model':V+MODELS[r]+'.glb',**({'when':{'eq':['state.asya','healthy']}}if r=='asya'else {'when':{'eq':['flag.crew17','ally']}}if r in ('marina','gleb')else {})}for r in a],'variantOnly':True,'performances':{variant:{'clip':fn}},**({'portraits':source_grant(True)} if seat=='v'else {})}
 write(root/'tools/art_units/e09_glass_relief_map.json',u)
 if attach:merge(root,'E09',u,u['shots'],replace=True)
if __name__=='__main__':
 import sys
 emit(attach='--attach'in sys.argv)
