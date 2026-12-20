"""E05.S02's desk coda. Four separately exported material grants (no co-resident
alternate outcomes). The archive aisle remains parked in its last exact geometry."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from e05_ledger_set import start,finish,material,box,mesh,wire,loop,piv
from e05_ledger_rack import rack,carrier,DEST
from math import sin,cos,pi
ITEM=(1.433,1.911,.916);SW=(1.838,1.973,1.049);LAMP=(1.870,1.993,1.053)
def press():
 k='end_stamper';x,y,z=1.862,1.923,.914;piv[k]=(x,y,z)
 box(k,'paint',x,y,z+.013,.164,.174,.026);box(k,'dark',x,y+.01,z+.032,.125,.129,.013)
 # U frame and platen. The power is separate from the mechanical movement.
 for s in [-1,1]:
  box(k,'steel',x+s*.067,y-.040,z+.093,.014,.026,.148)
  wire(k,'paint',[(x+s*.067,y-.04,z+.166),(x+s*.067,y-.040,z+.186),(x+s*.067,y+.035,z+.186)],.010,8)
 box(k,'paint',x,y+.012,z+.187,.145,.061,.023)
 box(k,'steel',x,y+.021,z+.149,.026,.028,.052);box(k,'dark',x,y+.021,z+.118,.087,.035,.012)
 box(k,'sand',x,y+.062,z+.111,.108,.043,.041);box(k,'dark',SW[0],SW[1],SW[2]-.005,.031,.023,.009)
 k='end_power';piv[k]=SW;box(k,'switch',*SW,.020,.013,.008)
 k='end_lamp';piv[k]=LAMP;box(k,'lamp',*LAMP,.011,.009,.006)
def prop(tone):
 x,y,z=ITEM;k='end_returned';piv[k]=ITEM
 if tone=='clean':
  box(k,'paper',x,y,z+.003,.171,.140,.006)
  for i in range(7):box(k,'ink',x,y-.054+i*.016,z+.0065,.141,.0011,.0005)
  for i in range(3):box(k,'ink',x-.041+i*.043,y,z+.0065,.0011,.114,.0005)
  wire(k,'steel',[(x-.065,y+.060,z+.007),(x-.065,y+.071,z+.01),(x-.052,y+.072,z+.01),(x-.052,y+.055,z+.007)],.0019,8)
 elif tone=='suspect':
  box(k,'buff',x,y,z+.002,.127,.092,.004)
  mesh(k,'sand',[(x-.062,y+.044,z+.0043),(x+.062,y+.044,z+.0043),(x,y-.014,z+.0047)],[(0,1,2),(2,1,0)])
  # Plain gummed closure, no personally identifying markings or actionable seal.
  box(k,'red',x+.002,y-.011,z+.005,.020,.018,.0012)
 elif tone=='improv':
  for i,(dx,dy,w,d) in enumerate([(0,0,.175,.136),(.003,.0005,.170,.129),(.002,.0008,.168,.126)]):
   box(k,'linen',x+dx,y+dy,z+.0035+i*.005,w,d,.006)
  for s in [-1,1]:
   for i in range(2):box(k,'thread',x+s*(.067+i*.005),y,z+.017,.0026,.113,.0016)
  for i in range(21):
   xx=x-.078+i*.0077;wire(k,'linen',[(xx,y+.059,z+.012),(xx+.001,y+.066,z+.009),(xx+.002+sin(i)*.002,y+.070,z+.006)],.0014,6)
def colours():
 for k,h,r,m in [('oak','886b52',.57,0),('edge','967956',.78,0),('steel','8e9794',.40,.63),('paint','49615d',.54,.18),('tire','414441',.8,0),('pad','797c68',.9,0),('dust','cdbea0',.9,0),('sand','ae926a',.84,0),('sage','647c73',.82,0),('plum','8e6e72',.83,0),('paper','d5c7aa',.87,0),('thread','a99c83',.85,0),('strap','725b42',.66,0),('charcoal','555c58',.7,0),('ink','706c60',.85,0),('dark','474945',.75,.12),('switch','793a31',.54,.10),('lamp','dbad58',.20,.12),('buff','c8af83',.87,0),('red','a57565',.82,0),('linen','dccdb4',.94,0)]:material(k,h,r,m)
if __name__=='__main__':
 colours()
 for tone in ['neutral','clean','improv','suspect']:
  start();rack()
  for i,pos in enumerate(DEST):carrier(f'ledger_folio_{i+1}',pos,i,False)
  press()
  if tone!='neutral':prop(tone)
  finish('end_'+tone)
