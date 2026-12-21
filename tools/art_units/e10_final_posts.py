"""Existing E10.S06 outcomes only. Plain paper and physical actions, without
new written testimony, portraits, dialogue or changes to the chosen ending.
Each seat enters on exactly its published preceding lens and end poses."""
from pathlib import Path
from copy import deepcopy
import json,struct
from math import sin,cos,pi,radians
from e02_street_reels import ROOT,MODELS,load,write,rows,tr,rig,hand
from e04_reels import at
from e04_balance import bake
from e10_clean_layer import V,kit
from merge_unit import write as merge
D=12
def render_props(m,which):
 for tag,col,r,me in [('linen_f','79776a',.91,0),('edge_f','bbb59b',.89,0),('cover_f','627b73',.83,0),('lamp_f','b5b283',.52,.38),('light_f','f3e7ad',.27,.05),('bronze_f','a99a6e',.47,.42),('seat_f','947a60',.71,.05),('tire_f','3d4845',.89,0),('apron_f','626461',.63,.37)]:m.mat(tag,col,r,me)
 B=m.box;T=m.tube
 def binder(n,closed=True):
  B(n,'linen_f',(0,0,.006),(.305,.214,.011));B(n,'edge_f',(.001,0,.016),(.288,.201,.014))
  B(n,'cover_f',(-.006,0,.027),(.302,.217,.006));B(n,'linen_f',(-.13,0,.032),(.023,.213,.005))
  for j in range(5):B(n,'edge_f',(.106,-.002+j*.009,.032),(.023,.0012,.001))
  if not closed:B(n,'edge_f',(.068,.09,.037),(.102,.039,.002))
 if which=='B':
  binder('unawarded_folder',False)
  n='podium_desk_lamp';B(n,'apron_f',(0,0,.014),(.165,.145,.025));T(n,'bronze_f',(0,.003,.026),(.008,.042,.267),.011,12);T(n,'bronze_f',(.008,.042,.267),(-.012,-.048,.322),.012,12);T(n,'apron_f',(-.012,-.048,.322),(-.013,-.092,.236),.035,20,.102)
  B(n,'tire_f',(.056,-.045,.032),(.055,.029,.008));B(n,'lamp_f',(.056,-.045,.04),(.036,.024,.009))
  T('podium_warm_face','light_f',(-.013,-.092,.235),(-.014,-.094,.231),.090,24)
  n='family_bench'
  for j in range(4):B(n,'seat_f',(0,-.116+j*.075,0),(1.24,.069,.04))
  for dx in (-.512,.512):
   B(n,'apron_f',(dx,-.007,-.048),(.043,.312,.045))
   for dy in (-.112,.112):
    T(n,'apron_f',(dx,dy,-.054),(dx+.019*(1 if dx>0 else -1),dy*1.14,-.392),.013,8);B(n,'tire_f',(dx+.019*(1 if dx>0 else -1),dy*1.14,-.398),(.042,.039,.024))
  n='family_parcel';B(n,'linen_f',(0,0,-.075),(.233,.175,.136));B(n,'edge_f',(0,-.089,-.077),(.029,.006,.134));B(n,'edge_f',(0,0,-.005),(.029,.172,.003));T(n,'bronze_f',(-.037,-.05,-.005),(.037,-.05,-.005),.007,8)
 if which=='C':
  binder('dispatch_file')
  n='pending_stand';B(n,'seat_f',(-1.32,4.45,.878),(.60,.54,.044))
  for x in (-1.54,-1.10):
   for y in (4.25,4.65):T(n,'apron_f',(x,y,.018),(x,y,.86),.015,10)
  B(n,'linen_f',(-1.32,4.65,1.08),(.30,.021,.24))
  n='pending_box';B(n,'linen_f',(0,0,.008),(.322,.247,.014))
  for x in (-.155,.155):B(n,'seat_f',(x,0,.093),(.011,.248,.18))
  for y in (-.119,.119):B(n,'seat_f',(0,y,.094),(.315,.011,.179));B(n,'linen_f',(0,y,.183),(.317,.017,.007))
  B(n,'edge_f',(0,0,.021),(.23,.16,.005))
  # Wall-mounted public service mark and an EMPTY accessible box; no quote or document overlay.
  T('service_mark','bronze_f',(0,0,0),(0,-.010,0),.052,24)
  for j in (-1,1):B('service_mark','cover_f',(j*.014,0,-.057),(.015,.006,.092))
 if which=='D':
  for n in ('door_station_a','door_station_b'):
   B(n,'seat_f',(0,0,.877),(.90,.46,.046));B(n,'apron_f',(0,.207,.83),(.874,.027,.063))
   for dx in (-.372,.372):
    for dy in (-.173,.173):
     T(n,'apron_f',(dx*.89,dy*.87,.07),(dx,dy,.855),.017,10);T(n,'tire_f',(dx*.90-.013,dy*.88,.04),(dx*.90+.013,dy*.88,.04),.037,14)
  for n in ('gate_blank_stack','entry_blank_stack'):
   for j in range(6):B(n,'edge_f' if j in (0,3) else 'scansheet',(((j%3)-1)*.0015,((j+1)%3)*.0007,.0013+j*.0017),(.196,.14,.0018))
  for n in ('gate_single_leaf','entry_single_leaf'):
   B(n,'scansheet',(0,0,0),(.195,.137,.0018))
def actor(old,name,route,seed=0,clothes=None,drop=None):
 old=old.get(name,{})
 def initial(k,f):return list(old[k][-1][1:]) if k in old else list(f)
 r=(([0,*old['root'][-1][1:]],*route)if 'root' in old else route)
 neck=([0,*initial('neck',(4,1,0))],[1.7+.05*seed,7,-4+seed,0],[4.2,12,5-seed,1],[6.3,9,-3-seed,0],[8.8,11,3+seed,0],[10.8,4,0,0],[12,3,seed-2,0])
 sp=([0,*initial('spine',(3,0,0))],[2.5,6,2,1],[4.2,10,-1,1],[6.7,7,0,0],[9,9,1,0],[12,3,0,0])
 ar=rig(r,neck,sp,drop or ([0,*initial('drop',(0,))],[2.4,-.027],[4.4,-.048],[8,-.028],[12,-.020]))
 prior=old.get('feet');bake(ar,D,{k:tuple(v[-1][1:]) for k,v in prior.items()} if prior else None)
 for side,h in old.get('hands',{}).items():
  val=h['keys'][-1][1:];gr=h.get('grip',[[0,0]])[-1][1]
  hand(ar,side,[[0,*val],[.24,*val],[.75,*val[:3],0],[D,*val[:3],0]],[[0,gr],[.75,.10],[D,.13]]);ar['hands'][side]['pad']=h.get('pad','palm_locked')
 if clothes or old.get('costume'):ar['costume']=clothes or old['costume']
 return ar
def path_prop(p,name,xyz):
 # Same source knots for object and high-weight palm, even through bezier holds.
 p[name]=tr(*xyz);return xyz
def grip(a,side,trajectory,offset,weight,prev=None):
 times=sorted(set([v[0]for v in trajectory]+[v[0] for v in weight]+[i/10 for i in range(D*10+1)]))
 def point(t):
  pos=at(trajectory,t);o=list(offset(t) if callable(offset)else offset)
  return [round(pos[k]+o[k],6) for k in range(3)]
 first=prev and prev.get('hands',{}).get(side);start=first['keys'][-1][1:] if first else None
 keys=[[t,*point(t),at(weight,t)[0]]for t in times]
 if start and weight[0][1]==0:keys[0]=[0,*start]
 closed=[[t,round(.08+.45*at(weight,t)[0],5)]for t in times]
 if first:closed[0]=[0,first.get('grip',[[0,0]])[-1][1]]
 hand(a,side,keys,closed);a['hands'][side]['pad']='palm_locked'
def frozen(src):
 if isinstance(src,dict):return {k:frozen(v) for k,v in src.items()}
 if isinstance(src,list) and src and isinstance(src[0],list):return [[0,*src[-1][1:]],[D,*src[-1][1:]]]
 return deepcopy(src)
def path(*q):return rows(*q)
def prop(a,n,seq):
 seq=[[round(v/10,4),*at(seq,v/10)]for v in range(121)];a[n]=tr(*seq);return seq
def body_take(src,tag):
 old=src['actors'];a={};p=frozen(src['props'])
 for k in old:
  x,y,yaw=old[k]['root'][-1][1:];a[k]=actor(old,k,[(3.7,x,y,yaw+2),(8.2,x+.016,y-.012,yaw-2),(12,x+.023,y-.016,yaw+1)])
 if tag=='B':
  # The major steps physically up 21cm to the portable practical on the real podium.
  route=[(.75,1.28,4.34,135),(1.6,1.54,4.57,157),(2.3,1.55,4.75,-178),(3.08,1.53,5.05,-166),(3.92,1.18,5.19,-114),(4.63,.8,5.23,-97),(5.4,.43,5.255,-110),(6.16,.35,5.29,-157),(8,.37,5.32,-149),(10.1,.55,5.37,-90),(12,.68,5.35,-62)]
  major=actor(old,'major',route,3);major['elevation']=[[0,0],[2.30,0],[2.67,.07],[3.02,.198],[3.3,.212],[12,.212]]
  for track in major['feet'].values():
   for q in track:q[3]+=round(min(1,max(0,(q[2]-4.75)/.19))*.212,6)
  a['major']=major
  # The official is alive on authored routes. A substitute serves only if the caller explicitly projects major=dead.
  alt=deepcopy(major);alt['costume']='everyday';a['worker']=alt
  lamp=prop(p,'podium_desk_lamp',[(0,.215,5.532,1.408),(12,.215,5.532,1.408)])
  p['podium_warm_face']={**tr((0,.215,5.532,1.408),(12,.215,5.532,1.408)),'visible':[[0,1],[6.619,1],[6.62,0],[12,0]]}
  for ar in (a['major'],a['worker']):grip(ar,'l',lamp,(.056,-.045,.047),[(0,0),(5,0),(6,.60),(6.48,1),(6.72,1),(7.22,0),(12,0)])
  prop(p,'unawarded_folder',[(0,-.18,5.675,1.411),(12,-.18,5.675,1.411)])
  bench=prop(p,'family_bench',[(0,-2.62,1.531,.413),(1.72,-2.62,1.531,.413),(2.65,-2.62,1.531,.682),(3.70,-2.58,1.446,.702),(5,-2.48,1.12,.692),(6.60,-2.44,.667,.704),(8.4,-2.59,.236,.689),(9.05,-2.62,.08,.696),(10.25,-2.62,.08,.413),(12,-2.62,.08,.413)])
  for name,sign,sd in [('portera',-1,'l'),('porterb',1,'r')]:
   # Both anonymous staff stay at the short ends, clear of the staggered bench legs.
   rt=[(t,x+sign*.776,y+.008,90 if sign<0 else -90)for t,x,y,z in bench if t in (0,1.7,2.7,3.7,5,6.6,8.4,9.1,10.3,12)]
   ar=actor({},name,rt,2,'everyday',[(0,-.035),(1.29,-.57),(1.7,-.585),(2.65,-.29),(8.8,-.29),(9.05,-.29),(10.25,-.586),(10.44,-.58),(11.3,-.08),(12,-.025)])
   a[name]=ar;grip(ar,sd,bench,(sign*.58,.07,-.005),[(0,0),(1.5,1),(10.3,1),(11,0),(12,0)])
  parcel=prop(p,'family_parcel',[(0,-2.10,.10,1.04),(3.8,-2.10,.10,1.04),(5.2,-2.02,.16,1.18),(6.6,-2.00,.225,1.13),(8,-1.96,.28,1.05),(10,-1.84,.39,.99),(12,-1.72,.55,.994)])
  a['adultb']=actor({},'adultb',[(0,-2.16,-.18,157),(4,-2.14,-.18,153),(6.7,-2.10,-.125,160),(9.2,-2.04,-.23,118),(12,-1.93,-.33,91)],2,'everyday')
  a['adulta']=actor({},'adulta',[(0,-1.61,.71,-17),(3.7,-1.73,.65,-22),(6.5,-1.84,.58,-26),(8.3,-1.87,.59,-18),(10,-1.70,.69,-14),(12,-1.54,.82,-24)],1,'everyday')
  for v in parcel:v[1]=round(v[1]+.76,6)
  p['family_parcel']=tr(*parcel)
  for who in ('adultb','adulta'):
   for vv in [a[who]['root'],*a[who]['feet'].values()]:
    for v in vv:v[1]=round(v[1]+.76,6)
  for who,sd,off,w in [('adultb','r',(-.067,-.038,-.007),[(0,1),(5.6,1),(6.4,1),(7,0),(12,0)]),('adulta','r',(.062,.025,-.008),[(0,0),(5,0),(5.9,.55),(6.32,1),(12,1)])]:grip(a[who],sd,parcel,off,w)
 elif tag=='C':
  file=prop(p,'dispatch_file',[(0,.455,4.20,.904),(1.81,.455,4.20,.904),(3,.445,4.16,.917),(3.7,.45,4.10,1.063),(5,.61,3.95,1.12),(6.7,.84,3.61,1.09),(8.4,1.36,3.17,1.037),(10.2,1.85,2.74,1.04),(12,2.47,2.39,1.049)])
  courier=actor({},'porterc',[(0,.35,3.68,-174),(1.65,.41,3.855,151),(2.1,.409,3.876,149),(3.68,.39,3.84,155),(4.92,.55,3.61,164),(6.72,.71,3.35,143),(8.42,1.34,2.94,126),(10.2,1.77,2.47,121),(12,2.33,2.19,110)],2,'everyday')
  courier['drop']=[[0,-.007],[1.35,-.056],[1.83,-.129],[2.25,-.139],[3.75,-.10],[5,-.035],[9,-.026],[12,-.017]]
  a['vera']=actor(old,'vera',[(.9,1.05,3.55,-119),(2.3,1.40,3.48,-129),(4.5,1.64,3.54,-100),(6.7,1.91,3.63,-118),(8.2,2.1,3.76,-90),(12,2.08,3.86,-88)],2)
  a['major']=actor(old,'major',[(1.1,1.30,4.24,94),(2.9,1.63,4.36,103),(4.1,1.86,4.48,97),(6.1,2.14,4.57,85),(8.5,2.22,4.54,34),(12,2.18,4.52,13)],3)
  a['porterc']=courier;grip(courier,'r',file,(.108,-.07,.024),[(0,0),(1.1,.1),(1.84,1),(12,1)])
  carton=prop(p,'pending_box',[(0,-1.42,4.53,.903),(2.2,-1.42,4.53,.903),(3.35,-1.40,4.51,.938),(4.9,-1.36,4.48,.990),(6.8,-1.32,4.38,.997),(8.1,-1.26,4.37,.918),(8.6,-1.26,4.37,.901),(12,-1.26,4.37,.901)])
  a['archivist']=actor(old,'archivist',[(.75,-.53,4.76,-77),(1.6,-1.1,4.77,-75),(1.95,-1.38,4.78,-37),(3,-1.40,4.76,0),(6.7,-1.31,4.76,0),(9,-1.27,4.73,5),(12,-1.24,4.76,4)],1,'everyday',[(0,old['archivist']['drop'][-1][1]),(2.5,-.09),(4,-.088),(6.3,-.09),(8.7,-.11),(12,-.02)])
  for sd,xx in [('r',-.145),('l',.145)]:grip(a['archivist'],sd,carton,(xx,.08,.145),[(0,0),(1.3,0),(2.1,1),(8.6,1),(9.3,0),(12,0)],old['archivist'])
  prop(p,'service_mark',[(0,-1.32,4.63,1.112),(12,-1.32,4.63,1.112)])
 else:
  # Push two individual narrow stations onto their marks at the hall's two actual exits.
  # Their planes stay 8m apart; neither player's granted take contains anyone's signed form.
  for q,(label,x,y,worker,sd) in enumerate([('gate',5.11,4.04,'marina','l'),('entry',-.89,-4.32,'porterd','r')]):
   name='door_station_'+('a' if q==0 else 'b')
   seq=[(0,x-.36,y+.15,0),(1.1,x-.36,y+.15,0),(2.3,x-.26,y+.10,0),(3.7,x-.10,y+.05,0),(4.6,x,y,0),(12,x,y,0)]
   st=prop(p,name,seq);factor=1 if q==0 else -1
   # Two different exits instead of a duplicate protagonist. Each receives only clean sheets.
   rt=[(t,xx-.082*factor,yy+.435,-19*factor) for t,xx,yy,z in seq if t<=4.6]+[(5.3,x+.20*factor,y+.49,58*factor),(6.4,x+.55*factor,y+.49,68*factor),(9,x+.65*factor,y+.51,-16*factor),(12,x+.70*factor,y+.54,-15*factor)]
   a[worker]=actor({},worker,rt,2,'everyday',[(0,-.077),(1.2,-.102),(4.5,-.102),(7,-.031),(12,-.017)]);grip(a[worker],sd,st,(.055*factor,.208,.876),[(0,.60),(1.1,1),(4.6,1),(5.35,0),(12,0)])
   pile=prop(p,label+'_blank_stack',[(t,xx+.125*factor,yy+.05,.901)for t,xx,yy,z in seq])
   sheet=prop(p,label+'_single_leaf',[(0,x-.36+.125*factor,y+.20,.913),(1.1,x-.36+.125*factor,y+.20,.913),(2.3,x-.26+.125*factor,y+.15,.913),(3.7,x-.10+.125*factor,y+.10,.913),(4.6,x+.125*factor,y+.05,.913),(6.5,x+.125*factor,y+.05,.913),(7.5,x+.055*factor,y+.064,.985),(8.7,x-.03*factor,y-.04,1.13),(9.8,x+.074*factor,y-.15,1.13),(11,x+.14*factor,y-.26,1.07),(12,x+.15*factor,y-.25,1.018)])
   distributor='archivist' if q==0 else 'adultb'
   if q==0:
    trk=[(.59,-.34,5.08,-170),(1.12,-.05,5.16,90),(1.89,.60,5.18,90),(2.9,1.75,5.18,90),(4.0,2.94,5.17,90),(4.52,3.43,5.12,75),(5.25,4.09,4.92,75),(6.5,4.89,4.51,67),(7.6,4.95,4.35,18),(9,4.91,4.36,15),(12,4.86,4.49,21)]
    a[distributor]=actor(old,distributor,trk,2,'everyday')
    ar=a[distributor];ar['elevation']=[[0,0],[.25,.04],[.58,.212],[4.07,.212],[4.29,.135],[4.53,0],[12,0]]
    for track in ar['feet'].values():
     for foot in track:foot[3]+=round(min(1,max(0,(foot[2]-4.82)/.12))*min(1,max(0,(3.46-foot[1])/.26))*.212,6)
   else:a[distributor]=actor({},distributor,[(0,x+.82,y+.71,-44),(4.5,x+.52,y+.54,-31),(6.4,x+.19,y+.34,-19),(8.7,x+.22,y+.37,-12),(12,x+.36,y+.56,-22)],1,'everyday')
   reader='adulta' if q==0 else 'portere'
   a[reader]=actor({},reader,[(0,x+.59*factor,y-1.42,163*factor),(5.7,x+.39*factor,y-.87,157*factor),(8.6,x+.23*factor,y-.45,165*factor),(10.3,x+.24*factor,y-.54,158*factor),(12,x+.28*factor,y-.54,152*factor)],3,'everyday')
   for r,side,offset,wgt in [(distributor,'r' if q==0 else 'l',(-.075*factor,.042,.010),[(0,0),(5.8,0),(6.5,1),(8.8,1),(9.55,0),(12,0)]),(reader,'r' if q==0 else 'l',(.073*factor,-.048,.009),[(0,0),(8.2,0),(8.7,.6),(9.1,1),(12,1)])]:
    grip(a[r],side,sheet,offset,wgt,old.get(r))
 return a,p
def lens(src,p,tag,num):
 base=src['camera'][-1][1:];frames={
  ('B',1):[(.42,1.66,3.98,1.49,.97,4.32,1.34,32),(2.6,1.69,4.03,1.48,.76,4.62,1.42,33),(4.5,1.56,4.12,1.51,.59,4.92,1.40,34),(5.62,1.04,4.95,1.66,.35,5.50,1.47,44),(6.62,.99,4.97,1.68,.251,5.487,1.458,44),(7.7,.92,4.978,1.71,.055,5.61,1.50,39),(9.3,.66,4.93,1.71,-.084,5.64,1.483,41),(12,.56,4.89,1.72,-.177,5.675,1.447,43)],
  ('B',2):[(.42,-.50,-.92,1.45,-2.62,1.53,.81,33),(2.7,-.60,-.81,1.45,-2.62,1.51,.83,33),(4.6,-.64,-.83,1.42,-2.43,.93,.96,31),(6.23,-.81,-.83,1.41,-2.03,.22,1.09,39),(7.42,-.88,-.80,1.41,-1.98,.25,1.045,40),(9.5,-.83,-.82,1.40,-2.51,.11,.73,32),(10.9,-.85,-.86,1.39,-2.45,.12,.66,32),(12,-.91,-.80,1.43,-2.30,.16,.81,33)],
  ('C',1):[(.42,1.68,3.11,1.57,.49,4.20,.951,34),(2.1,1.56,3.12,1.52,.453,4.20,.94,36),(3.8,1.38,3.22,1.49,.475,4.10,1.09,41),(5.4,1.35,3.05,1.49,.63,3.94,1.16,39),(7.5,1.83,2.52,1.53,1.14,3.35,1.07,36),(10,2.66,1.97,1.48,1.81,2.79,1.08,36),(12,3.39,1.69,1.47,2.48,2.39,1.14,33)],
  ('C',2):[(.42,-2.17,3.70,1.46,-.87,4.61,1.25,34),(2.25,-2.15,3.75,1.48,-1.40,4.50,1.02,38),(4.4,-2.04,3.78,1.49,-1.37,4.47,1.09,39),(6.6,-2.06,3.63,1.48,-1.32,4.38,1.12,39),(8.44,-2.10,3.63,1.48,-1.26,4.37,1.00,39),(10.3,-2.12,3.76,1.47,-1.28,4.45,1.06,40),(12,-2.20,3.73,1.51,-1.31,4.50,1.10,38)],
  ('D',1):[(.42,3.71,2.82,1.60,4.85,4.18,1.17,31),(2.8,3.74,2.85,1.58,4.99,4.17,1.04,33),(4.65,3.87,2.91,1.59,5.1,4.09,.98,36),(6.6,4.02,2.98,1.55,5.17,4.14,.962,38),(8.65,4.10,3.09,1.53,5.10,4.01,1.12,39),(10.2,4.08,3.10,1.53,5.21,3.86,1.115,38),(12,3.93,2.79,1.61,5.19,3.87,1.13,32)],
  ('D',2):[(.42,.51,-3.02,1.57,-1.16,-4.18,1.05,31),(2.8,.47,-2.94,1.56,-1.03,-4.22,1.06,34),(4.7,.43,-3.07,1.55,-.94,-4.27,.99,36),(6.6,.33,-3.15,1.52,-.98,-4.29,.96,39),(8.65,.31,-3.38,1.55,-.87,-4.36,1.123,38),(10.1,.35,-3.44,1.54,-1.0,-4.48,1.108,39),(12,.58,-3.12,1.58,-1.02,-4.54,1.15,32)]}
 # A real editorial cut, not a pan through the intervening furniture and actors.
 take=list(frames[tag,num])
 if (tag,num) in [('B',1),('B',2),('C',1),('D',2)]:
  angle,height={('B',1):(150,.36),('B',2):(300,.72),('C',1):(30,.77),('D',2):(0,.46)}[tag,num]
  def frame(t,orb,local,up,ln,wide=1):
   pt=at(p[orb]['transform'],t);tar=[pt[k]+local[k] for k in range(3)];a=radians(angle)
   return [t,round(tar[0]+1.22*wide*cos(a),5),round(tar[1]+1.22*wide*sin(a),5),round(tar[2]+height*wide,5),tar[0],tar[1],tar[2]+up,ln]
  if (tag,num)==('B',1):
   a='podium_desk_lamp';b='unawarded_folder';pos=(.056,-.045,.047)
   take=[frame(t,a,pos,up,ln,wide) for t,up,ln,wide in [(.42,.21,30,1.50),(2.2,.15,33,1.32),(4.2,.09,36,1.19),(5.5,.04,42,1.04),(6.62,.038,45,1.0),(7.7,.04,41,1.04)]]
   take += [frame(t,b,(0,0,.03),up,ln,wide) for t,up,ln,wide in [(8.8,.075,36,1.05),(10.2,.10,35,1.12),(12,.115,33,1.22)]]
  elif (tag,num)==('B',2):
   def bench(t):return frame(t,'family_bench',(.10,-.03,.024),.16,31,1.18)
   def parcel(t):return frame(t,'family_parcel',(.02,-.088,-.07),.13,37,1.10)
   take=[bench(t) for t in [.42,1.7,2.7,3.8,4.52]]+[parcel(t) for t in [4.52,5.3,6.3,7,8.35]]+[bench(t) for t in [8.35,9.1,10.25,12]]
  elif (tag,num)==('C',1):
   take=[frame(t,'dispatch_file',(0,0,.032),.09 if t<7 else .15,37 if t<8 else 32,1 if t<7 else 1.16) for t in [.42,1.81,3,3.7,5,6.7,7.5,8.4,10.2,12]]
  else:
   take=[frame(t,'door_station_b',(-.25,-.15,.899),.16,31,1.24) for t in [.42,1.1,2.3,3.7,4.6]]
   take += [frame(t,'entry_single_leaf',(0,0,.002),.105,37,1.08) for t in [5.8,6.5,7.5,8.7,9.8,11,12]]
 return rows([0,*base],[.42,*base],*take)
def practical(path):
 # Attach an actual warm lamp to the existing switched luminous face. Hiding
 # its mesh also removes this punctual light from the scene's illumination.
 data=path.read_bytes();n=struct.unpack_from('<I',data,12)[0];g=json.loads(data[20:20+n]);idx=next(i for i,node in enumerate(g['nodes'])if node['name']=='podium_warm_face')
 g['extensionsUsed']=['KHR_lights_punctual'];g['extensions']={'KHR_lights_punctual':{'lights':[{'name':'Podium practical','type':'point','color':[1.0,.755,.466],'intensity':3.7,'range':2.8}]}}
 node={'name':'podium_practical_light','translation':[-.013,.23,.095],'extensions':{'KHR_lights_punctual':{'light':0}}};g['nodes'][idx].setdefault('children',[]).append(len(g['nodes']));g['nodes'].append(node)
 j=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode();j+=b' '*((-len(j))%4);body=data[20+n:];path.write_bytes(struct.pack('<III',0x46546c67,2,20+len(j)+len(body))+struct.pack('<I4s',len(j),b'JSON')+j+body)
def emit(root=ROOT,attach=False):
 root=Path(root);published=load(root/'art/units/E10.json')['shots'];st=load(root/'story/episodes/E10.json')['scenes'];unit={'schema':1,'shots':{}}
 for tag in 'BCD':
  dr=V+'e10_finals_'+tag.lower()+'.glb';kit(root/dr,False,decorate=lambda m:render_props(m,tag))
  if tag=='B':practical(root/dr)
  for num,seat in [(1,'denis'),(2,'vera')]:
   before=published[f'E10.S05.P{num+6:02}'];src=load(root/before['clip']);sid='E10.S06'+tag;key=sid+f'.P{num:02}';decl=next(sh for sh in st[sid]['shots']if sh['id']==key);assert(decl['visibility'],decl.get('variant'),decl['durationMs'])==(seat,tag,12000)
   a,p=body_take(src,tag);lenskeys=lens(src,p,tag,num)
   cast=deepcopy(before['cast'])
   for role in a:
    if role in src['actors']:continue
    ass={'role':role,'model':V+MODELS[role]+'.glb'}
    if role=='worker' and tag=='B':ass['when']={'eq':['state.major','dead']}
    if role=='marina':ass['when']={'not':{'eq':['state.marina','dead']}}
    cast.append(ass)
   if tag=='D':
    a['portera']=deepcopy(a['marina']);cast.append({'role':'portera','model':V+MODELS['portera']+'.glb','when':{'eq':['state.marina','dead']}})
   path=V+f'clips/e10_final_{tag.lower()}_p{num:02}.json'
   write(root/path,{'version':1,'clock':'shot','baked':False,'duration':D,'camera':lenskeys,'actors':a,'props':p})
   unit['shots'][key]={'set':before['set'],'setup':'measured','model':before['model'],'dressing':{'model':dr},'cast':cast,'variantOnly':True,'performances':{tag:{'clip':path}}}
 write(root/'tools/art_units/e10_final_posts_map.json',unit)
 if attach:merge(root,'E10',unit,unit['shots'])
if __name__=='__main__':
 import sys
 emit(attach='--attach'in sys.argv)
