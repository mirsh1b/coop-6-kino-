"""One original shared shelf cart for archive E05.S03/S04, authored in local Blender metres.
review_trolley is the centre of its ground footprint, plus four independent wheel pivots.
Labels and private evidence are never baked into the trolley. Body excludes wheels.
"""
from math import sin,cos,pi
WHEELS={f'review_wheel_{i}':(x,y,.084) for i,(x,y) in enumerate([(-.324,-.206),(.324,-.206),(-.324,.206),(.324,.206)])}
def review_station_model(w):
 for name,col,r,m in [('review_enamel','4d6765',.44,.36),('review_alum','9caaa7',.36,.63),('review_oak','bfa780',.71,0),('review_veneer','8a765c',.74,0),('review_tire','444c48',.88,0),('review_grip','5d6152',.83,0),('review_screw','9fa79d',.29,.72)]:w.mat(name,col,r,m)
 n='review_trolley';B=lambda m,p,s:w.box(n,m,p,s);T=lambda m,a,b,r,k=10:w.tube(n,m,a,b,r,k)
 B('review_enamel',(0,0,.837),(.80,.54,.04));B('review_oak',(0,0,.8595),(.792,.531,.025))
 B('review_veneer',(0,-.264,.858),(.783,.003,.012))
 for xx in (-.356,.356):
  for yy in (-.229,.229):T('review_enamel',(xx,yy,.149),(xx,yy,.828),.018,14)
  T('review_alum',(xx,-.235,.382),(xx,.235,.382),.010,10)
 for yy in (-.228,.228):
  T('review_alum',(-.355,yy,.390),(.355,yy,.390),.013,10)
 B('review_enamel',(0,0,.398),(.746,.482,.017))
 for xx in (-.30,.30):
  T('review_alum',(xx,.237,.838),(xx,.237,.971),.011,12);T('review_alum',(xx,.237,.971),(xx,.264,.971),.011,12)
 T('review_grip',(-.310,.265,.971),(.310,.265,.971),.014,16)
 T('review_enamel',(.373,0,.848),(.373,0,1.653),.022,16)
 B('review_grip',(.373,0,1.653),(.048,.048,.009))
 for xx in (-.334,.334):
  for yy in (-.213,.213):T('review_screw',(xx,yy,.871),(xx,yy,.8730),.0052,10)
 for wheel,(x,y,z) in WHEELS.items():
  T('review_alum',(x,y,.129),(x,y,.171),.014,10);B('review_alum',(x,y,.142),(.058,.024,.022))
  for xx in (-.026,.026):B('review_enamel',(x+xx,y,z+.023),(.005,.024,.059))
  w.tube(wheel,'review_tire',(-.022,0,0),(.022,0,0),.084,24)
  for side in (-1,1):
   w.tube(wheel,'review_alum',(side*.023,0,0),(side*.025,0,0),.050,18)
   w.tube(wheel,'review_screw',(side*.025,0,0),(side*.028,0,0),.009,10)
   for i in range(5):
    q=i*2*pi/5;w.tube(wheel,'review_enamel',(side*.0254,.035*cos(q),.035*sin(q)),(side*.0257,.035*cos(q),.035*sin(q)),.0050,7)
 return n,dict(WHEELS)

