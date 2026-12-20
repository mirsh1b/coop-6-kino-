"""The opening 15s at the end of chapter three. Each spectator sees only their
own private performance: both are fully dressed, putting things away and tying a
shoe out of the other participant's sight. The car's doors run on their actual pivots.
"""
from pathlib import Path
from math import cos,sin,pi
from e03_court_model import Model,ROOT
from e02_street_reels import MODELS,rows,tr,hand,rig,write
from e04_reels import at
from merge_unit import write as merge_unit
V='assets/visual/';X,Y=-3.15,-1.80
def dress(role):
 s=-1 if role=='denis' else 1;w=Model()
 for n,col,r,m in [('sole','484e49',.90,0),('leather','6f6453' if s<0 else '766155',.64,.04),('stitch','ad9e81',.81,0),('lace','4b4945',.84,0),('lining','424944',.9,0),('canvas','5c6358' if s<0 else '63626c',.91,0),('seam','88806d',.87,0),('hardware','8a8e7c',.43,.57),('cotton','c3b9a2',.92,0),('locker','71847c',.66,.25),('pine','ae9372',.8,0)]:w.mat(n,col,r,m)
 # Actual foot shape, tapered toes and narrow heel; layered tread and five
 # separate lace crossings, so an inserted shoe doesn't resemble a lump.
 node='park_spare_shoe'
 ring=[(-.049,-.129),(-.035,-.143),(-.009,-.149),(.023,-.145),(.046,-.131),(.055,-.092),(.054,-.031),(.043,.047),(.039,.099),(.028,.123),(-.027,.123),(-.043,.101),(-.045,.055),(-.051,.004),(-.056,-.081)]
 def shell(scale,z,dy=0):
  return [(x*scale,y*scale+dy,z(yy) if callable(z) else z) for (x,y),yy in zip(ring,[q[1] for q in ring])]
 def walls(o,m,aa,bb):
  for i in range(len(aa)):w.quad(o,m,aa[i],aa[(i+1)%len(aa)],bb[(i+1)%len(aa)],bb[i])
 q=shell(1,0);v=shell(1.015,.022);h=shell(.985,lambda y:.038+.015*(y+.149)/.272);t=shell(.75,lambda y:.051+.062*max(0,1-abs(y-.03)/.145),.008)
 w.mesh[node]['sole'].face(q[::-1]);walls(node,'sole',q,v);walls(node,'leather',v,h);walls(node,'leather',h,t);w.mesh[node]['leather'].face(t)
 for i in range(5):
  y=-.086+i*.020;z=.066+i*.007
  w.tube(node,'lace',(-.024,y,z),(.023,y+.017,z+.004),.0025,6);w.tube(node,'lace',(.024,y,z+.004),(-.023,y+.017,z+.007),.0025,6)
 for i in range(7):
  y=-.1+i*.03;w.box(node,'sole',(0,y,-.001),(.076,.009,.005))
 # The soft canvas bag has sewn gussets, actual handles and an open zip channel.
 n='park_soft_bag';w.box(n,'canvas',(0,0,.097),(.294,.162,.178));w.box(n,'lining',(0,0,.192),(.267,.135,.014))
 for side in (-1,1):
  w.box(n,'seam',(0,side*.084,.144),(.286,.008,.01));w.box(n,'canvas',(0,side*.086,.065),(.213,.009,.082))
  for x in (-.081,.081):w.tube(n,'seam',(x,side*.067,.184),(x,side*.050,.252),.009,10)
  w.tube(n,'seam',(-.081,side*.050,.252),(.081,side*.050,.252),.009,10)
 w.box(n,'hardware',(.101,-.004,.205),(.019,.011,.005))
 # An ordinary opaque cloth wrap: there is no text or private choice encoded in the prop itself.
 n='park_wrap'
 for i in range(14):
  x=-.071+i*.01
  for j in range(10):
   y=-.045+j*.009
   def z(x,y):return .012+.012*sin(16*x+19*y)+.005*cos(45*x)*cos(34*y)
   w.quad(n,'cotton',(x,y,z(x,y)),(x+.01,y,z(x+.01,y)),(x+.01,y+.009,z(x+.01,y+.009)),(x,y+.009,z(x,y+.009)))
 return w
def take(role):
 s=-1 if role=='denis' else 1;rx,ry=X+s*.40,Y-.025
 # Sit slightly turned toward that person's own door. Scale/seat heights and
 # the floor/forward foot marks come from the original fitted four-door mesh.
 a=rig([(0,rx,ry,s*6),(2.3,rx+s*.022,ry-.019,s*9),(4.9,rx+s*.036,ry-.024,s*13),(7.2,rx+s*.012,ry-.015,s*7),(9.7,rx,ry,s*4),(12.3,rx+s*.008,ry-.006,s*7),(15,rx,ry,s*4)],
     [(0,2,s*8,0),(1.2,11,s*11,0),(3.3,27,s*9,2*s),(5.5,31,s*7,2*s),(7.1,13,s*3,0),(9.5,18,-s*4,0),(11.3,8,s*17,s),(13.5,0,s*13,-s),(15,0,s*4,0)],
     [(0,0,0,0),(1.9,9,s*4,0),(3.3,17,s*6,s*3),(4.9,21,s*4,s*4),(6.1,9,s*2,s*2),(8.2,4,0,0),(10.1,10,-s*3,0),(12.6,1,s*2,0),(15,0,0,0)])
 a['drop']=[[0,-.52],[2.5,-.51],[6.3,-.535],[9.3,-.52],[15,-.52]]
 a['feet']={side:[[0,rx+d*.142,ry-.35,.213],[2.1,rx+d*.142,ry-.35,.213],[3.3,rx+d*.150,ry-.29,.256 if d==s else .213],[5.3,rx+d*.15,ry-.28,.256 if d==s else .213],[6.7,rx+d*.153,ry-.34,.213],[15,rx+d*.153,ry-.34,.213]] for side,d in [('l',1),('r',-1)]}
 own='l' if s>0 else 'r';other='r' if s>0 else 'l'
 # Shoe lace contact; it occurs above the raised ankle, not under the floor pan.
 hand(a,own,rows((0,rx+s*.18,ry-.10,.78,.70),(1.57,rx+s*.19,ry-.12,.75,.80),(2.84,rx+s*.19,ry-.19,.52,.89),(3.68,rx+s*.149,ry-.259,.354,.96),(4.65,rx+s*.158,ry-.28,.349,1),(5.28,rx+s*.164,ry-.259,.37,1),(6.35,rx+s*.18,ry-.17,.536,.9),(7.6,rx+s*.225,ry-.14,.75,.85),(10.2,rx+s*.197,ry-.14,.826,.76),(12.3,rx+s*.39,ry+.031,.721,.93),(13.9,rx+s*.29,ry+.02,.78,.55),(15,rx+s*.19,ry-.05,.81,.51)),rows((0,.24),(3.30,.26),(4.16,.60),(5.31,.24),(10,.38),(12.8,.65),(14.6,.19),(15,.19)))
 bag=rows((0,rx-s*.104,ry-.20,.62),(7.8,rx-s*.104,ry-.20,.62),(9.48,rx-s*.09,ry-.185,.636),(10.9,rx-s*.099,ry-.175,.622),(13.5,rx-s*.106,ry-.177,.62),(15,rx-s*.106,ry-.177,.62))
 wr=rows((0,rx-s*.111,ry-.115,.853),(6.7,rx-s*.111,ry-.115,.853),(8.13,rx-s*.126,ry-.148,.907),(9.48,rx-s*.101,ry-.187,.865),(10.24,rx-s*.09,ry-.183,.79),(11.12,rx-s*.091,ry-.181,.774),(15,rx-s*.091,ry-.181,.774))
 hand(a,other,[[t,x+.04*s,y,z+.005,at([[0,1],[9.85,1],[10.9,.63],[11.5,.15],[15,.15]],t)[0]] for t,x,y,z in wr],[[0,.44],[6.75,.41],[9.1,.56],[10.81,.17],[15,.1]])
 door='court_park_leftdoor' if s<0 else 'court_park_rightdoor';angle=42 if s<0 else -42
 p={door:tr((0,0,0,0,0,0,angle),(11.18,0,0,0,0,0,angle),(12.1,0,0,0,0,0,angle*.83),(12.75,0,0,0,0,0,angle*.40),(13.26,0,0,0,0,0,angle*.075),(13.43,0,0,0,0,0,0),(15,0,0,0,0,0,0)),'park_soft_bag':tr(*bag),'park_wrap':{**tr(*wr),'visible':[[0,1],[10.89,1],[10.9,0],[15,0]]},'park_spare_shoe':tr((0,rx-s*.02,ry-.276,.214,-2,0,s*8),(15,rx-s*.02,ry-.276,.214,-2,0,s*8))}
 # Camera stays entirely on the assigned side. An open door makes an honest
 # sightline, followed by the closing glass and a brief final personal reaction.
 cam=[[0,rx+s*1.50,ry+.62,1.30,rx,ry-.03,1.08,44],[1.75,rx+s*1.40,ry+.57,1.27,rx,ry-.055,1.08,44],[3.52,rx+s*1.28,ry+.65,1.17,rx+s*.075,ry-.13,.838,38],[5.48,rx+s*1.22,ry+.60,1.15,rx+s*.08,ry-.14,.81,37],[7.38,rx+s*1.16,ry+.53,1.19,rx,ry-.14,.922,40],[9.62,rx+s*1.16,ry+.40,1.18,rx-s*.06,ry-.12,.863,43],[11.13,rx+s*1.18,ry+.35,1.19,rx,ry-.07,.977,43],[13.2,rx+s*1.24,ry+.27,1.23,rx,ry-.04,1.13,44],[15,rx+s*1.27,ry+.245,1.26,rx,ry-.06,1.16,45]]
 return a,p,cam
def create(root=ROOT,merge=True):
 root=Path(root);ent={}
 for i,(r,l) in enumerate([('denis','d'),('vera','v')],1):
  a,p,c=take(r);md=V+f'e03_park_kit_{l}.glb';dress(r).emit(root/md);fp=V+f'clips/ce03s05p0{i}.json';write(root/fp,dict(version=1,clock='shot',baked=True,duration=15,camera=c,actors={r:a},props=p));ent[f'E03.S05.P0{i}']=dict(set='courtyard',setup='measured',model=V+'e03_park_car.glb',dressing=dict(model=md),cast=[dict(role=r,model=V+MODELS[r]+'.glb')],clip=fp)
 if merge:merge_unit(root,'E03',dict(schema=1,shots=ent),ent,replace=True)
 return ent
if __name__=='__main__':
 import sys
 create(merge='--no-merge' not in sys.argv)
