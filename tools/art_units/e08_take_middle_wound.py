"""E08.S03: already-decided injury. Four real mounts, one shared local performance.
The successful handover remains. No alternate outcome, future track or visibility
rule is stored in a client clip. No gameplay, timing, dialogue or saves change.
"""
import argparse,json,math
from pathlib import Path
from copy import deepcopy
from e04_reels import at
from e08_court_reels import spin
from e05_s04_transfer_open import ROOT,V,write,hands
SAFE='Nsafe_Tpre';SCOPE='Nwound_Tpre'
def rnd(q):return [round(float(x),6) for x in q]
def lin(keys,t):
 if t<=keys[0][0]:return keys[0][1:]
 for a,b in zip(keys,keys[1:]):
  if t<=b[0]:
   w=(t-a[0])/(b[0]-a[0]);return [i+(j-i)*w for i,j in zip(a[1:],b[1:])]
 return keys[-1][1:]
def prefix(rows,t,linear=False):
 return [r for r in rows if r[0]<t]+[rnd([t,*(lin if linear else at)(rows,t)])]
def core(shared):
 a=deepcopy(shared['actors']);n=a['nina'];t0=58.8
 # Her leading foot completes the one weight transfer begun before the handoff.
 # The unhurt world walks on; here both shoes stay on the original paving.
 for side,v in n['feet'].items():
  pre=prefix(v,t0,True);assert abs(pre[-1][3]-.074)<.001
  n['feet'][side]=pre+[[90,*pre[-1][1:]]]
 n['root']=prefix(n['root'],t0)+[[59.55,3.012,4.267,-350],[60.1,3.024,4.296,-346],
  [61.1,3.039,4.33,-342],[63.2,3.049,4.367,-345],[67,3.039,4.365,-349],
  [73.3,3.045,4.355,-345],[79.2,3.041,4.35,-341],[84.3,3.04,4.357,-345],[90,3.045,4.363,-346]]
 n['drop']=prefix(n['drop'],57.65,True)+[[58.32,-.055],[58.95,-.094],[59.25,-.138],[60,-.282],[61.15,-.427],
  [62.85,-.50],[65.1,-.482],[68,-.49],[72.8,-.48],[77.4,-.491],[82.1,-.476],[87.6,-.488],[90,-.485]]
 n['spine']=prefix(n['spine'],57.65)+[[58.35,14,1,-2],[59.1,19,4,-5],[60.4,28,5,-8],
  [62.9,22,4,-5],[66.5,17,-2,-4],[71.7,18,3,-5],[76.5,14,-3,-5],[81.3,18,4,-4],[87.1,17,0,-6],[90,16,-2,-4]]
 n['neck']=prefix(n['neck'],57.65)+[[58.6,20,-7,3],[59.4,28,2,1],[60.5,26,8,-2],[62.9,18,7,0],
  [66,-3,-13,1],[69.8,9,8,2],[73.7,-8,17,-2],[78.2,2,-6,0],[83.3,8,7,1],[87,-1,12,-2],[90,3,7,-1]]
 n['elevation']=prefix(n['elevation'],58.8,True)+[[90,0]]
 # Right palm settles on the injured side. Left palm releases the paper on
 # the same beat as the healthy cut, then rests against the bent left knee.
 ts=sorted({45+i*.36 for i in range(126)}|{56,57.6,58.4,58.8,60.,61.2,63.,90.})
 old=n['hands']['l'];k=prefix(old['keys'],58.4,True);g=prefix(old['grip'],58.4,True)
 right=[];left=[]
 for t in ts:
  x,y,yaw=at(n['root'],t);drop=lin(n['drop'],t)[0]
  dz=.0 if t<58 else .013*math.sin((t-58)*.76)
  # A protective palm near the side of the upper abdomen, no duplicate apparatus.
  px,py=spin(x,y,yaw,-.151,-.106)
  w=at([[45,0],[54.1,0],[55.7,.18],[58.35,.76],[59.5,.94],[62,1],[90,1]],t)[0]
  right.append(rnd((t,px,py,1.052+drop+dz,w,.21+w*.37)))
  if t<=58.4:continue
  lx,ly=spin(x,y,yaw,.139,-.223)
  f=at([[58.4,0],[59.8,1],[90,1]],t)[0]
  tar=[lx,ly,1.02+drop-.062*f,.79];oldp=k[-1][1:5]
  row=[v+(u-v)*f for v,u in zip(oldp,tar)]
  left.append(rnd((t,*row,.16+.17*f)))
 hands(n,'r',right)
 old['keys']=k+[p[:5] for p in left];old['grip']=g+[[p[0],p[5]] for p in left]
 return a

def reframed(raw,cam,actors):
 if cam in 'KM':return raw['camera']
 # Chest camera never leaves its current holder. Gaze follows the lowered eye
 # line; keep the incoming mount and all corrections at the boundary unchanged.
 out=[]
 for row in raw['camera']:
  t,x,y,z,tx,ty,tz,f=row
  if t<=57.65:out.append(row);continue
  blend=at([(57.65,0),(59,.17),(61.5,.73),(64,1),(90,1)],t)[0]
  wx,wy,wa=at(actors['nina']['root'],t)
  # Viewers see the group responding, not a crop of the other participant's lens.
  skew=.06 if cam=='R' else -.045
  xx=wx+skew;yy=wy+(.10 if cam=='R' else -.03);zz=1.55+lin(actors['nina']['drop'],t)[0]-.05
  if cam=='R':
   # Asya carries the lamp; near the shared axis favour the helper's hands
   # rather than pitching directly back into her own mount.
   tip=at([(57.65,0),(63,0),(67,.36),(72,.52),(77,.25),(84,0),(90,0)],t)[0]
   xx+=(3.5-wx)*tip;yy+=(4.0-wy)*tip;zz-=.09*tip
  out.append(rnd((t,x,y,z,tx+(xx-tx)*blend,ty+(yy-ty)*blend,tz+(zz-tz)*blend,f)))
 return out
def produce(root=ROOT,activate=False):
 root=Path(root);f=root/'art/catalog.json';cat=json.loads(f.read_text());rows=cat['shots']
 base=lambda c:json.loads((root/rows['E08.T01.'+c]['performances'][SAFE]['clip']).read_text())
 ref=base('M');actors=core(ref)
 for c in 'MKRV':
  b=base(c);assert b['actors']==ref['actors'] and b['props']==ref['props']
  path=V+'clips/e08_t01_'+c.lower()+'_2w.json'
  write(root/path,{**b,'actors':actors,'camera':reframed(b,c,actors)})
  if activate:rows['E08.T01.'+c]['performances'][SCOPE]={'clip':path}
 if activate:write(f,cat)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=ROOT);p.add_argument('--activate',action='store_true');args=p.parse_args();produce(args.root,args.activate)
