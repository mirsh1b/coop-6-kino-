"""One tailored coat, folded over the chair then worn; matching mesh vertices rather than a prop swap.
Coordinates for each station are Blender metres relative to the coat's hanger point.
"""
from math import sin,cos,pi,sqrt,exp,atan2
def dent(x,y,z):
 r=(x*x+y*y)**.5
 if not r:return x,y,z
 a=atan2(y,x)+.63;theta=atan2(sin(a),cos(a));loss=.00205*exp(-.5*((theta/.255)**2+((z-.0122)/.0038)**2))
 return x*(1-loss/r),y*(1-loss/r),z-.00038*loss/.00205
def forms(emit):
 # emit one quad/triangle at a time, carrying the original fibre direction across the transition.
 def surface(nu,nv,fun,mat):
  arr=[[fun(i/nu,j/nv) for i in range(nu+1)] for j in range(nv+1)]
  for iy in range(nv):
   for ix in range(nu):
    pts=[arr[iy][ix],arr[iy][ix+1],arr[iy+1][ix+1],arr[iy+1][ix]];emit(pts,mat)
 def tube(a,b,r,n,mat):
  # Each centre path is independently oriented, preserving the sleeve opening as it unfolds.
  def ring(seq,j):
   A=seq[max(0,j-1)];B=seq[min(len(seq)-1,j+1)];t=[B[k]-A[k] for k in range(3)];ln=sqrt(sum(q*q for q in t));t=[q/ln for q in t]
   up=(0,0,1) if abs(t[2])<.87 else (0,1,0);u=(t[1]*up[2]-t[2]*up[1],t[2]*up[0]-t[0]*up[2],t[0]*up[1]-t[1]*up[0]);ln=sqrt(sum(q*q for q in u));u=tuple(q/ln for q in u);v=(t[1]*u[2]-t[2]*u[1],t[2]*u[0]-t[0]*u[2],t[0]*u[1]-t[1]*u[0]);w=r[j] if isinstance(r,list) else r
   return [tuple(seq[j][k]+w*(u[k]*cos(i*2*pi/n)+v[k]*sin(i*2*pi/n)) for k in range(3)) for i in range(n)]
  ra=[ring(a,i) for i in range(len(a))];rb=[ring(b,i) for i in range(len(b))]
  for j in range(len(a)-1):
   for i in range(n):k=(i+1)%n;emit([(ra[j][i],rb[j][i]),(ra[j][k],rb[j][k]),(ra[j+1][k],rb[j+1][k]),(ra[j+1][i],rb[j+1][i])],mat)
 def fr(s,u,v):
  # Resting, front panels have small folds and a dropped hem. Worn, each wraps around to the side seam.
  r=(s*(.011+.233*u+.047*v),-.078+.223*v+.015*sin(11*u+v)*(.35+v),.018-.584*v+.019*sin(11*u+.8)*v+.054*sin(pi*u)*(1-v))
  w=(s*(.023+.203*sin(u*pi*.53)+.02*v+.009*sin(2*pi*v)*u),-.113+.112*u*u-.026*sin(pi*v)+.010*cos(11*u+v)*(.33+v),.014-.663*v+.048*sin(pi*u)*(1-v)+.014*cos(9*u+1.1)*v)
  return r,w
 for s in (-1,1):
  surface(13,17,lambda u,v:fr(s,u,v),'wool')
  # A genuinely folded lapel with a second material edge, not a painted line on the skin.
  def lap(u,v):
   r,w=fr(s,.07+.41*u*(1-.63*v)+.01*v,.04+.34*v);return ((r[0],r[1]-.006-.012*sin(pi*u),r[2]+.007),(w[0],w[1]-.004-.016*sin(pi*u),w[2]+.006))
  surface(5,9,lap,'wool')
  for u in (.06,.68,.99):
   q=[fr(s,u,j/20) for j in range(21)]
   tube([tuple(v- (.0013 if i==1 else 0) for i,v in enumerate(r)) for r,w in q],[tuple(v- (.0012 if i==1 else 0) for i,v in enumerate(w)) for r,w in q],.00135,5,'claret')
  rest=[(s*.192,-.032,.037),(s*.232,-.040,.007),(s*.270,-.008,-.099),(s*.251,.022,-.205),(s*.240,.072,-.325),(s*.23,.100,-.375)]
  worn=[(s*.175,.009,.018),(s*.213,-.001,-.014),(s*.247,-.012,-.135),(s*.261,-.052,-.258),(s*.271,-.101,-.360),(s*.271,-.113,-.396)]
  tube(rest,worn,[.054,.067,.059,.054,.047,.044],16,'wool');tube(rest[-2:],worn[-2:],[.049,.047],16,'claret')
  # Topstitched cuff and the line down one sleeve.
  tube([(x,y-.012,z-.02) for x,y,z in rest[1:]],[(x,y-.021,z-.019) for x,y,z in worn[1:]],.0018,6,'claret')
 def back(u,v):
  u=2*u-1
  r=(.238*u*(1+.12*v),.097-.015*v+.019*sin(u*9+.5)*v,.068-.61*v-.028*u*u+.012*sin(9*u)*v)
  w=(u*(.21+.047*v),.014+.121*(1-u*u)+.014*cos(7*u+v)*(.3+v),.048-.684*v-.022*u*u+.014*sin(8*u+.3)*v)
  return r,w
 surface(20,18,back,'wool')
 for v0,th in ((.09,.009),(.962,.006)):
  q=[back(i/32,v0) for i in range(33)];tube([tuple(v+(.0012 if k==1 else th*.1) for k,v in enumerate(r)) for r,w in q],[tuple(v+(.0012 if k==1 else th*.1) for k,v in enumerate(w)) for r,w in q],.0014,6,'claret')
 def collar(u,v):
  th=(-.88+(1.76*u))*pi
  return ((.149*sin(th)*(1+.18*v),.014+.078*cos(th)*(1+.35*v),.064+.029*v-.045*abs(sin(th))),(.126*sin(th)*(1+.23*v),.013+.09*cos(th)*(1+.36*v),.052+.042*v-.042*abs(sin(th))))
 surface(21,4,collar,'wool')
