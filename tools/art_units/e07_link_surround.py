"""The ends of an existing city underpass. Ordinary civic space, not another
camera village: the two existing paved paths run into the municipal square;
the other opening is the working garage's service court. Units are metres.
No story objects, private text, actors, lights or camera changes here.
"""
from math import sin,cos,pi

def dress(m):
 def B(g,n,p,s):m.box('link7_'+g,n,p,s)
 def T(g,n,a,b,r,N=8,r2=None):m.tube('link7_'+g,n,a,b,r,N,r2)
 def Q(g,n,*p):m.quad('link7_'+g,n,*p)
 def slab(g,n,x0,x1,y0,y1,z):B(g,n,((x0+x1)/2,(y0+y1)/2,z-.18),(x1-x0,y1-y0,.36))
 # Below the old forecourt and pavement; no coplanar surface, overlay or opaque
 # stock wall is replaced. Public materials are shared with the older bays.
 # A lower carriageway around the raised concrete walk leaves the old exposed
 # curb faces intact; a level filler originally hid the lowest 5–10 cm.
 slab('paving','paving',-95,95,-88,96,-.318)
 slab('paving','road',-1.32,1.32,16.98,17.43,-.024)
 slab('paving','road',-2.03,2.03,17.41,25.15,-.025)
 slab('paving','road',-44,42,25.14,31.43,-.024)
 slab('paving','road',-34,34,-23,-17.21,-.019)
 for side in (-1,1):
  x=side*2.72;slab('paving','dry',x-1.071,x+1.071,17.26,23.88,.039)
  for y in [17.82,18.55,19.28,20.01,20.74,21.47,22.20,22.93,23.66]:slab('paving','seam',x-1.037,x+1.037,y,y+.013,.044)
  slab('paving','sill',x-.09+side*.96,x+.09+side*.96,17.29,23.87,.070)
 # The old retaining walls end at their actual corner and turn into flanking
 # planter beds, leaving the central public route open at full width.
 for side in (-1,1):
  x=side*6.38;B('square','struct',(x,19.32,.22),(2.73,3.98,.49));B('square','earth',(x,19.33,.478),(2.49,3.74,.039))
  T('square','bark',(x,19.5,.498),(x+.11,19.4,2.67),.133,9,.081)
  # Layered deciduous crowns; independent branch forks and lobed silhouettes
  # can be read from the square. No conical billboard or random object scatter.
  for j,(xx,yy,zz,r)in enumerate([(-.74,.22,2.94,1.08),(.76,.38,3.13,1.17),(.07,-.73,3.35,1.05),(-.21,.80,3.51,.91),(.03,.07,4.03,1.10)]):
   tx,ty=x+xx,19.5+yy;T('square','bark',(x+.065,19.46,1.92+.10*j),(tx,ty,zz+.05),.067,7,.037)
   sections=[];levels=6;steps=13
   for ring in range(1,levels):
    vert=pi*ring/levels-pi/2;pts=[]
    for i in range(steps):
     ang=i*2*pi/steps;wave=1+.088*sin(3*ang+.7*j)+.048*cos(5*ang+ring*.7+side);rr=r*cos(vert)*wave
     pts.append((tx+rr*cos(ang),ty+.88*rr*sin(ang),zz+r*.86*sin(vert)+.050*sin(2*ang+.41*ring)))
    sections.append(pts)
   gr='link7_square';mesh=m.mesh[gr]
   for i in range(steps):
    k=(i+1)%steps;mesh['leaf_inner'].face([(tx,ty,zz-r*.83),sections[0][k],sections[0][i]])
    for z in range(len(sections)-1):
     finish='leaf_upper'if z>=2 and (i+2*j)%5==0 else 'leaf_inner'if z==0 and (i+j)%3==0 else 'leaf';mesh[finish].face([sections[z][i],sections[z][k],sections[z+1][k],sections[z+1][i]])
    mesh['leaf_upper'].face([sections[-1][i],sections[-1][k],(tx,ty,zz+r*.91)])
 for x in (-5.85,5.85):
  B('square','pine',(x,23.21,.48),(2.06,.40,.093));B('square','pine',(x,23.43,.79),(2.06,.072,.296))
  for q in (x-.72,x+.72):B('square','rail',(q,23.26,.24),(.09,.46,.48))
 for x in (-1.35,-.67,0,.67,1.35):slab('paving','white',x-.16,x+.16,25.38,30.96,-.017)
 # North: an offset public reception block with a real arcaded walk, a glazed
 # entrance, transoms and returns. Its scale follows the old reinforced viaduct.
 def frontage(cx,cy,w,d,stories,orientation,finish,porch=False):
  # Local dimensions (front width u, depth v). Positive v points *outward*
  # toward the pedestrian on the public street; elevations face the approach.
  ux,uy,vx,vy={'s':(1,0,0,-1),'n':(-1,0,0,1),'w':(0,-1,-1,0),'e':(0,1,1,0)}[orientation]
  def box(n,u,v,z,sw,sd,sh):B('frontages',n,(cx+u*ux+v*vx,cy+u*uy+v*vy,z),(abs(ux)*sw+abs(vx)*sd,abs(uy)*sw+abs(vy)*sd,sh))
  h=stories*2.8+.40;f=d/2;box(finish,0,0,h/2-.04,w,d,h);box('slate',0,0,h+.073,w+.27,d+.30,.193);box('sill',0,f+.021,.25,w+.07,.096,.52)
  if porch:
   box('struct',0,f+1.04,3.04,w+.3,2.2,.26);box('slate',0,f+1.72,3.195,w+.36,.83,.078)
   for i in range(7):box('struct',w*(i/6-.5),f+1.79,1.44,.38,.38,2.9)
  n=max(2,int(w/3.45));
  for k in range(n):
   u=w*((k+.5)/n-.5)
   for j in range(stories):
    z=1.56+2.8*j
    if j==0 and k==n//2:
     box('dark',u,f+.048,1.14,1.63,.133,2.28);box('doorway',u,f+.118,1.1,1.47,.063,2.19);box('window',u,f+.156,1.47,1.19,.028,.86);box('sill',u,f+.335,.049,1.72,.74,.116);continue
    box('slate',u,f+.035,z,1.57,.087,1.46);box('window',u,f+.092,z,1.41,.039,1.30);box('steel',u,f+.122,z+.125,1.42,.022,.035);box('sill',u,f+.143,z-.75,1.74,.27,.059)
  for u in (-w*.459,w*.455):box('rail',u,f+.12,h/2,.08,.105,h-.15)
 m.mat('leaf_inner','708373',.94);m.mat('leaf_upper','8a9b80',.91);m.mat('earth','777b68',.94);m.mat('bark','645d50',.9);m.mat('leaf','7d8f78',.9);m.mat('terracotta','b0a191',.85);m.mat('doorway','798e83',.59,.18)
 frontage(-.8,39.7,30.4,9.6,3,'s','dry',True)
 frontage(24.2,38.2,12.7,9.7,2,'s','terracotta')
 frontage(-24.4,37.8,15.2,11.3,2,'s','terracotta')
 frontage(-32.8,13.3,25.3,10.5,3,'e','dry');frontage(-29.5,-12.1,19.7,9.7,2,'e','terracotta');frontage(29.3,13.7,22.6,11.6,3,'w','terracotta');frontage(30.8,-11.2,16.3,10.8,2,'w','dry')
 # A service street turns behind the garage. Utility stores have three different
 # closed shutters and a low annex rather than another civic front entrance.
 for cx,cy,w,d,door_count in [(-9.0,-32.2,20.9,10.7,3),(12.8,-34.2,18.3,12.6,2)]:
  h=4.36 if door_count==3 else 3.92;y=cy+d/2
  B('service_court','terracotta',(cx,cy,h/2-.02),(w,d,h));B('service_court','slate',(cx,cy,h+.08),(w+.34,d+.36,.20));B('service_court','sill',(cx,y+.042,.29),(w+.14,.12,.58))
  for n in range(door_count):
   x=cx+w*((n+.5)/door_count-.5);B('service_court','slate',(x,y+.072,1.59),(3.42,.118,3.20));B('service_court','doorway',(x,y+.148,1.55),(3.21,.071,3.08))
   for j in range(9):B('service_court','rail',(x,y+.194,.35+j*.277),(3.08,.023,.023))
   B('service_court','steel',(x,y+.22,3.63),(.56,.13,.09));B('service_court','road',(x,y+.79,-.025),(3.46,1.63,.095))
 # Side streets remain open in front of the second, offset row, just as a block
 # of a real city still has depth behind an intersection. No ring of billboards.
 for row in [(-35.6,-40.7,31.0,11.4,2,'n','dry'),(38,-41,24,12,2,'n','terracotta'),(-48,-14,24,10,3,'e','dry'),(-46,29,25,11,2,'e','terracotta'),(51,-11,28,12,3,'w','dry'),(46,27,19,10,2,'w','terracotta'),(-32,53,24,10,3,'s','dry'),(20,54,23,10,3,'s','terracotta'),(0,-47,22,10,2,'n','dry'),(65,49,21,10,2,'w','terracotta')]:frontage(*row)
