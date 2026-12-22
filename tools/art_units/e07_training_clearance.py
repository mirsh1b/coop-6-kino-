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
