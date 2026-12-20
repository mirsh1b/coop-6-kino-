"""E09.S01 0–10s: volunteer's two jobs, one physical handover, two civilian sightlines.
Build locally: python -B tools/art_units/e09_print_open.py .
"""
from pathlib import Path
import sys
from copy import deepcopy
from e02_street_reels import rig,hand,rows,tr,write as dump,MODELS
from e04_balance import bake
from e09_print_set import ROOT,V,write as set_build
from merge_unit import write as merge
D,VV,L='denis','vera','lida';SHOTS=('E09.S01.P01','E09.S01.P02');DUR=10
# Desk surfaces end at +0.8735 m. The headband and paper are independent bodies.
HEAD=[(0,-.56,.90,1.26),(1.72,-.56,.90,1.26),(2.65,-.61,.88,1.10),(3.34,-.67,.82,.895),(3.55,-.67,.82,.887),(10,-.67,.82,.887)]
PLAN=[(0,-.09,.94,1.19),(2.88,-.09,.94,1.19),(4.30,-.01,.92,1.14),(5.15,.22,.85,1.11),(6.16,.52,.90,.886),(6.41,.52,.90,.8775),(10,.52,.90,.8775)]
def acting():
 a={L:rig([(0,-.35,1.17,-2),(2.04,-.35,1.17,-6),(3.69,-.38,1.14,-4),(4.28,-.35,1.14,16),(5.85,.30,1.18,7),(6.63,.32,1.17,0),(8.2,.30,1.17,-31),(10,.3,1.17,-27)],[(0,1,-7,0),(1.03,8,-14,-2),(2.37,21,6,0),(3.6,13,9,0),(4.56,6,-13,0),(6.13,23,-7,3),(7.20,7,-4,0),(8.6,0,14,0),(10,1,13,0)],[(0,1,0,0),(2.4,6,0,0),(3.48,15,0,-3),(4.3,1,0,0),(6.28,12,0,2),(7.2,0,0,0),(10,1,0,0)]),
 D:rig([(0,-1.47,.10,124),(2.02,-1.47,.10,125),(4.85,-1.34,.14,132),(6.33,-1.34,.14,117),(8.47,-1.43,.11,-117),(9.87,-1.44,.11,-115),(10,-1.44,.11,-115)],[(0,1,6,1),(3,12,14,0),(4.90,15,-9,0),(6.75,6,8,1),(8.38,19,-9,0),(10,18,-7,0)]),
 VV:rig([(0,1.39,.18,-129),(2.5,1.39,.18,-130),(5.19,1.28,.19,-147),(7.36,1.18,.19,-148),(9.02,1.17,.20,-156),(10,1.17,.20,-156)],[(0,1,-10,0),(2.02,3,-4,-1),(4.04,7,9,0),(6.19,14,8,1),(8.40,26,-4,0),(10,21,-4,0)],[(0,0,0,0),(6.2,1,-1,0),(8.26,9,0,0),(10,6,0,0)])}
 # The curved top of the headset rides in Lida's right palm until metal touches the desk.
 rr=[[t,x,y+.066,z+.016,1] for t,x,y,z in HEAD if t<10];rr+= [[3.77,-.67,.886,.907,1],[4.12,-.60,.91,1.03,1],[4.65,-.48,.97,1.12,.55],[5.16,-.18,1.01,1.03,0],[10,0,1.01,1,0]]
 hand(a[L],'r',rr,[[0,.54],[3.52,.60],[3.78,.11],[4.35,.04],[10,.04]])
 ll=[[t,x+.095,y-.011,z+.006,1] for t,x,y,z in PLAN if t<10];ll+=[[6.62,.615,.889,.884,1],[6.91,.56,.93,.967,.95],[7.35,.48,.96,1.06,.40],[7.8,.47,1.06,1.02,0],[10,.47,1.06,1.02,0]]
 hand(a[L],'l',ll,[[0,.38],[5.7,.50],[6.4,.42],[6.68,.06],[10,.06]])
 for h in a[L]['hands'].values():h['pad']='palm_locked'
 for ac in a.values():bake(ac,DUR)
 return a
# Gutter meets zinc at 0.550 s. From 1.100 the stream is steady; both lenses leave it after 6.7.
def props():
 rain=[]
 for t,s in ((0,.009),(.12,.03),(.30,.26),(.45,.65),(.55,1),(.72,.65),(.88,.98),(1.1,1),(10,1)):
  rain.append([t,-3.98,-1.46,2.555-2.13*s,0,0,0,s])
 wave=[]
 for i in range(13):
  t=.55+i*.72
  for dt,s in ((0,.07),(.28,.92),(.49,1.42),(.63,.08)):
   wave.append([round(t+dt,3),-3.98,-1.46,.432,0,0,0,s])
 wave=[[0,-3.98,-1.46,.432,0,0,0,.001]]+wave+[[10,-3.98,-1.46,.432,0,0,0,.1]]
 return {'p09_headset':tr(*HEAD),'p09_plan':tr(*PLAN),'p09_rain':{'transform':rain},'p09_ripple':{'transform':wave}}
CAMS={D:[(0,-3.62,-3.32,1.07,-3.96,-1.42,1.02,39),(.58,-3.65,-3.30,1.1,-3.97,-1.44,.68,39),(1.22,-3.47,-3.27,1.22,-3.80,-1.26,.94,34),(3.14,-2.14,-2.40,1.49,-.48,.87,1.22,38),(4.58,-2.09,-2.02,1.52,-.65,.83,1.13,43),(6.62,-2.44,-1.63,1.29,-1.11,.65,1.05,42),(7.53,-2.60,-1.24,1.01,-2.51,.02,.78,40),(8.89,-2.59,-1.11,.94,-2.51,.0,.76,42),(10,-2.58,-1.10,.96,-2.51,0,.71,42)],
 VV:[(0,-2.30,-2.62,1.53,-3.91,-1.44,1.25,36),(1.15,-2.09,-2.59,1.58,-3.89,-1.46,.89,33),(2.60,-.34,-2.52,1.58,-.16,.91,1.24,38),(4.81,1.98,-1.82,1.56,.04,.99,1.23,41),(6.70,2.16,-1.58,1.63,.46,.88,1.11,43),(7.43,1.05,-.90,1.69,.75,.57,.99,39),(8.03,.41,-.32,1.55,.84,.54,.908,42),(9.0,.38,-.16,1.40,.88,.53,.902,42),(10,.40,-.18,1.41,.88,.53,.902,42)]}
def create(root=ROOT):
 root=Path(root);(root/V).mkdir(parents=True,exist_ok=True);set_build(root);aa=acting();p=props();unit={}
 for key,role in zip(SHOTS,(D,VV)):
  clip=V+'clips/e09_print_'+role+'_01.json';dump(root/clip,dict(version=1,clock='shot',baked=True,duration=DUR,camera=CAMS[role],actors=aa,props=p));unit[key]={'set':'print_canopy','setup':'measured','model':V+'e09_printworks.glb','dressing':{'model':V+'e09_print_'+role+'.glb'},'cast':[{'role':r,'model':V+MODELS[r]+'.glb'} for r in aa],'clip':clip}
 merge(root,'E09',{'schema':1,'shots':unit},unit,replace=False)
if __name__=='__main__':create(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT)
