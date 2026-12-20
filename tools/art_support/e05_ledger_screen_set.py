"""Public route 12: an actual folding photographer's white reflector/backdrop,
four stitched hinged panels, a stiff top batten, and a visible ceiling drip.
The route-11 basket and its identifier are deliberately absent."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from e05_ledger_set import start,finish,material,box,mesh,wire,piv
from math import sin,cos,pi
AN=(1.714,2.065,.923);SZ=.067
def make():
 x,y,z=AN
 k='screen_batten';piv[k]=AN
 wire(k,'wood',[(x-.226,y,z),(x+.226,y,z)],.0065,10)
 for sg in (-1,1):
  wire(k,'grip',[(x+sg*.135,y,z),(x+sg*.192,y,z)],.009,10)
  box(k,'stitch',x+sg*.214,y,z+.004,.010,.016,.009)
 for n in range(4):
  k='screen_fold_'+str(n);piv[k]=AN;xl=.222;h=.0010;L=SZ
  # The two-sided stitched cloth has slight vertical waviness along its width.
  # At each end its edge is level, so adjacent independently driven folds meet.
  vs=[];N=12
  for side in (-1,1):
   for j in range(5):
    for i in range(N+1):
     a=i/N;b=j/4;bow=.0019*sin(2*pi*a+0.4*n)*sin(pi*b)
     vs.append((x+(a-.5)*2*xl,y+b*L,z+bow+side*h))
  stride=(N+1)*5;fs=[]
  for j in range(4):
   for i in range(N):
    l=j*(N+1)+i;ids=(l,l+1,l+N+2,l+N+1);fs.append(ids[::-1]);fs.append(tuple(v+stride for v in ids))
  for j in range(4):
   l=j*(N+1);r=l+N;fs.extend([(l,l+N+1,l+N+1+stride,l+stride),(r,r+stride,r+N+1+stride,r+N+1)])
  mesh(k,'linen' if n%2==0 else 'cloth',vs,fs)
  for sg in [-1,1]:box(k,'seam',x+sg*.2195,y+SZ/2,z+.0017,.0048,SZ,.0010)
  if n==3:wire(k,'seam',[(x-.219,y+SZ,z+.0017),(x+.219,y+SZ,z+.0017)],.0024,7)
 # A ceiling seam and a mottled pre-existing water mark, not a barrage of drops.
 k='screen_leak';ax,ay=1.84,2.338;piv[k]=(ax,ay,0)
 box(k,'stain',ax,ay,3.54,.106,.064,.002)
 for i,(dx,dy,w,d) in enumerate([(0,0,.112,.049),(.029,-.006,.082,.043),(-.038,.014,.066,.028)]):
  mesh(k,'stain',[(ax+dx+w*cos(2*pi*j/13),ay+dy+d*sin(2*pi*j/13),.914+.0001*i) for j in range(13)],[tuple(range(13))])
 for i in range(2):
  k='screen_drop_'+str(i);piv[k]=(ax,ay,2.66);xx=ax+.004*i;yy=ay+.002*i;zz=2.66
  pts=[(xx,yy,zz+.012)]+[(xx+.003*cos(2*pi*j/8),yy+.003*sin(2*pi*j/8),zz) for j in range(8)]+[(xx,yy,zz-.004)]
  mesh(k,'water',pts,[(0,j+1,(j+1)%8+1) for j in range(8)]+[(9,(j+1)%8+1,j+1) for j in range(8)])
if __name__=='__main__':
 start()
 for k,h,r,m in [('wood','765d42',.58,0),('grip','576c67',.68,0),('stitch','c5b394',.8,0),('linen','ebdfc0',.89,0),('cloth','d9d3bb',.86,0),('seam','b3aa8f',.79,0),('stain','84918b',.40,.06),('water','adcad0',.17,.25)]:material(k,h,r,m)
 make();finish('12')
