"""E09.S01 10–41s ordinary paired High continuation of the existing two-desk relief centre.
Both camera files load only their already approved private stand. New props contain no personal
file, recording or portrait; ordinary live T speech is received from the approved story cue.
"""
from pathlib import Path
from math import sin,cos,pi
from e02_street_reels import load,rig,hand,tr,write as dump,MODELS
from e04_balance import bake
from e09_print_set import ROOT,V,private,painted,face
from merge_unit import write as merge
ROLES={'d':'denis','v':'vera'}
TURN=(.30,1.17,-27)
HQ_X=-3.8
AUX={'timur':(-5.11+HQ_X,2.50,33),'older':(-3.17,2.05,153),'asya':(3.9,1.81,-123),'adulta':(4.62,1.73,-80)}
MIC_A=(-1.145,.468,.878);MIC_B=(1.143,.433,.878);DESK=(-4.80+HQ_X,2.03,1.013);FOLDER=(-3.35,2.38,1.007);CHECK=(3.47,1.32,1.126)
PANEL=(3.81,2.51,1.308)
def shape(seat):
 w=private(seat)
 for n,h,r,k in [('oxide','756c59',.88,0),('radio_dial','6c8890',.48,.28),('wool','a6a090',.89,0),('cream_cut','dbd2b0',.85,0)]:
  w.mat(n,h,r,k)
 B=w.box;T=w.tube
 # Practical work surfaces: lower X supports, zinc plinths, spool tray and independent actual mic bodies.
 n='print_listening_table';x,y,z=DESK
 B(n,'oak',(x,y,z-.041),(.91,.42,.080));B(n,'steel',(x,y,z-.106),(.86,.371,.038))
 for dx in (-.37,.37):
  for dy in (-.161,.161):B(n,'darkmetal',(x+dx,y+dy,.476),(.040,.034,.952))
 T(n,'darkmetal',(x-.36,y-.16,.06),(x+.36,y-.16,.83),.016,8)
 # Empty line gauge by the paper (not a live transcript) and diagonal strip of reflected skylight.
 B(n,'paper',(x+.06,y+.067,z+.004),(.31,.18,.008))
 B(n,'porcelain',(x+.056,y+.009,z+.009),(.198,.022,.005));B(n,'ink',(x+.047,y-.032,z+.006),(.17,.010,.008))
 # Bench at head-on HQ cut; absence of geography labels never relocates a wounded actor to the field.
 n='print_listening_stool';B(n,'ink',(-5.08+HQ_X,2.56,.551),(.39,.43,.075));B(n,'darkmetal',(-5.08+HQ_X,2.75,.842),(.34,.08,.56))
 for dx in (-.15,.15):
  for dy in (-.15,.15):B(n,'darkmetal',(-5.08+HQ_X+dx,2.56+dy,.277),(.027,.027,.56))
 # Physically separate small shaded communications room, never the main pump floor.
 n='print_listening_room';B(n,'plaster',(-4.69+HQ_X,3.54,1.27),(2.55,.14,2.55));B(n,'tile',(-4.72+HQ_X,2.34,-.065),(2.56,2.5,.13))
 B(n,'ink',(-4.71+HQ_X,3.454,.44),(2.52,.053,.88));B(n,'steel',(-4.79+HQ_X,3.449,.898),(2.43,.032,.030))
 B(n,'window',(-4.38+HQ_X,3.443,1.76),(1.24,.037,.84))
 for dx in (-.58,0,.58):B(n,'darkmetal',(-4.38+HQ_X+dx,3.417,1.76),(.036,.041,.849))
 B(n,'porcelain',(-4.40+HQ_X,3.388,1.74),(1.011,.020,.014));B(n,'paper',(-5.22+HQ_X,3.432,1.39),(.338,.018,.413))
 # Small communal desk radios: one near the person inside and one for the audience outside. Their opened curves are independent.
 for node,c in [('p09_mic_a',(-.02,.024,0)),('p09_mic_b',(.024,-.016,0)),('p09_listen_rx',(0,0,0))]:
  B(node,'ink',(0,0,.022),(.155,.130,.042));B(node,'darkmetal',(0,0,.051),(.150,.123,.021))
  T(node,'rubber',(c[0],.042,.059),(c[0],.037,.129),.009,10)
  T(node,'rubber',(c[0],.037,.129),(c[0]+.018,-.015,.181),.009,10)
  T(node,'type',(c[0]+.018,-.015,.181),(c[0]+.031,-.052,.194),.021,12)
  for k in range(7):B(node,'radio_dial',(-.062+k*.019,-.041,.062),(.011,.005,.003))
  B(node,'ochre',(.055,-.032,.063),(.022,.021,.005))
 # Folded legal folio. Its cover rotates about the true left edge, not its world center.
 n='p09_folio';B(n,'darkmetal',(0,0,-.013),(.347,.254,.023));B(n,'paper',(.013,0,.005),(.299,.219,.015))
 for j in range(7):
  y=-.083+j*.023;B(n,'ink',(.03,y,.014),(.181,.004,.001))
 n='p09_folio_leaf';B(n,'oxide',(.168,0,0),(.337,.262,.011));B(n,'darkmetal',(.024,0,0),(.045,.275,.015))
 B(n,'cream_cut',(.147,.045,.008),(.132,.066,.002))
 n='print_tally_surface';B(n,'oak',(3.47,1.25,1.085),(.675,.373,.065));B(n,'darkmetal',(3.47,1.25,1.035),(.609,.333,.041))
 for x in (3.18,3.76):
  for y in (1.105,1.394):B(n,'darkmetal',(x,y,.513),(.033,.035,1.026))
 n='p09_counter_book';B(n,'ink',(0,0,0),(.276,.189,.026));B(n,'paper',(0,0,.013),(.253,.167,.008))
 for j in range(5):B(n,'ink',(-.018,-.060+j*.022,.018),(.153,.004,.001))
 n='p09_communal_display';px,py,pz=PANEL;B(n,'darkmetal',(px,py,pz-.024),(.431,.092,.257));B(n,'steel',(px,py,pz-.174),(.32,.213,.043))
 painted(w,'channel_neutral',[('СВЯЗЬ',54),('ВНЕШНИЙ ПОСТ',25)],('28474b','e9dbb9'))
 face(w,n,'channel_neutral',px,py-.051,pz-.02,.35,.177)
 for j in range(4):B(n,'ochre' if j==0 else 'radio_dial',(px-.13+j*.034,py-.057,pz-.128),(.011,.009,.006))
 # Separate recently used wet lamp. Its visible hot filament can dim without tinting the whole canopy.
 n='p09_lamp_body';x,y=(2.91,1.71)
 B(n,'darkmetal',(x,y,.046),(.29,.25,.085));T(n,'steel',(x,y,.09),(x,y,1.43),.022,10);T(n,'steel',(x,y,1.43),(x+.15,y,1.52),.019,10)
 T(n,'darkmetal',(x+.15,y,1.52),(x+.23,y-.008,1.458),.052,16,.077)
 T('p09_lamp_glow','ochre',(0,0,0),(.005,-.004,.012),.048,16)
 T('p09_lamp_dark','ink',(0,0,0),(.005,-.004,.012),.046,16)
 return w
def fit(seq,t):
 for a,b in zip(seq,seq[1:]):
  if t<=b[0]:
   u=max(0,(t-a[0])/(b[0]-a[0]));u=u*u*(3-2*u);return [x+(y-x)*u for x,y in zip(a[1:],b[1:])]
 return seq[-1][1:]
def rn(a):return [round(float(x),5) for x in a]
def edge(p,k,default):return p.get(k,[[0,*default]])[-1][1:]
def hold(a,side,track,grip):
 hand(a,side,[rn(k) for k in track],grip);a['hands'][side]['pad']='palm_locked'
def actor(prior,paths,duration):
 a={}
 for idx,(key,vals) in enumerate(paths.items()):
  orig=prior.get(key,{});root0=edge(orig,'root',AUX.get(key,vals[0][1:]));first=vals[0][0]
  r=[(0,*root0),*vals]
  orig_neck=edge(orig,'neck',[0,0,0]);orig_sp=edge(orig,'spine',[0,0,0])
  loop=lambda v,f:[(0,*v),(duration*.28,5*f,7-idx,1),(duration*.53,12*f,-7+idx*.5,-1),(duration*.78,3*f,3+idx,.25),(duration,4*f,2+idx*.5,0)]
  b=rig(r,loop(orig_neck,1),loop(orig_sp,.38));old={k:tuple(v[-1][1:]) for k,v in orig.get('feet',{}).items()};bake(b,duration,old if old else None);a[key]=b
 return a
def props(prev,offset,duration):
 out={}
 for k in ('p09_headset','p09_plan','p09_rain'):
  a=prev[k]['transform'][-1][1:];out[k]={'transform':[[0,*a],[duration,*a]]}
 a=prev['p09_ripple']['transform'][-1][1:]
 wave=[[0,*a]]
 for i in range(15):
  t=.18+i*.72
  for dt,s in ((0,.07),(.28,.92),(.49,1.42),(.63,.08)):
   if t+dt<duration:wave.append([round(t+dt,3),-3.98,-1.46,.432,0,0,0,s])
 obj=wave[-1][1:];out['p09_ripple']={'transform':wave+[[duration,*obj]]}
 for k,xyz in (('p09_mic_a',MIC_A),('p09_mic_b',MIC_B),('p09_listen_rx',(-4.75+HQ_X,2.11,1.016)),('p09_folio',FOLDER),('p09_counter_book',CHECK)):
  out[k]=tr((0,*xyz),(duration,*xyz))
 out['p09_folio_leaf']=tr((0,FOLDER[0]-.174,FOLDER[1],1.022,0,0,0),(duration,FOLDER[0]-.174,FOLDER[1],1.022,0,0,0))
 for k in ('glow','dark'):
  xyz=(3.145,1.696,1.446);out['p09_lamp_'+k]=tr((0,*xyz),(duration,*xyz))
  if k=='dark':out['p09_lamp_'+k]['visible']=[[0,0],[duration,0]]
 return out
def seated(previous):
 a=actor(previous,{
 'denis':[(.90,-1.48,.14,-117),(4.5,-1.43,.17,131),(8.2,-1.41,.18,131),(10,-1.40,.19,134)],
 'vera':[(.9,1.18,.21,-152),(3.1,1.23,.20,-146),(6.2,1.28,.19,-140),(10,1.29,.21,-141)],
 'lida':[(1.35,.30,1.17,-28),(3.2,.30,1.19,-21),(6.34,.31,1.18,-16),(10,.31,1.19,-17)],
 'timur':[(3.2,*AUX['timur']),(7.5,*AUX['timur']),(10,*AUX['timur'])],
 **{k:[(10,*AUX[k])] for k in ('older','asya','adulta')}},10)
 tm=a['timur'];tm['drop']=[[0,-.525],[10,-.525]]
 for hand_,x in [('l',-4.98+HQ_X),('r',-4.80+HQ_X)]:
  signs=1 if hand_=='l' else -1
  tH=[(0,x,2.13,1.050,.70),(1.4,x+.019,2.10,1.041,.84),(2.05,x+.032,2.08,1.039,1),(4.5,x+.018,2.09,1.048,1),(6.6,x+.000,2.1,1.043,1),(8.5,x+.009,2.075,1.048,.98),(10,x+.012,2.087,1.054,.94)]
  hold(tm,hand_,tH,[[0,.20],[1.44,.43],[2.5,.58],[4.5,.21],[5.3,.14],[6.8,.42],[8.8,.44],[10,.30]])
 tm['feet']={k:[[0,x,2.28,.085],[10,x,2.28,.085]] for k,x in [('l',-5.01+HQ_X),('r',-5.24+HQ_X)]}
 return a
def room(previous,priorProps):
 # Older counsellor enters from the protected public door side, note-taking stays strictly physical.
 S={
 'denis':[(1.3,-1.42,.20,138),(5,-1.42,.22,132),(8,-1.42,.23,136),(11,-1.41,.24,137)],
 'vera':[(1.1,1.29,.23,-140),(5.5,1.40,.32,-111),(9,1.40,.32,-134),(11,1.41,.31,-139)],
 'lida':[(1.1,.31,1.19,-21),(6.7,.30,1.18,-18),(11,.29,1.17,-18)],
 'older':[(1.75,-3.18,2.04,156),(3.2,-3.09,1.94,152),(7.8,-3.12,1.97,162),(11,-3.15,1.98,166)],
 'asya':[(2.4,3.8,1.79,-110),(5.6,3.51,1.57,-127),(8.9,3.41,1.51,-108),(11,3.39,1.49,-111)],
 'adulta':[(2.7,4.41,1.70,-88),(5.2,4.12,1.58,-89),(8.7,4.07,1.66,-76),(11,4.12,1.72,-81)]}
 a=actor(previous,S,11);q=props(priorProps,20,11)
 A=[(0,0),(1.38,0),(2.36,-7),(3.1,-40),(4.05,-67),(5.51,-86),(6.38,-105),(8.2,-105),(9.05,-78),(10.5,-28),(11,-12)]
 rigT=sorted({i/8 for i in range(89)}|{v[0] for v in A})
 angles=[];keys=[]
 for t in rigT:
  amp=fit(A,t)[0];r=-amp*pi/180
  angles.append((t,FOLDER[0]-.174,FOLDER[1],1.022,0,amp,0))
  wt=fit([(0,0),(1.25,0),(2.27,1),(10.5,1),(11,0)],t)[0]
  keys.append((t,FOLDER[0]-.174+.297*cos(r),FOLDER[1]-.061,1.022+.297*sin(r)+.014,wt))
 hold(a['older'],'l',keys,[[0,0],[2.3,.48],[10.5,.50],[11,0]]);q['p09_folio_leaf']=tr(*angles)
 # Volunteer checks the shared blank intake pad well away from the closed role-specific paper.
 hold(a['asya'],'r',[(0,3.61,1.35,1.16,0),(2.1,3.61,1.35,1.15,.18),(4.4,3.522,1.294,1.151,1),(6.9,3.515,1.295,1.150,1),(8.45,3.515,1.299,1.152,.97),(9.68,3.56,1.42,1.14,.42),(11,3.56,1.45,1.13,0)],[[0,.1],[4.4,.4],[8.4,.43],[11,.07]])
 return a,q
def settle(previous,priorProps):
 keys={k:[(10,*a['root'][-1][1:])] for k,a in previous.items()};a=actor(previous,keys,10);q=props(priorProps,31,10)
 q['p09_folio_leaf']={'transform':[[0,*priorProps['p09_folio_leaf']['transform'][-1][1:]],[10,*priorProps['p09_folio_leaf']['transform'][-1][1:]]]}
 # Show independent separate operating posts. Two status lamps hold a short, natural dip from rain.
 for n,g in [('p09_lamp_glow',1),('p09_lamp_dark',0)]:
  q[n]['visible']=[[0,g],[2.04,g],[2.19,1-g],[2.42,g],[3.69,g],[3.80,1-g],[4.04,g],[10,g]]
 for actor_,side,xyz in [('denis','r',MIC_A),('vera','l',MIC_B)]:
  a[actor_]['drop']=[[0,0],[1.35,0],[2.65,-.076],[3.3,-.127],[6.05,-.127],[7.95,-.027],[9.6,0],[10,0]]
  base=a[actor_]['spine'][0][1:];a[actor_]['spine']=[[0,*base],[1.25,4,0,0],[2.55,11,0,0],[3.45,18,0,0],[6.0,17,0,0],[7.3,9,1,0],[9.1,3,0,0],[10,1,0,0]]
  x,y,z=xyz;hold(a[actor_],side,[(0,x,y,z+.036,0),(1.20,x,y,z+.046,.05),(2.6,x+.023,y-.035,z+.074,.66),(3.46,x+.037,y-.038,z+.063,1),(5.72,x+.034,y-.033,z+.071,1),(6.75,x+.025,y-.034,z+.064,.55),(7.24,x+.027,y-.031,z+.074,0),(10,x+.03,y-.032,z+.079,0)],[[0,.01],[3.45,.31],[5.72,.29],[7.24,.0],[10,0]])
 return a,q
def lens(k,n,prev):
 first=prev['camera'][-1][1:];last=10 if n!='mid' else 11
 if n=='calls':
  # The only detached camera is a framed public live insert into the seated line. Printed space exits to the real world shoulders.
  if k=='d':
   eye=[(0,*first[:3]),(.22,-2.59,-1.074,.96),(.225,-4.271,1.659,1.436),(2.65,-4.36,1.63,1.40),(5.4,-4.29,1.69,1.37),(8.44,-4.24,1.71,1.38),(8.445,-2.32,-1.12,1.44),(10,-1.47,-.02,1.51)]
   aim=[(0,*first[3:]),(.22,-2.51,.01,.71,40),(.225,-4.93,2.24,1.18,46),(1.6,-4.92,2.12,1.045,47),(3.25,-5.052,2.44,1.23,41),(5.9,-5.034,2.42,1.231,44),(8.44,-4.91,2.22,1.18,42),(8.445,-1.71,1.2,1.17,30),(10,-1.43,1.37,1.17,29)]
  else:
   eye=[(0,*first[:3]),(.329,.42,-.19,1.42),(.335,-4.89,1.38,1.67),(2.6,-4.90,1.47,1.61),(5.4,-4.96,1.48,1.57),(8.76,-4.99,1.46,1.62),(8.766,1.10,-.31,1.55),(10,1.34,.09,1.60)]
   aim=[(0,*first[3:]),(.329,.88,.53,.90,41),(.335,-4.89,2.17,1.13,42),(1.8,-4.98,2.16,1.05,46),(3.2,-4.96,2.25,1.08,44),(5.8,-5.02,2.45,1.23,40),(8.76,-5.05,2.42,1.22,42),(8.766,1.54,1.31,1.15,30),(10,2.91,1.38,1.16,31)]
 elif n=='mid':
  if k=='d':
   eye=[(0,*first[:3]),(2.2,-1.63,.19,1.52),(4.1,-1.62,.26,1.45),(7.7,-1.59,.31,1.516),(11,-1.50,.27,1.547)]
   aim=[(0,*first[3:]),(1.7,-3.15,2.05,1.42,29),(3.12,-3.23,2.31,1.09,36),(5.7,-3.28,2.28,1.14,40),(7.3,-3.16,2.03,1.31,35),(9.42,-.47,.84,1.14,29),(11,-.48,.71,1.08,30)]
  else:
   eye=[(0,*first[:3]),(2.23,1.35,.20,1.59),(5.45,1.42,.262,1.58),(8.43,1.45,.29,1.589),(11,1.466,.325,1.603)]
   aim=[(0,*first[3:]),(1.58,3.56,1.71,1.36,30),(3.85,3.78,2.54,1.32,38),(5.3,3.47,1.35,1.14,35),(7.1,3.72,1.62,1.28,35),(9.52,3.82,2.34,1.30,37),(11,2.93,1.70,1.37,31)]
 else:
  if k=='d':
   eye=[(0,*first[:3]),(3.2,-1.48,.27,1.51),(5.89,-1.47,.28,1.52),(8.1,-1.46,.279,1.55),(10,-1.34,.35,1.56)]
   aim=[(0,*first[3:]),(2.31,3.145,1.696,1.438,35),(3.94,3.16,1.694,1.452,42),(5.05,-1.14,.47,1.05,32),(6.37,-1.14,.47,1.05,28),(8.63,.137,1.28,1.45,26),(10,-.10,.99,1.36,28)]
  else:
   eye=[(0,*first[:3]),(2.7,1.46,.30,1.58),(5.67,1.468,.319,1.57),(8.01,1.46,.32,1.59),(10,1.38,.42,1.60)]
   aim=[(0,*first[3:]),(2.54,3.50,1.34,1.129,39),(3.86,3.50,1.34,1.129,37),(5.4,1.14,.43,1.05,32),(6.53,1.14,.43,1.05,30),(8.36,.32,1.24,1.43,26),(10,.33,1.13,1.40,28)]
 if n=='calls':
  begin,end=(.225,8.44) if k=='d' else (.335,8.76)
  eye=[(t,x+(HQ_X if begin<=t<=end else 0),y,z) for t,x,y,z in eye]
  aim=[(t,x+(HQ_X if begin<=t<=end else 0),y,z,f) for t,x,y,z,f in aim]
 return [rn([t,*fit(eye,t),*fit(aim,t)]) for t in sorted({i/4 for i in range(last*4+1)}|{k[0] for k in eye+aim})]
def pair(root,roles,cut,ids,a,p,prev):
 manifest={}
 for k,num in zip(roles,ids):
  g=roles[k];target=V+'clips/e09_print_'+g+'_'+num+'.json';camera=lens(k,cut,prev[k])
  clip=dict(version=1,clock='shot',baked=True,duration=camera[-1][0],camera=camera,actors=a,props=p);dump(root/target,clip)
  manifest['E09.S01.P'+num]=dict(set='print_canopy',setup='measured',model=V+'e09_printworks.glb',
    dressing={'model':V+'e09_follow_'+g+'.glb'},cast=[{'role':r,'model':V+MODELS[r]+'.glb'} for r in a],clip=target)
 return manifest
def create(root=ROOT,source=None):
 root=Path(root);source=Path(source or root);cp=lambda k,q:load(source/(V+'clips/e09_print_'+ROLES[k]+'_'+q+'.json'))
 first={k:cp(k,'01') for k in ROLES};seed=first['d'];a=seated(seed['actors']);p=props(seed['props'],10,10)
 for k in ('p09_mic_a','p09_mic_b'):p[k]['visible']=[[0,0],[.5,0],[.6,1],[10,1]]
 for name in ROLES.values():shape(name).emit(root/(V+'e09_follow_'+name+'.glb'))
 out=pair(root,ROLES,'calls',('07','08'),a,p,first)
 a,p=room(a,p);prev={k:load(root/next(g['clip'] for g in out.values() if 'e09_print_'+ROLES[k]+'_' in g['clip'])) for k in ROLES}
 add=pair(root,ROLES,'mid',('03','04'),a,p,prev);out.update(add)
 a,p=settle(a,p);prev={k:load(root/next(g['clip'] for g in add.values() if 'e09_print_'+ROLES[k]+'_' in g['clip'])) for k in ROLES}
 out.update(pair(root,ROLES,'end',('05','06'),a,p,prev))
 from e09_station_clearance import fit_baked_station_rails
 fit_baked_station_rails(root)
 existing=load(root/'art/units/E09.json')['shots'];assert all(k not in existing or existing[k].get('clip')==v['clip'] for k,v in out.items())
 merge(root,'E09',{'schema':1,'shots':out},out,replace=True)
 return out
if __name__=='__main__':
 import sys
 create(*sys.argv[1:])
