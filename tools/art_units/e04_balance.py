"""Bake foot plants in world metres BEFORE the two independently framed cuts.
A stance stays fixed. Travel and changes of direction accumulate across all root
keys, not reset at every endpoint. Use the actual actor's previous planted
marks when two alternate paths join a scene. Existing authored foot targets win.
"""
from math import hypot,sin,cos,radians,pi,ceil
from bisect import bisect_right
def clamp(x):return max(0.,min(1.,x))
def ease(t):return t*t*(3-2*t)
def vector(rows,t):
 times=[k[0] for k in rows];i=max(0,min(len(rows)-1,bisect_right(times,t)-1));a,b=rows[i],rows[min(i+1,len(rows)-1)];f=ease(clamp((t-a[0])/(b[0]-a[0]))) if b[0]>a[0] else 0
 return a[1]+(b[1]-a[1])*f,a[2]+(b[2]-a[2])*f,a[3]+((b[3]-a[3]+180)%360-180)*f
def foot(q,side):
 x,y,a=q;v=radians(a);j=(1 if side=='l' else -1);return x+.136*j*cos(v)+.02*j*sin(v),y+.136*j*sin(v)-.02*j*cos(v),.074
def simplify(rows,tol=.005):
 # Maximum positional error under line interpolation in a segment; reduce only
 # the authored trajectory, never the essential lift and landing heights.
 if len(rows)<3:return rows
 def rec(a,b):
  if b-a<=1:return [rows[a]]
  x,y=rows[a],rows[b];best=0.;ii=a
  for i in range(a+1,b):
   z=rows[i];f=(z[0]-x[0])/(y[0]-x[0]);e=max(abs(z[j]-(x[j]+(y[j]-x[j])*f)) for j in (1,2,3))
   if e>best:best=e;ii=i
  return rec(a,ii)+rec(ii,b) if best>tol else [x]
 return rec(0,len(rows)-1)+[rows[-1]]
def bake(actor,end,previous=None):
 if actor.get('feet'):return actor['feet']
 roots=actor['root'];start=roots[0][0];s0=vector(roots,start);feet=previous.copy() if previous else {k:foot(s0,k) for k in ('l','r')}
 acc={k:[] for k in feet};swing=None;preferred='r';last=start
 for i in range(ceil((end-start)*30)+1):
  now=min(end,start+i/30);q=vector(roots,now);desired={k:foot(q,k) for k in feet}
  if swing:
   k,t0,dt,old,goal=swing;f=clamp((now-t0)/dt);u=ease(f);feet[k]=tuple(old[j]+(goal[j]-old[j])*u for j in range(2))+(old[2]+(goal[2]-old[2])*u+.068*sin(pi*f)**1.35,)
   if f>=1-1e-8:swing=None;last=now;preferred='r' if k=='l' else 'l'
  if swing is None and now-last>=.03 and end-now>.16:
   d={k:hypot(feet[k][0]-desired[k][0],feet[k][1]-desired[k][1]) for k in feet}
   k=preferred if d[preferred]>.11 else max(d,key=d.get)
   speed=hypot(*(a-b for a,b in zip(vector(roots,min(end,now+.20))[:2],q[:2])))/.20
   # At low speed a genuine settling step is allowed, not an idle foot shuffle.
   if d[k]>(.14 if speed>.08 else .10):
    dt=min(end-now,max(.23,min(.43,.32/max(.75,speed))));goal=foot(vector(roots,min(end,now+dt+.12)),k)
    dx=goal[0]-feet[k][0];dy=goal[1]-feet[k][1];length=hypot(dx,dy)
    if length>.78:goal=(feet[k][0]+dx*.78/length,feet[k][1]+dy*.78/length,.074)
    swing=(k,now,dt,feet[k],goal)
  for k in feet:
   row=[round(now,6),*[round(v,5) for v in feet[k]]]
   if not acc[k] or row[0]>acc[k][-1][0]:acc[k].append(row)
 actor['feet']={k:simplify(track) for k,track in acc.items()};return actor['feet']
