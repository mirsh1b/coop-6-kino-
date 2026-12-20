"""A separate shared filing aisle for the middle edit of E05.S02. No route-specific
basket, name, card, or other entrance prop resides in this merged stage dressing."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from e05_ledger_set import start,finish,material,box,loop,wire,piv
import bpy
from math import sin,cos,pi
SLOTS=((.81,2.19,.815),(.48,2.19,.815),(.15,2.19,.815))
DEST=((1.13,2.978,.883),(.48,2.978,.883),(.80,2.978,.883))
def caster(k,x,y):
 for sy in [-1,1]:box(k,'steel',x,y+sy*.020,.077,.057,.006,.068)
 pts=[(x+.035*cos(2*pi*i/24),y,.042+.035*sin(2*pi*i/24)) for i in range(25)]
 wire(k,'tire',pts,.009,8)
def rack():
 k='ledger_source';x,y=.48,2.19;piv[k]=(x,y,0)
 box(k,'oak',x,y,.789,1.015,.255,.045)
 box(k,'paint',x,y+.127,.792,1.015,.010,.030)
 for a in [-1,1]:
  for b in [-1,1]:
   xx,yy=x+a*.496,y+b*.120;box(k,'paint',xx,yy,.459,.018,.018,.715);caster(k,xx,yy)
 box(k,'oak',x,y,.270,.992,.236,.028)
 for index,(xx,yy,z) in enumerate(SLOTS):
  # Dry pale outlines and worn edge: the three distinct vacant rectangles
  # are revealed solely as each separate carrier is lifted off its spot.
  box(k,'dust',xx,yy,z-.0018,.253,.170,.003)
  for side in (-1,1):box(k,'edge',xx,yy+side*.086,z-.001,.255,.003,.001)
 k='ledger_trolley';x,y=.805,2.978;piv[k]=(x,y,0)
 box(k,'paint',x,y,.861,.998,.270,.038);box(k,'pad',x,y,.881,.994,.265,.004)
 for sg in (-1,1):
  for g in (-1,1):
   xx,yy=x+sg*.486,y+g*.118;box(k,'steel',xx,yy,.452,.015,.015,.706);caster(k,xx,yy)
  wire(k,'steel',[(x+sg*.487,y-.125,.88),(x+sg*.487,y-.125,1.075),(x+sg*.487,y+.125,1.075),(x+sg*.487,y+.125,.88)],.007,10)
 box(k,'oak',x,y,.245,.978,.24,.017)
def carrier(k,at,i,private):
 x,y,z=at;piv[k]=at;w,d,h=.250,.162,.126;shade=('sage','sand','plum')[i]
 box(k,shade,x,y,z+.064,w,d,.124);box(k,'paper',x,y,z+.126,w-.005,d-.003,.005)
 for sg in [-1,1]:
  box(k,shade,x,y+sg*(d/2+.001),z+.016,w,.002,.025)
  box(k,'thread',x,y+sg*(d/2+.002),z+.096,w,.002,.0016)
  # A genuinely projecting stitched strap; metal anchors and an open air space
  # beneath its central arc let giver and receiver grasp two different sides.
  yy=y+sg*.086
  wire(k,'strap',[(x-.085,yy,z+.073),(x-.065,yy+sg*.008,z+.093),(x-.046,yy+sg*.009,z+.096),(x+.046,yy+sg*.009,z+.096),(x+.065,yy+sg*.008,z+.093),(x+.085,yy,z+.073)],.006,9)
  for e in (-1,1):box(k,'steel',x+e*.083,yy,z+.074,.013,.003,.016)
 # Small contact sheet: real offset relative to its printed border, not hidden text.
 box(k,'paper',x+w/2+.001,y,z+.047,.003,.097,.045)
 if not private:return # opposite seat gets an ordinary blank tag, not a loaded clue
 for j in range(3):
  box(k,'charcoal',x+w/2+.003,y-.028+j*.029,z+.044,.001,.022,.025)
  box(k,'dust',x+w/2+.004,y-.032+j*.029,z+.046,.0008,.010,.011)
 if i==0:box(k,'ink',x+w/2+.005,y-.017,z+.066,.0008,.067,.0018)
if __name__=='__main__':
 # The continuous room contains the public intake desk but no special route objects.
 for k,h,r,m in [('oak','886b52',.57,0),('edge','967956',.78,0),('steel','8e9794',.40,.63),('paint','49615d',.54,.18),('tire','414441',.8,0),('pad','797c68',.9,0),('dust','cdbea0',.9,0),('sand','ae926a',.84,0),('sage','647c73',.82,0),('plum','8e6e72',.83,0),('paper','d5c7aa',.87,0),('thread','a99c83',.85,0),('strap','725b42',.66,0),('charcoal','555c58',.7,0),('ink','706c60',.85,0)]:material(k,h,r,m)
 for seat in ('d','v'):
  start();rack()
  for i,at in enumerate(SLOTS):carrier(f'ledger_folio_{i+1}',at,i,seat=='d')
  finish('rack_'+seat)
