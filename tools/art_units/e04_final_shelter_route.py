"""Two simultaneous 14-second performances in the actual High E04 street.
World units: Blender metres. The two folding seats and both physical rails
already exist in the High GLB. Follow its real hinge/morph geometry, not an
invented hand-marker; existing clips, actors' clocks and choices are untouched.
"""
import json,math
from pathlib import Path
from e04_reels import at
from e04_score import rows,pose,hand,tr
from e04_balance import bake
from e04_final_tracks import emit,mkcam,xform
from merge_unit import write
ROOT=Path(__file__).resolve().parents[2]
# Outside the permanent bench's x=5.02..7.14: real seats .461 m wide,
# and all four feet below the shelter's physical 3.10 x 1.17 m canopy.
POSITIONS={
 'denis':('e04_wet_chair_l',(5.26,1.55,.02),(4.775,2.345,.02),-1),
 'vera':('e04_wet_chair_r',(6.02,1.55,.02),(7.392,2.345,.02),1),
}
def r(v):return round(v,6)
def transform(origin,steps):return xform(origin,*steps)
def pose_at(keys,t):return at(keys,t)
def turn_xy(x,y,z,theta):
 a=math.radians(theta);return x*math.cos(a)-y*math.sin(a),x*math.sin(a)+y*math.cos(a),z
def edge_rel(kind,side,morph):
 # Mesh morph is LINEAR between two real, rigid end-pose positions, as in glTF.
 # Vertices of each distinct structural part share its own hinge axis.
 if kind=='rail':x,ly,lz,py,pz,angle=.166*side,.193,.809,.14,.42,-.095
 else:x,ly,lz,py,pz,angle=.185*side,-.142,.460,.144,.45,-1.24
 y,z=ly-py,lz-pz;c,s=math.cos(angle),math.sin(angle)
 yy=py+c*y-s*z;zz=pz+s*y+c*z
 return x,ly+(yy-ly)*morph,lz+(zz-lz)*morph
def program(role):
 name,start,finish,side=POSITIONS[role];is_d=role=='denis';x,y,z=start;ex,ey,ez=finish
 if is_d:
  move=rows((0,x,y,z,0),(1.05,x,y,z,0),(2.12,x,y,.245,-4),(3.36,x-.022,y+.025,.296,-7),(4.56,x-.123,y+.183,.311,-4),(6.12,x-.335,y+.455,.312,-3),(7.52,ex,ey-.085,.274,-1),(8.56,ex,ey,.171,0),(9.05,ex,ey,.129,0),(10.45,ex,ey,ez,0),(14,ex,ey,ez,0))
  form=rows((0,0),(.72,0),(1.72,.05),(2.55,.52),(3.48,.93),(7.53,.93),(8.18,.76),(9.14,.14),(9.78,0),(14,0))
  # First he clears and unfolds his own long leg. She waits before she folds.
  grab=rows((0,.00),(.32,.23),(.72,1),(9.91,1),(10.40,.96),(10.88,0),(14,0))
  low=rows((0,0),(.55,.21),(1.15,.94),(2.0,1),(3.18,1),(3.66,.25),(4.1,0),(7.88,0),(8.31,.91),(8.73,1),(9.8,1),(10.29,.21),(10.70,0),(14,0))
  roots=rows((0,4.76,1.67,78),(.76,4.87,1.62,88),(2.38,4.91,1.63,81),(3.57,4.84,1.67,80),(4.66,4.72,1.78,75),(6.17,4.49,2.01,78),(7.56,4.41,2.29,81),(9.02,4.417,2.372,78),(10.42,4.41,2.37,80),(11.79,4.21,2.11,65),(14,4.15,1.84,32))
  dep=rows((0,-.08),(.81,-.31),(1.55,-.39),(2.53,-.25),(3.36,-.16),(5.09,-.10),(7.48,-.10),(8.85,-.26),(9.94,-.39),(10.6,-.30),(11.79,-.03),(14,0))
 else:
  move=rows((0,x,y,z,0),(3.67,x,y,z,0),(4.74,x,y,.219,2),(5.82,x+.08,y+.085,.282,4),(7.30,x+.62,y+.292,.298,8),(9.01,ex-.38,ey-.259,.299,5),(10.05,ex-.09,ey-.065,.245,2),(10.69,ex,ey,.177,0),(11.42,ex,ey,.123,0),(12.48,ex,ey,ez,0),(14,ex,ey,ez,0))
  form=rows((0,0),(3.96,0),(4.81,.22),(5.74,.81),(6.10,.96),(10.45,.96),(11.22,.63),(11.92,.17),(12.31,0),(14,0))
  grab=rows((0,0),(2.71,0),(3.29,.40),(3.71,1),(12.38,1),(12.94,0),(14,0))
  low=rows((0,0),(3.17,0),(3.85,.56),(4.31,1),(5.80,1),(6.16,.22),(6.55,0),(10.51,0),(10.97,.91),(11.54,1),(12.33,1),(12.76,0),(14,0))
  roots=rows((0,6.52,1.68,-64),(2.51,6.48,1.68,-64),(3.78,6.39,1.61,-78),(4.78,6.36,1.64,-79),(6.02,6.51,1.74,-80),(7.54,7.06,1.97,-77),(9.10,7.47,2.11,-78),(10.22,7.71,2.31,-81),(11.27,7.745,2.38,-77),(12.45,7.75,2.37,-81),(13.22,7.83,2.17,-74),(14,7.86,1.96,-58))
  dep=rows((0,0),(2.54,-.055),(3.85,-.34),(4.38,-.39),(5.06,-.27),(6,-.13),(9.86,-.11),(10.86,-.25),(12.2,-.37),(12.88,-.16),(14,0))
 props=transform(start,[[t,xx,yy,zz,0,0,yaw] for t,xx,yy,zz,yaw in move]);props['morph']={'fold':form}
 actor=pose(*roots[0][1:],neck=[(0,4,-10*side,0),(.75,16,5*side,0),(2.52,21,2*side,1),(3.71,5,16*side,0),(6.3,1,-11*side,-1),(9.15,14,2*side,0),(11.91,20,6*side,0),(13.33,-2,-18*side,0),(14,-2,-16*side,0)],spine=[(0,2,0,0),(1.62,18,3*side,0),(3.1,10,1*side,0),(6.2,2,0,0),(9.2,12,2*side,0),(11.62,14,1*side,0),(14,1,0,0)],drop=dep)
 actor['root']=roots;bake(actor,14)
 # Adaptive sample points also include all act/transfer/land contacts exactly.
 for kind,gate,lr in [('rail',grab,'l' if is_d else 'r'),('fold',low,'r' if is_d else 'l')]:
  times={k*.125 for k in range(113)}|{k[0] for track in (move,form,gate,roots,dep) for k in track}
  track=[]
  for t in sorted(times):
   xx,yy,zz,yaw=pose_at(move,t);f=pose_at(form,t)[0];weight=pose_at(gate,t)[0];dx,dy,dz=turn_xy(*edge_rel(kind,side,f),yaw);track.append([t,r(xx+dx),r(yy+dy),r(zz+dz),r(weight)])
  hand(actor,lr,track,[(0,.15),(1.28 if is_d else 3.9,.63),(9.95 if is_d else 12.35,.61),(10.87 if is_d else 13.02,.08),(14,.08)]);actor['hands'][lr]['pad']='palm_locked'
 return actor,props
CAMS={
 3:mkcam((0,-2.36,2.09,1.410,-2.44,2.577,1.338,41),(.83,-2.23,1.97,1.44,-2.42,2.60,1.28,38),(1.74,-2.12,1.63,1.52,-1.15,2.20,1.13,30),(2.73,-1.92,1.31,1.60,3.8,1.67,1.10,32),(4.08,-1.30,1.01,1.59,5.11,1.76,1.0,44),(6.13,-.10,.84,1.58,5.07,1.95,1.05,46),(8.50,1.65,.80,1.54,4.86,2.22,1.07,45),(10.52,2.57,.79,1.42,4.8,2.28,.88,43),(12.7,3.32,.68,1.44,5.44,1.87,1.12,33),(14,3.51,.64,1.47,5.78,1.86,1.15,31)),
 4:mkcam((0,7.44,-.64,1.46,5.74,1.71,1.15,36),(2.68,7.35,-.73,1.41,5.51,1.75,1.08,37),(3.74,7.18,-.63,1.30,6.08,1.73,.81,42),(5.57,7.24,-.58,1.33,6.22,1.82,.94,42),(8.03,7.63,-.44,1.42,6.83,2.05,1.06,39),(10.6,7.91,-.29,1.34,7.39,2.31,.89,42),(12.31,7.91,-.29,1.28,7.38,2.32,.72,40),(14,7.72,-.44,1.47,6.12,2.33,.79,32))}
def produce(root=ROOT,activate=False):
 root=Path(root);ch={'schema':1,'shots':{}};reels={};a={};p={}
 for role,(name,*_) in POSITIONS.items():a[role],p[name]=program(role)
 for n,role in [(3,'denis'),(4,'vera')]:
  ps=dict(p)
  if role=='denis':ps.update({n:tr((0,0,0,0),(14,0,0,0)) for n in ('e04_letter','e04_letter_sleeve')})
  emit(ch,reels,f'E04.S05.P{n:02}','', 'e04_road',14,a,ps,CAMS[n])
 if activate:
  for path,c in reels.items():(root/path).write_text(json.dumps(c,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n')
  write(root,'E04',ch,set(ch['shots']))
 return ch,reels
if __name__=='__main__':produce(activate=True)
