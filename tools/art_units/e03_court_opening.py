"""The first two lenses on a shared 14-second handoff. No new game state or time.
Runs on the original civilian ensemble. The private readable inserts are
measured world-space surfaces; neither is granted to the opposite seat.
"""
from e03_court_entry import WORLD
from pathlib import Path
from e02_street_reels import ROOT,MODELS,rig,rows,hand,write,tr
from e04_balance import bake
from e04_reels import at
from merge_unit import write as merge_unit
def cast():
 a={
 'major':rig([(0,-.02,.37,-79),(1.6,-.02,.37,-79),(3.8,.01,.42,-56),(5.2,.31,.52,105),(7.7,1.34,1.12,121),(10.2,1.96,2.95,151),(14,2.58,4.0,137)],[(0,1,-9,-1),(1.15,9,13,1),(3.2,13,-13,1),(4.1,-3,20,2),(5.5,2,-13,0),(8.2,1,7,0),(14,3,-4,-1)],[(0,2,1,0),(2.7,6,-3,-3),(3.6,2,-1,-1),(5.2,0,-2,0),(8.3,1,2,-2),(14,0,1,1)]),
 'denis':rig([(0,-.85,.25,82),(2.1,-.77,.27,76),(3.8,-.72,.27,65),(4.7,-.80,.34,4),(6.9,-1.62,.63,-64),(8.1,-1.90,1.00,-106),(10.8,-1.92,1.25,-139),(12.3,-1.89,1.27,-166),(14,-1.89,1.27,-164)],[(0,3,-7,0),(1.7,-2,9,0),(2.6,18,0,0),(4.7,8,-9,1),(7.2,11,3,1),(9.05,29,6,0),(11.8,20,3,-2),(14,3,-18,0)],[(0,0,-2,0),(2.9,7,4,0),(4.3,1,0,0),(8,1,0,-2),(10.2,8,2,-2),(14,2,0,0)]),
 'vera':rig([(0,.84,-.58,-113),(1.7,.64,-.25,-105),(3.7,.55,.06,-99),(5.1,.68,.23,111),(7.1,1.08,1.35,143),(9.5,1.44,2.04,149),(11.8,1.40,2.11,-155),(14,.93,2.19,-98)],[(0,3,-12,0),(2.3,2,4,0),(4.1,0,11,-1),(6.8,2,4,0),(9.9,23,-7,1),(11.5,16,-4,1),(14,0,-12,0)],[(0,0,1,0),(4.1,3,2,0),(8.4,1,2,0),(11.1,4,-3,0),(14,0,2,0)]),
 'nina':rig([(0,-2.62,3.15,-100),(3.4,-2.50,3.32,-126),(5.7,-2.65,3.49,-156),(7.2,-2.53,3.56,-148),(9.5,-2.50,3.53,-103),(12.1,-2.81,3.45,-72),(14,-3.04,3.50,-73)],[(0,9,-14,0),(3.6,5,4,0),(6,3,-2,0),(8.8,6,20,1),(11.2,1,-8,0),(14,2,6,0)]),
 'gleb':rig([(0,2.18,2.56,-53),(2.3,2.16,2.53,-50),(5.4,2.18,2.57,-48),(7.5,2.23,2.64,-56),(10.1,2.20,2.62,-41),(11.9,2.19,2.61,-47),(14,2.20,2.63,-49)],[(0,16,-12,1),(2.4,5,6,0),(5,10,9,1),(8.0,17,-2,0),(10.2,0,-12,0),(14,7,10,0)])}
 # Two consenting adult workers carry a shared temporary floor section behind
 # the action, entirely outside the gate corridor; no children modelled as labor.
 board=rows((0,-4.58,2.52,.83),(1.6,-4.54,2.54,.84),(4.1,-3.96,2.69,.86),(7.2,-3.11,2.76,.84),(10,-2.62,2.71,.85),(12.3,-2.44,2.62,.82),(14,-2.41,2.61,.82))
 for role,sign in [('adulta',-1),('adultb',1)]:
  pts=[(t,x+sign*.99,y,82 if sign<0 else -91) for t,x,y,z in board]
  a[role]=rig(pts,[(0,4,0,0),(3.1,8,7*sign,1),(6.3,1,-9*sign,0),(9.5,6,6*sign,-1),(14,3,-4*sign,0)])
  for side,dy in [('l',.139*sign),('r',-.139*sign)]:
   hand(a[role],side,[[t,x+.737*sign,y+dy,z-.005,1] for t,x,y,z in board],[[0,.71],[14,.71]])
 # A bound register stays in the volunteer's left hand (not an anonymous prop).
 book=[]
 for t,x,y,ang in a['nina']['root']:
  book.append([t,x+.115,y-.199,.925,0,0,0])
 hand(a['nina'],'l',[[t,x-.072,y-.003,z-.065,1] for t,x,y,z,*_ in book],[[0,.63],[14,.63]])
 for act in a.values():bake(act,14)
 # Major releases only after the nearer officer has closed on the same handle.
 bundle=rows((0,-.35,.24,.81),(1.24,-.35,.24,.81),(2.24,-.43,.235,.77),(3.25,-.46,.242,.80),(4.28,-.48,.26,.81),(5.08,-.64,.40,.73),(6.9,-1.46,.63,.68),(8.10,-1.72,.93,.69),(10.35,-1.72,1.12,.65),(11.5,-1.69,1.14,.571),(12,-1.69,1.14,.57),(14,-1.69,1.14,.57))
 def follow(role,side,x,wgr,grip):
  t=sorted({r[0] for r in bundle}|{r[0] for r in wgr});h=[]
  for tm in t:
   q=at(bundle,tm);h.append([tm,q[0]+x,q[1],q[2]+.225,at(wgr,tm)[0]])
  hand(a[role],side,h,grip)
 follow('major','r',.107,[(0,1),(2.9,1),(3.65,0),(14,0)],[(0,.8),(2.86,.8),(3.5,.06),(14,.04)])
 follow('denis','l',-.113,[(0,0),(1.42,.15),(2.45,1),(11.47,1),(12.22,0),(14,0)],[(0,.04),(1.76,.04),(2.50,.81),(11.42,.78),(12.08,.03),(14,.03)])
 return a,{'court_bundle':tr(*bundle),'court_deck':tr(*board),'court_register':tr(*book)}
def create(root=ROOT):
 root=Path(root);a,p=cast();V='assets/visual/'
 # Open wide, then the lens travels down the physical sight-line, reads a hint,
 # and comes back to the partnership. Distinct beginnings, never cloned crops.
 cams=[
 [[0,-2.65,-2.77,1.61,-.01,.70,1.13,40],[1.6,-2.54,-2.62,1.57,-.19,.47,1.12,38],[3.6,-2.29,-2.26,1.47,-.38,.33,.98,36],[5.3,-2.15,-1.70,1.47,-.71,.55,1.05,36],[7.2,-2.10,-.75,1.47,-1.10,1.58,.70,39],[9.1,-1.42,.79,1.17,-1.34,1.73,.49,38],[10.9,-1.39,.90,1.12,-1.34,1.73,.48,37],[12.25,-1.66,.25,1.37,-.92,1.81,1.02,43],[14,-2.14,-.50,1.48,-.55,1.95,1.27,43]],
 [[0,2.97,-2.12,1.52,.40,.70,1.04,42],[2,2.92,-2.03,1.51,-.14,.56,1.18,42],[4.3,2.52,-1.73,1.58,.35,.81,1.18,40],[6.3,2.30,-.76,1.57,1.31,1.92,1.16,38],[8.0,2.26,.66,1.52,1.71,2.30,1.21,36],[9.7,2.12,1.60,1.61,1.77,2.38,1.162,34],[11.3,2.12,1.64,1.62,1.77,2.38,1.16,34],[12.56,2.42,.96,1.52,1.00,2.10,1.07,42],[14,2.55,.47,1.59,-.34,1.92,1.18,43]]]
 entries={}
 for k,(letter,cam) in enumerate(zip('dv',cams),1):
  key=f'E03.S01.P0{k}';clip=V+f'clips/ce03s01p0{k}.json'
  frame=dict(version=1,clock='shot',baked=True,duration=14,camera=cam,actors=a,props=p);write(root/clip,frame)
  entries[key]=dict(set='courtyard',setup='measured',model=WORLD,dressing=dict(model=V+f'e03_court_{letter}.glb'),cast=[dict(role=r,model=V+MODELS[r]+'.glb') for r in a],clip=clip)
 merge_unit(root,'E03',dict(schema=1,shots=entries),entries,replace=True)
if __name__=='__main__':create()
