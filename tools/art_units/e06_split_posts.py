"""Existing E06.S05 15–34s injury outcomes. Two simultaneous civilian posts;
no other role's records, names, routes, voices, or combat mechanics in a grant.
All lengths in metres, Blender XYZ. Generate with --attach in a clean worktree."""
from pathlib import Path
from math import sin,cos,pi,radians
from e02_street_reels import ROOT,MODELS,write,load,rig,tr,rows,hand
from e04_balance import bake
from e04_reels import at
from e03_court_model import Model,texture_from_set
from e06_relief_square import V,palettes
from merge_unit import write as merge
D=19
def materials():
 m=palettes(Model());m.maps.update(w=texture_from_set('oak-albedo'),p=texture_from_set('plaster-albedo'))
 m.mat('floor','bba48a',.77,0,'w');m.mat('paint','c7ccc1',.88,0,'p')
 for k,h,r,me in [('linen','c9c0a3',.93,0),('thread','a99e82',.92,0),('pipe','798782',.51,.47),('blueink','507694',.83,0),('bottle','869f98',.28,.19),('screen','46626b',.26,.19),('frame','555857',.49,.42),('paperedge','a59e84',.89,0)]:m.mat(k,h,r,me)
 return m
def room(path,clinic):
 m=materials();n='clinic_room' if clinic else 'dispatch_room'
 B=lambda material,pt,size:m.box(n,material,pt,size);T=lambda mat,a,b,r:m.tube(n,mat,a,b,r,12)
 from e06_interiors import fitout,pack_detail
 fitout(m,clinic)
 B('floor',(0,.2,-.07),(5.25,4.65,.14));B('paint',(-2.51,.15,1.50),(.14,4.62,3))
 B('paint',(2.54,.18,1.5),(.14,4.67,3));B('rail',(0,2.35,.11),(5.20,.06,.22));B('rail',(-2.43,.16,.11),(.07,4.64,.22))
 for x in (-.77,.77):
  for y in (-.25,.33):T('pipe',(x,y,.04),(x,y,.954),.021);B('rubber',(x,y,.03),(.052,.053,.056))
 B('sill',(1.81,1.95,.43),(.91,.67,.85));B('rail',(1.81,1.95,.874),(.95,.71,.038))
 for k in range(3):
  B('tile',(1.81,1.61,.195+.25*k),(.85,.031,.216));B('pipe',(1.81,1.58,.22+.25*k),(.18,.041,.018))
 if clinic:
  T('pipe',(-2.20,-.61,2.51),(-2.20,1.52,2.51),.019)
  for j in range(36):
   y=1.38-j*.041;x=-2.15+.035*sin(j*1.07)
   m.quad(n,'linen',(x,y,.32),(x+.032*sin((j+1)*1.07),y-.041,.329),(x+.027*sin((j+1)*1.07),y-.041,2.43),(x,y,2.43))
   if j%3==0:T('pipe',(x,y,2.44),(-2.20,y,2.51),.005)
  for i in range(5):
   x=1.52+i*.105;T('bottle',(x,1.77,.895),(x,1.77,1.035+i%2*.043),.038);T('tile',(x,1.77,1.035+i%2*.043),(x,1.77,1.069+i%2*.043),.024)
 else:
  B('oak',(.96,2.38,1.80),(1.14,.053,.75))
  for j in range(9):B('tile',(.62+j%4*.19,2.344,1.62+(j//4)*.17),(.109,.015,.122));B('pipe',(.62+j%4*.19,2.331,1.671+(j//4)*.17),(.011,.013,.011))
  for j in range(4):B('blueink' if j%2 else 'seat',(1.56+j*.13,1.78,1.04),(.09,.18,.29))
 m.emit(path);pack_detail(path)
def wrap(m,n,rad,width):
 # Soft, overlapping strips along local glTF Y (Blender Z). No closed cap
 # cutting across the sleeve, asymmetric seam ribs and three topstitches.
 for row in range(5):
  for j in range(24):
   def corner(a,side):
    phi=2*pi*a/24;r=rad*(1+.035*sin(3*phi+.73*row));z=-width/2+row*width*.19+.009*sin(phi+.49*row)+side*width*.26
    return (r*cos(phi),r*.87*sin(phi),z)
   m.quad(n,'linen' if row%3 else 'thread',corner(j,0),corner(j+1,0),corner(j+1,1),corner(j,1))
   if j in (3,4,5):m.tube(n,'seams',corner(j,1),corner(j+1,1),.0014,6)
def props(where,tag):
 m=materials()
 if tag=='d':
  wrap(m,'return_wrist_cuff',.056,.090)
  from e06_desk_props import tablet
  m.mat('gasket','434643',.87,.02);tablet(m,'return_tablet')
 elif tag=='v':
  from e06_desk_props import chart
  wrap(m,'return_shoulder_wrap',.093,.138)
  for side,n in [(1,'gate_chart_fold'),(-1,'gate_chart_base')]:
   chart(m,n,side)
   # The two leaves meet on a straight physical hinge instead of a teleporting flat texture.
   m.box(n,'paper',(0,side*.091,0),(.349,.182,.003));m.box(n,'paperedge',(.004,side*.173,.002),(.335,.002,.001))
   for j in range(3):m.box(n,'thread',(-.132+j*.103,side*.089,.002),(.002,.158,.001))
   m.box(n,'blueink',(.028,side*.089,.003),(.007,.16,.002))
   for j in range(3):m.box(n,'blueink',(.026+j*.016,side*.099,.004),(.01,.004,.001))
 else:
  n='relief_satchel';m.box(n,'cloth',(0,0,-.125),(.256,.143,.178));m.box(n,'seams',(0,-.073,-.123),(.188,.007,.078))
  for x in (-.079,.079):
   m.tube(n,'seams',(x,-.026,-.058),(x,-.013,.018),.009,10)
  m.tube(n,'seams',(-.079,-.013,.018),(.079,-.013,.018),.011,12)
  m.box(n,'amber',(.053,-.080,-.12),(.025,.007,.014))
 m.emit(where)
def person(track,heavy=0):
 a=rig(track,[(0,5,-2,0),(2.7,10,7,1),(4.5,17,-6,-2),(7.5,11,3,1),(10.1,15,-9,2),(14.6,4,5,0),(17,6,-3,-1),(19,5,3,0)],[(0,3,1,0),(3.1,7,-2,1),(6.1,10,3,-2),(9.9,7,1,0),(14,9,2,-1),(17.2,3,-1,0),(19,2,0,0)],[(0,-.006),(4,-.038-heavy),(7,-.034-heavy),(12,-.019),(19,-.007)]);bake(a,D);return a
def held(a,side,k,g):
 hand(a,side,rows(*k),rows(*g));a['hands'][side]['pad']='palm_locked'
def indoor(tag):
 den=tag=='d';who='denis' if den else 'vera';a={who:person([(0,-.30,.72,8),(2.4,-.28,.715,9),(5.1,-.28,.66,9),(8,-.25,.64,13),(11.3,-.25,.66,15),(14,-.27,.68,10),(17,-.30,.73,3),(19,-.31,.76,1)],.045)}
 p={}
 if den:
  a['adulta']=person([(0,.51,1.64,-11),(2.4,.51,1.16,-24),(4.9,.45,.69,-19),(7.1,.38,.63,-23),(10.7,.34,.62,-24),(12.6,.38,.70,-13),(15.4,.55,1.04,65),(19,.83,1.43,111)]);a['adulta']['costume']='everyday'
  p['return_wrist_cuff']={'worn':{'actor':'denis','bone':'lowerarm_r','offset':[0,.199,0]}}
  # Support the injured right wrist at his waist; the free left hand slides the tablet on the desk.
  held(a[who],'r',[(0,-.462,.52,1.02,.92),(6,-.424,.51,1.035,1),(12,-.425,.51,1.019,1),(19,-.463,.56,1.035,.9)],[(0,.023),(19,.025)])
  track=[(0,-.165,.30,1.001),(2.4,-.165,.30,1.001),(4.8,-.14,.244,1.001),(7.4,.047,.237,1.001),(8.7,.077,.235,1.001),(10.6,.138,.235,1.001),(11.8,.18,.30,1.095),(13.2,.226,.399,1.093),(15.4,.445,.77,1.12),(17,.68,1.00,1.094),(19,.91,1.14,1.081)]
  
  ts=sorted(set([v[0] for v in track]+[1.2,3.4,7.8,9,9.3,9.9,10.5,11.1,12.4,16]))
  p['return_tablet']=tr(*[[t,*at(track,t)] for t in ts]);
  for role,side,offset,weight in [(who,'l',(-.115,.057,.032),[(0,0),(1.2,.1),(2.4,1),(7.8,1),(9.3,.0),(19,0)]),('adulta','r',(.113,.066,.029),[(0,0),(7,0),(8.7,.48),(9.3,1),(19,1)])]:
   held(a[role],side,[[t,*[q+v for q,v in zip(at(track,t),offset)],at(weight,t)[0]]for t in ts],[(0,.1),(6,.38),(9,.43),(19,.45 if role=='adulta' else .08)])
  # Sliding is a fingertip-on-bezel action. The prior 32mm palm target
  # drove the skinned fingertips below the physical desk; releasing from the
  # same point sent the wrist through the desk edge. Approach from its back,
  # contact the top bevel and withdraw rearward BEFORE releasing to the hip.
  track_out=p['return_tablet']['transform'];reach=[]
  for t in sorted(set([k/12 for k in range(131)]+[.60,1.3,2.4,7.8,8.25,8.85,9.4,10.2,10.8,19.])):
   x,y,z=at(track_out,t)[:3]
   pad=at([(0,.0714),(2.5,.0712),(3.5,.0720),(4.8,.0726),(5.6,.0734),(6.35,.0750),(7.4,.0758),(19,.0758)],t)[0]
   touch=(x-.115,y+.057,z+pad-.0016,1)
   q=at([(0,-.17,.54,1.01,1),(.60,-.18,.54,1.085,1),(1.3,-.245,.49,1.109,1),
         (2.4,*touch),(7.8,*touch),(8.25,.01,.46,1.116,1),(8.85,-.06,.59,1.13,1),
         (9.4,-.085,.64,1.10,1),(10.2,-.08,.67,.91,.2),(10.8,-.08,.73,.85,0),(19,-.08,.73,.85,0)],t)
   reach.append([round(t,6),*q])
  a[who]['hands']['l']['keys']=reach
  aim=[(0,-1.12,-.98,1.63,-.26,.55,1.28,37),(2.65,-1.03,-.83,1.57,-.365,.51,1.13,42),(4.42,-.726,-.53,1.411,-.13,.28,1.081,42),(7.6,-.48,-.64,1.437,.018,.261,1.031,46),(10.9,-.35,-.65,1.47,.15,.25,1.037,44),(13.1,-.25,-.53,1.47,.22,.38,1.16,42),(16,.21,-.74,1.53,.39,.85,1.34,36),(19,-.89,-1.07,1.56,-.27,.65,1.38,39)]
 else:
  a[who]=person([(0,-.303,.671,5),(2.3,-.312,.545,-4),(5.8,-.324,.537,-2),(8.2,-.33,.559,2),(11,-.31,.595,4),(16,-.315,.621,8),(19,-.307,.724,9)],.080)
  p['return_shoulder_wrap']={'worn':{'actor':'vera','bone':'upperarm_l','offset':[0,.055,0]}}
  p['gate_chart_base']=tr((0,-.26,.225,1.003),(19,-.26,.225,1.003))
  angles=[(0,169),(2.6,169),(4.9,146),(6.4,91),(7.6,44),(9.4,5),(10.1,0),(19,0)]
  p['gate_chart_fold']=tr(*[(t,-.26,.225,1.007,theta)for t,theta in angles])
  ts=sorted(set([i/8 for i in range(153)]+[q[0] for q in angles]))
  wrist=[(0,0),(1.9,0),(2.6,1),(8.5,1),(10.1,.96),(10.9,0),(12.3,0),(13,1),(16.4,1),(17,0),(19,0)]
  def touch(t):
   ph=radians(at(angles,t)[0]);x=-.40;y=.225+.139*cos(ph)-.010*sin(ph);z=1.007+.139*sin(ph)+.010*cos(ph)
   if t>11:x=-.33+.10*at([(11,0),(13,1),(15.5,1.04),(16.4,1.02),(19,0)],t)[0];y=.323;z=1.023
   return [t,x,y,z,at(wrist,t)[0]]
  held(a[who],'r',[touch(t) for t in ts],[(0,.08),(2.6,.37),(8.5,.4),(10.9,.04),(14,.19),(19,.07)])
  held(a[who],'l',[(0,-.137,.595,1.142,.97),(6,-.117,.51,1.155,.97),(11,-.108,.515,1.12,.96),(19,-.106,.565,1.15,.95)],[(0,.06),(19,.06)])
  aim=[(0,.69,-.94,1.56,-.25,.61,1.33,40),(2.2,.57,-.815,1.55,-.19,.61,1.35,47),(4.8,-.97,-.51,1.56,-.32,.19,1.11,43),(7.9,-.924,-.47,1.54,-.28,.228,1.095,46),(10.7,-.82,-.38,1.52,-.274,.17,1.028,45),(14.1,-.72,-.18,1.83,-.245,.23,1.03,42),(16.8,-.90,-.59,1.56,-.26,.46,1.19,42),(19,-1.03,-.79,1.61,-.3,.6,1.38,38)]
 return a,p,aim
def field(who):
 # The civilian is already on the pavement, in front of the actual cream bus door.
 # The seam and three adult performances travel toward the shelter on dry, unobstructed ground.
 a={who:person([(0,3.46,2.25,128),(2,3.86,2.43,130),(4.1,4.63,2.89,111),(5.6,4.77,2.94,109),(8,4.8,2.94,101),(10,4.76,2.96,94),(11.9,4.58,2.91,13),(14,4.00,3.12,-74),(16.3,3.69,3.58,-137),(19,3.42,4.49,-172)]),
 'adultb':person([(0,5.83,3.68,-7),(1.8,5.78,3.38,-27),(4,5.48,3.05,-67),(5.5,5.37,2.97,-78),(8.1,5.33,2.94,-93),(9.7,5.36,2.984,-99),(12,5.10,3.07,-125),(14.1,4.49,3.21,-110),(16.1,4.00,3.61,-138),(19,3.71,4.64,-162)]),
 'porterb':person([(0,4.42,2.22,123),(3.7,4.80,2.13,144),(6,5.37,2.25,174),(9.6,5.51,2.33,-160),(12,5.46,2.70,-129),(16,4.67,3.44,-133),(19,3.91,4.33,-151)])}
 for r in ['adultb','porterb']:a[r]['costume']='everyday'
 bag=[(0,5.66,3.51,.973),(1.8,5.58,3.21,.984),(4,5.31,2.77,.98),(5.5,5.20,2.76,.989),(6.9,5.094,2.796,1.102),(8.1,5.05,2.831,1.12),(9.7,5.014,2.812,1.043),(10.9,4.92,2.75,.98),(12,4.46,2.673,.987),(14,3.80,2.943,.98),(16.3,3.507,3.672,1.012),(19,3.26,4.61,.987)]
 times=sorted(set([v[0] for v in bag]+[4.9,6.6,7.4,7.8,8.35,8.7,9.3,10.1,12.5]));p={'relief_satchel':tr(*[[t,*at(bag,t)] for t in times])}
 for r,side,off,wgt in [('adultb','l',.058,[(0,1),(7.8,1),(8.35,.96),(8.7,.38),(9.3,0),(19,0)]),(who,'r',-.058,[(0,0),(4.9,0),(6.6,.38),(7.4,1),(19,1)])]:
  held(a[r],side,[[t,at(bag,t)[0]+off,at(bag,t)[1]-.013,at(bag,t)[2]+.025,at(wgt,t)[0]] for t in times],[(0,.51 if r=='adultb' else .1),(7.3,.49),(8.35,.48),(9.3,.06 if r=='adultb' else .51),(19,.15 if r=='adultb' else .47)])
 aim=[(0,3.60,1.27,1.63,5.68,3.44,1.37,36),(2.0,3.68,1.35,1.58,5.57,3.24,1.38,36),(4.3,4.05,1.55,1.48,5.32,2.93,1.18,41),(6.2,4.66,1.73,1.44,5.14,2.83,1.08,44),(8.1,4.76,1.77,1.43,5.05,2.83,1.125,46),(10.1,4.45,1.7,1.47,4.93,2.79,1.09,43),(13.3,3.37,1.62,1.59,4.34,3.06,1.19,37),(16.1,2.82,2.05,1.63,3.76,3.59,1.25,37),(19,2.50,2.59,1.65,3.70,4.51,1.36,36)]
 if who=='denis':
  for n,row in enumerate(aim):
   t,x,y,z,u,v,h,l=row;aim[n]=(t,x-.32,y+.035,z+.045,u-.035,v,h-.072,l-2)
 return a,p,aim
def emit(root=ROOT,attach=False):
 root=Path(root); dest=root/V;unit={'schema':1,'shots':{}};now=load(root/'story/episodes/E06.json')['scenes']['E06.S05']['shots']
 for num,seat,indoor_tag,var in [(3,'denis','d','R1'),(4,'vera',None,'R1'),(5,'denis',None,'R2'),(6,'vera','v','R2')]:
  key=f'E06.S05.P{num:02}';decl=next(z for z in now if z['id']==key);assert(decl['visibility'],decl['variant'],decl['atMs'],decl['durationMs'])==(seat,var,15000,19000)
  suffix=indoor_tag or 'field';dr='e06_return_'+suffix+'.glb';props(dest/dr,suffix);path=V+f'clips/e06_split_p{num:02}.json'
  if indoor_tag:base=f'e06_return_room_{indoor_tag}.glb';room(dest/base,indoor_tag=='d');a,p,c=indoor(indoor_tag);setup='inquiry'
  else:base='e06_shelter.glb';a,p,c=field(seat);setup='relief'
  write(root/path,{'version':1,'clock':'shot','baked':False,'duration':D,'camera':rows(*c),'actors':a,'props':p})
  unit['shots'][key]={'set':setup,'setup':'measured','model':V+base,'dressing':{'model':V+dr},'cast':[{'role':r,'model':V+MODELS[r]+'.glb'} for r in a],'variantOnly':True,'performances':{var:{'clip':path}}}
 write(root/'tools/art_units/e06_split_map.json',unit)
 if attach:merge(root,'E06',unit,unit['shots'])
if __name__=='__main__':
 import sys
 emit(attach='--attach' in sys.argv)
