"""Preserve free conversational gestures while two people turn in the training room.
Only the two free wrists in the two matching 11s views are addressed. No object is owned by either.
"""
from math import cos,sin,pi
def ease(t):t=max(0,min(1,t));return t*t*(3-2*t)
def srow(table,t,smooth=False,yaw=False):
 if t<=table[0][0]:return table[0][1:]
 if t>=table[-1][0]:return table[-1][1:]
 for lo,hi in zip(table,table[1:]):
  if lo[0]<=t<=hi[0]:
   u=(t-lo[0])/(hi[0]-lo[0]);f=ease(u) if smooth else u
   out=[x+(y-x)*f for x,y in zip(lo[1:],hi[1:])]
   if yaw:out[-1]=lo[-1]+((hi[-1]-lo[-1]+540)%360-180)*f
   return out
def protect(raw):
 if raw['duration']!=11:return raw
 for who,side,sg,marks in [('timur','r',-1,(2.25,3.20,7.40,8.35)),('gleb','l',1,(0,.42,7.52,8.35)),('vera','r',-1,(3.0,4.35,7.15,8.75))]:
  actor=raw['actors'][who];h=actor['hands'][side];orig=h['keys'];out=[]
  # Work in the actor's turning body frame, not the room coordinates of the
  # prior pose. A few decimetres forward/to the same side keeps the cloth clear.
  a,b,c,d=marks
  times=sorted({*marks,*[v[0]for v in orig],*[i*.10 for i in range(1,111) if a<i*.10<d]})
  for t in times:
   x,y,z,q=srow(orig,t);w=ease((t-a)/(b-a))*ease((d-t)/(d-c))
   if w>0:
    rx,ry,angle=srow(actor['root'],t,True,True);ang=angle*pi/180;C,S=cos(ang),sin(ang);dx,dy=x-rx,y-ry
    lateral=dx*C+dy*S;forward=dx*S-dy*C
    # Keep the vertical phases and the small angular accents already in the
    # take. An intentionally folded palm cannot cross the button line.
    lead=sg*max(.275,min(.365,sg*lateral));front=max(.255,min(.34,forward))
    x+=(rx+C*lead+S*front-x)*w;y+=(ry+S*lead-C*front-y)*w;q+=(max(q,.86)-q)*w
   out.append([round(v,6)for v in (t,x,y,z,q)])
  h['keys']=out
 return raw


def clear_folder(raw):
 """Raise Vera's free hand on the approach and touch the upper sheet rather
 than crossing the edge from underneath. Envelope in Z/metres, measured
 against the actual deformed skin, not merely the palm IK locator. The other
 three hands, all fingers, audio/camera and shot timing stay.
 """
 if raw['duration']!=11:return raw
 from bisect import bisect_right
 h=raw['actors']['vera']['hands']['r'];keys=h['keys']
 lift=[(7.25,0),(7.63,0),(7.82,.010),(7.98,.0395),(8.105,.043),
       (8.18,.0375),(8.29,.0255),(8.36,.0222),(8.47,.0232),(8.57,.0262),
       (8.72,.0293),(8.84,.0291),(8.96,.0307),(9.08,.0309),(9.20,.0323),
       (9.31,.0310),(9.45,.0303),(9.65,.0299),(9.91,.0293),
       (10.16,.0287),(10.42,.0281),(10.70,.0277),(11,.0277)]
 # Monotone cubic Hermite derivatives make the whole movement C1 (including
 # the release from the unmodified track); no one-frame lift at the table.
 tt=[p[0] for p in lift];zz=[p[1] for p in lift];slopes=[(b-a)/(q-p) for p,q,a,b in zip(tt,tt[1:],zz,zz[1:])]
 deriv=[0]+[0 if a*b<=0 else 2*a*b/(a+b) for a,b in zip(slopes,slopes[1:])]+[0]
 def height(t):
  if t<=tt[0]:return 0.
  ix=max(0,min(len(tt)-2,bisect_right(tt,t)-1));dt=tt[ix+1]-tt[ix];u=(t-tt[ix])/dt
  return ((2*u**3-3*u*u+1)*zz[ix]+(u**3-2*u*u+u)*dt*deriv[ix]+
          (-2*u**3+3*u*u)*zz[ix+1]+(u**3-u*u)*dt*deriv[ix+1])
 times=sorted({*[p[0] for p in keys],*tt,*[round(7.36+j*.04,3) for j in range(92)]})
 out=[]
 for t in times:
  x,y,z,q=srow(keys,t)
  # A 45mm longitudinal and 35mm transverse correction prevents the
  # wrist and forearm crossing their IK singularity on the approach.
  u=ease((t-7.25)/.66)
  out.append([round(v,6) for v in (t,x+.045*u,y-.035*u,z+height(t),q)])
 h['keys']=out
 return raw
