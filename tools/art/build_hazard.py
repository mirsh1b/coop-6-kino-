"""Bake the two physically different continuations of the E01 safety rehearsal.
Model, lens and actor contacts share metres. Only a permitted lens/variant is sent.
Usage: python tools/art/build_hazard.py [--stage-dir DIR] [--catalog PATH].
"""
from __future__ import annotations
from pathlib import Path
import argparse,json,math
from lift_clearance import clear_lift
ROOT=Path(__file__).resolve().parents[2]; parser=argparse.ArgumentParser()
parser.add_argument('--stage-dir',type=Path,default=ROOT/'assets/visual/clips')
parser.add_argument('--catalog',type=Path,default=ROOT/'art/catalog.json');args=parser.parse_args()
args.stage_dir.mkdir(parents=True,exist_ok=True)
cat=json.loads(args.catalog.read_text());cast=[dict(role=r,model='assets/visual/'+a+'.glb',lite='assets/visual/lod/'+a+'.glb') for r,a in [('denis','actor01'),('vera','actor02'),('anton','actor03'),('worker','actor04')]]
def hold(*v,t=0):return [[t,*v]]
def hand(a):return {'space':'world','keys':a}
def traj(*v):return {'transform':[list(k)+[1] for k in v]}
def camera(*ks):return [list(k) for k in ks]
def write(number,outcome):
 L=number%2==1; closing=number>=5; final=number>=9; r1=outcome=='R1'
 # Distinct blocking for both outcomes. The door/pool spatial axis is continuous.
 actors={
 'denis':{'root':[[0,-.55,1.36,-22],[5,-.47,1.05,13],[15,.03,.82,13],[23,.05,.80,18],[34,.05,.80,18]],'neck':[[0,5,14,0],[4,9,-14,0],[12,21,-4,0],[19,6,19,0],[23,1,1,0]],'hands':{'l':hand([[0,-.47,.98,.89,0],[7,-.29,.70,1.06,.7],[14,.42,.49,.87,.82],[21,.48,.60,.83,.8],[24,.23,.69,.97,.15]])}},
 'vera':{'root':[[0,1.20,.86,-22],[8,1.20,.86,-22],[16,1.23,.83,-46],[27,1.41,.84,-38],[34,1.37,.88,-38]],'neck':[[0,0,-12,0],[6,5,-27,0],[12,19,-18,0],[20,5,10,0],[27,22,-22,0]],'hands':{'r':hand([[0,1.16,.60,.95,0],[18,1.17,.54,1.08,.40],[23,1.08,.55,1.32,.94],[29,1.08,.55,1.32,.94],[32,1.24,.68,.96,.2]])}},
 'anton':{'root':[[0,.40,.65,0],[6,.39,.61,2],[13,.42,.61,-3],[20,.53,.80,-14],[24,.60,1.03,-15],[34,1.24,2.14,-128]],'spine':[[0,9,0,0],[4,11,-4,2],[10,4,3,1],[16,15,12,-2],[22,3,3,0]],'neck':[[0,-7,-13,0],[4,4,5,0],[11,7,-24,0],[18,13,16,0],[22,1,-12,0]]},
 'worker':{'root':[[0,-1.30,.65,18],[5,-.90,.61,16],[9,-.31,.61,14],[16,-.31,.61,8],[23,-.52,.88,-13],[34,-.98,2.18,163]],'spine':[[0,4,0,0],[4,13,5,0],[9,9,0,0],[16,8,-9,0],[21,3,0,0]],'neck':[[0,6,3,-2],[5,11,13,0],[9,5,22,0],[17,13,19,0],[24,4,0,0]]},
 }
 if r1:
  actors['worker']['hands']={'l':hand([[0,-1.24,.13,1.20,.85],[4,-1.07,.13,1.26,.94],[9,-.25,.13,1.39,1],[14,-.25,.13,1.39,1],[20,-.26,.25,.96,0]]),'r':hand([[0,-1.35,.17,.94,.9],[4,-1.13,.18,.97,1],[9,-.31,.17,.95,1],[15,-.31,.19,.94,.9],[19,-.28,.34,.92,0]])}
  actors['anton']['hands']={'l':hand([[0,.32,.15,1.62,1],[8,.32,.15,1.62,1],[11,.34,.16,1.57,1],[14,.50,.30,1.28,1],[17,.63,.24,.89,.83],[21,.67,.67,.84,0]]),'r':hand([[0,.16,.16,1.54,1],[8,.16,.16,1.54,1],[13,.28,.21,1.18,.85],[18,.41,.42,.82,.35],[23,.42,.62,.94,0]])}
  props={'brace':traj((0,0,0,0,0,0,0),(2,0,0,0,0,0,0),(8.6,.99,0,0,0,0,0),(34,.99,0,0,0,0,0)),
         'coupler':traj((0,0,0,0,0,0,0),(10.2,0,0,0,0,0,0),(13,.18,.14,-.41,12,-17,9),(16,.48,.05,-.91,23,9,11),(18.2,.54,-.38,-1.45,47,19,5)),
         'rail':traj((0,0,0,0,0,1.7,0),(3.4,0,0,0,0,2.2,0),(9.2,0,0,0,0,0,0)),'pool_cover':{'morph':{'lift':[[0,.65],[4,.60],[8,.42],[14,.25],[27,.25]],'loose':[[0,.03],[18,.18],[32,.38]]}}}
 else:
  actors['worker']['drop']=[[0,0],[3,-.08],[7,-.49],[12,-.55],[17,-.37],[22,0]]
  actors['worker']['spine']=[[0,12,6,0],[7,32,14,0],[11,35,8,-6],[15,26,4,0],[22,3,0,0]]
  actors['worker']['hands']={'l':hand([[0,-1.07,.35,.85,.44],[6,-.75,.10,.46,1],[9,-.63,.02,.22,1],[13,-.29,.08,.23,1],[17,-.21,.23,.51,.8],[22,-.30,.67,.91,0]]),'r':hand([[0,-1.10,.33,.90,.2],[7,-.83,.08,.33,1],[11,-.59,.01,.23,1],[14,-.33,.16,.24,1],[18,-.34,.40,.54,.75],[22,-.50,.72,.92,0]])}
  actors['anton']['drop']=[[0,0],[8,-.12],[13,-.15],[19,0]]
  actors['anton']['hands']={'l':hand([[0,.34,.15,1.59,1],[6,.34,.16,1.45,1],[12,.39,.17,1.34,1],[17,.48,.36,1.2,.8],[23,.61,.76,1,0]]),'r':hand([[0,.18,.16,1.56,1],[8,.19,.18,1.31,1],[13,.19,.18,1.31,1],[17,.28,.33,1.12,.8],[23,.53,.82,.9,0]])}
  props={'brace':traj((0,0,0,0,0,0,0)),'wedge':traj((0,0,0,0,0,0,0),(7,0,0,0,0,0,0),(9.5,.05,.06,.10,-8,3,11),(14,.54,.18,.02,0,0,0)),
         'rail':traj((0,0,0,0,0,1.7,0),(3,0,0,0,0,3.8,0),(9,0,0,0,0,5.0,0),(14,0,0,0,0,4.2,0)),'coupler':traj((0,0,0,-.09,0,2,0),(9,0,.01,-.26,0,5,0),(14,0,.01,-.22,0,4.2,0)),'pool_cover':{'morph':{'lift':[[0,.65],[4,.40],[9,.04],[18,.015]],'loose':[[0,.12],[8,.30],[25,.39]]}}}
 # Rehearsal corrections: the free sheet falls to the front of the rail (not
 # through the kneeling helper); spare cloth sits on the rim, then follows a hand.
 props['pool_cover'].update(traj((0,0,-1.47,0,0,0,0)))
 props['rag']=traj((0,.15,-.79,-.29,0,0,-7),(18,.15,-.79,-.29,0,0,-7))
 if r1:
  actors['anton']['root']=[[0,.40,.48,0],[6,.39,.45,2],[11,.40,.43,-3],[17,.61,.22,10],[19.7,.61,.22,10],[23,.61,.64,-15],[27,.61,.76,-15],[34,1.22,2.13,-128]]
  actors['anton']['drop']=[[0,0],[10,0],[14,-.17],[17.5,-.51],[19,-.50],[23,0]]
  actors['anton']['spine']=[[0,3,-4,0],[10,6,-5,0],[14,20,7,0],[17,34,8,-2],[20,24,8,0],[23,4,0,0]]
  actors['anton']['hands']['l']=hand([[0,.32,.14,1.72,1],[9.8,.32,.14,1.72,1],[12,.40,.23,1.46,1],[15.2,.65,.15,.98,1],[18.2,.79,-.21,.40,1],[21,.62,.33,.79,.53],[23,.64,.59,.90,0]])
  actors['anton']['hands']['r']=hand([[0,.13,.14,1.73,1],[9,.13,.14,1.73,1],[12,.23,.17,1.44,.95],[17.9,.70,-.22,.46,.88],[19,.72,-.21,.45,1],[21,.60,.24,.81,1],[23,.56,.47,.97,1],[27,.57,.60,.93,1],[34,1.34,2.23,.92,1]])
  props['rag']=traj((0,.15,-.79,-.29,0,0,-7),(19,.15,-.79,-.29,0,0,-7),(21,.0,-.31,.10,-8,0,2),(23,-.04,-.08,.25,0,-9,4),(27,-.03,.05,.21,0,0,4),(34,.74,1.68,.22,0,-7,4))
 else:
  actors['worker']['root']=[[0,-1.28,.61,18],[5,-.88,.51,16],[9,-.36,.41,14],[16,-.33,.40,8],[23,-.52,.88,-13],[34,-.98,2.18,163]]
  actors['worker']['drop']=[[0,0],[3,-.08],[7,-.53],[12,-.60],[17,-.37],[22,0]]
  actors['anton']['root'][0]=[0,.40,.48,0];actors['anton']['root'][1]=[6,.39,.46,2]
  for hand_track in actors['anton']['hands'].values():
   for keyframe in hand_track['keys']:
    if keyframe[0]<=13:keyframe[3]+=.12
 props['phone']={'visible':[[0,0],[19.9,0],[20,1],[29,1],[31,0]],**traj((0,1.70,.22,-.13,0,0,-28),(20,1.70,.22,-.13,0,0,-28),(23,1.57,.14,.29,0,0,-28),(29,1.57,.14,.29,0,0,-28),(32,1.77,.22,-.12,0,0,-28))}
 if final:cam=camera((0,-2.14,-3.47,1.42,.19,.73,1.03,34),(34,-2.02,-3.32,1.43,.57,.99,1.04,34)) if L else camera((0,2.61,-2.88,1.33,.02,.68,1.02,36),(34,2.75,-2.79,1.33,.19,.99,1.08,36))
 elif closing:cam=camera((0,.03,-.74,1.32,1.10,.60,1.30,45),(34,.11,-.72,1.32,1.11,.63,1.26,45)) if L else camera((0,1.86,-.27,1.54,1.12,.66,1.31,46),(34,1.92,-.31,1.55,1.14,.66,1.27,46))
 elif L:cam=camera((0,-1.52,-2.46,1.44,.05,.44,1.14,36),(7,-1.23,-2.12,1.39,-.06,.31,1.10,38),(16,-1.11,-1.93,1.30,.29,.26,1 if r1 else .78,40),(23,-1.10,-1.96,1.36,.40,.48,1.05,39))
 else:cam=camera((0,2.15,-1.38,1.47,-.24,.48,1.20,35),(7,2.13,-1.36,1.45,-.17,.50,1.07 if r1 else .90,36),(16,2.02,-1.31,1.39,-.09,.38,1.03 if r1 else .76,38),(23,2.02,-1.32,1.46,.13,.60,1.13,36))
 if not closing and not final:
  if L and r1:cam=camera((0,-1.91,-2.87,1.43,.04,.43,1.14,32),(7,-1.64,-2.43,1.39,-.06,.31,1.12,35),(16,-1.45,-2.32,1.28,.31,.16,.89,35),(23,-1.49,-2.36,1.36,.40,.48,1.02,36))
  elif L:cam=camera((0,-1.87,-2.76,1.46,.04,.39,1.12,34),(6,-1.65,-2.35,.96,-.24,.32,.72,35),(13,-1.33,-1.85,.64,-.22,.22,.46,37),(23,-1.70,-2.43,1.27,.20,.44,.98,35))
  else:cam=camera((0,3.13,-2.59,1.37,-.21,.40,1.03,32),(8,3.03,-2.41,1.31,-.12,.45,.96,31),(16,2.99,-2.45,1.26,.04,.40,.91,32),(23,3.01,-2.53,1.37,.17,.55,1.03,33))
 # The late insert is physically bound to the performer's actual hand and
 # never left hanging off the extended fingers by an independent pose spline.
 actors['vera']['hands']['r']['grip']=[[0,0],[19.85,0],[21.5,1],[29.1,1],[30.9,0]]
 props['phone']['held']={'actor':'vera','hand':'r','weight':[[0,0],[19.90,0],[20.03,1],[30.99,1],[31.00,0]]}
 props['replacement']={'visible':[[0,0],[14.20,0],[15.2,1 if r1 else 0],[34,1 if r1 else 0]]}
 marks=[(0,0),(29.98,0),(30.9,.28),(32.4,1.31),(34,2.67)]
 props['cart']=traj(*[(sec,dx,.05*dx,0,0,0,0) for sec,dx in marks])
 for wno in range(4):props['cartwheel_'+str(wno)]=traj(*[(sec,dx,.05*dx,0,0,math.degrees(dx/.125),0) for sec,dx in marks])
 if final:
  if L:cam=camera((0,-2.61,-1.62,.87,.16,.89,1.02,30),(30,-2.61,-1.62,.87,.16,.89,1.02,30),(34,-2.31,-1.52,.88,.53,1.10,.99,31))
  else:cam=camera((0,1.57,-1.05,.74,-.34,.84,1.04,30),(30,1.57,-1.05,.74,-.34,.84,1.04,30),(34,1.63,-1.16,.83,.09,1.02,1.03,30))
 if not L and not r1 and not final:
  # Unlike the prior elevated reverse (which was still collinear with the rail),
  # clear faces from below its physical sweep without putting the lens in the van.
  if closing:cam=camera((0,2.03,.37,1.45,1.10,.61,1.29,47),(24,2.01,.31,1.47,1.11,.60,1.28,48),(34,2.09,.39,1.45,1.11,.60,1.27,47))
  else:cam=camera((0,1.26,-1.11,.79,-.08,.40,1.06,29),(8,1.38,-1.25,.64,-.26,.27,.87,31),(16,1.49,-1.25,.65,-.13,.31,.89,31),(23,1.54,-1.31,.78,.15,.51,1.02,31))
 # He yields the view after logging the mark. On the old blocking the back
 # post crossed his eyes regardless of the lens in the final two inserts.
 actors['denis']['root']=[p for p in actors['denis']['root'] if p[0]<23]+[[23,-.26,.94,-13],[26,-.98,1.18,-19],[29,-1.23,1.47,44],[34,-1.23,1.47,40]]
 if not r1:props['pool_cover'].update(traj((0,0,-1.47,0,0,0,0),(6,0,-1.47,0,0,0,0),(10,0,-1.99,0,0,0,0),(34,0,-1.99,0,0,0,0)))
 # New ordinary-pair observations: actual free hand around cloth rather
 # than a separate world spline; clearance in each individual lens/timeslot.
 if r1:
  actors['anton']['hands']['r']['grip']=[[0,0],[18.75,0],[19.25,.78],[34,.72]]
  props['rag']['held']={'actor':'anton','hand':'r','socket':'palm','weight':[[0,0],[18.7,0],[19.30,1],[34,1]]}
 if not closing and not final and not L and not r1:
  # First both hands AND worker's head; after the lean let the lens find the
  # object at ankle level in the central band, above the subtitle/title-safe.
  cam=camera((0,2.52,-2.62,1.30,-.04,.43,1.06,29),(5.0,2.47,-2.58,1.26,-.04,.43,1.05,29),(8.4,-1.10,-1.19,.87,-.57,.14,.56,31),(10.2,-1.43,.59,.59,-.60,.07,.29,35),(13.8,-1.46,.65,.53,-.42,.09,.26,35),(17.2,1.76,-1.84,.85,-.03,.30,.81,33),(23,2.38,-2.18,1.21,.17,.55,.99,32))
 if closing and not final and L:
  # Move around the foreman's shoulder, so the yellow tripod on the far
  # side no longer coincides with the listening lead's eyes.
  cam=camera((0,-.25,-1.84,1.53,1.00,.64,1.30,42),(21,-.20,-1.76,1.54,1.03,.63,1.32,43),(24,-.36,-1.25,1.37,1.08,.56,1.29,44),(30,-.34,-1.22,1.38,1.11,.58,1.30,44),(34,-.42,-1.43,1.41,.84,.65,1.30,41))
 if final and not L:
  # Do not choose the same frontal pose for the two states. Check the actual
  # repaired double-mark at chest level in R1, wedge near the foot in R2.
  cam=(camera((0,2.06,-2.75,1.26,.14,.67,1.31,32),(30,2.06,-2.75,1.26,.14,.67,1.31,32),(31.75,.87,-.60,1.66,.26,.11,1.79,46),(32.42,1.05,-.75,1.57,.31,.14,1.66,42),(34,2.29,-3.0,1.24,.26,.97,1.06,30)) if r1 else camera((0,2.18,-2.67,1.01,.00,.61,.90,30),(30,2.18,-2.67,1.01,.00,.61,.90,30),(31.1,-.99,.78,.42,-.21,.13,.095,37),(31.86,-1.01,.81,.43,-.23,.12,.098,37),(32.45,1.06,-.80,1.21,.24,.13,1.45,33),(33.15,.88,-.67,1.36,.25,.12,1.56,46),(34,2.36,-2.97,1.1,.30,.94,1.0,29)))
 if r1:clear_lift(actors['anton'])
 return {'version':1,'clock':'scene','duration':34,'actors':actors,'props':props,'camera':cam}
for i in range(1,13):
 outcome='R1' if i in (1,2,5,6,9,10) else 'R2';key=f'E01.S06.P{i:02}';filename=f'a{i:03}.json'
 (args.stage_dir/filename).write_text(json.dumps(write(i,outcome),separators=(',',':'))+'\n')
 cat['shots'][key]={'set':'square','setup':'measured','model':'assets/visual/set03.glb','lite':'assets/visual/lod/set03.glb','cast':cast,'clip':'assets/visual/clips/'+filename}
args.catalog.write_text(json.dumps(cat,ensure_ascii=False,indent=2)+'\n')
