"""Independent paired camera lenses for the two authorised civilian inserts.
No driver controls, target, aircraft simulation or weapons are present. Slots
show a shared physical performance, not two copies of a character's story.
Run this source inside an existing checkout, after building both full sets.
"""
from pathlib import Path
import json
from e04_score import pose,hand,tr,rows,fixedfeet
from e04_balance import bake
ROOT=Path(__file__).resolve().parents[2]
def private_set(asset,people):
 return {'set':asset,'setup':'measured','model':'assets/visual/'+asset+'.glb','cast':[{'role':p,'model':'assets/visual/actor%02d.glb'%num} for p,num in people]}
def boat():
 # The launch and passenger share one metre of departure; feet stay on the
 # boarding step, rather than walking relative to a moving deck.
 cam={9:[[0,-3.65,-4.40,2.06,.55,1.43,.96,31],[2,-3.55,-4.25,2.03,.51,1.56,1.03,31],[4.0,-3.46,-4.08,1.98,.55,1.62,1.04,31],[6,-3.37,-3.99,1.97,.94,1.69,1.00,32]],10:[[0,2.77,-2.61,1.77,.04,1.71,1.18,38],[1.87,2.73,-2.53,1.76,.08,1.70,1.18,38],[3.6,2.76,-2.53,1.76,.19,1.66,1.21,39],[6,2.86,-2.55,1.78,.74,1.69,1.21,38]]}
 a=pose(-.33,1.56,85,[(0,1,-9,-2),(.85,7,9,0),(2.0,12,5,1),(3.1,-3,9,1),(4.1,-6,16,2),(6,-3,22,1)],[(0,2,0,0),(.9,5,4,0),(2.0,10,5,0),(3.2,3,1,1),(6,-1,0,0)])
 fixedfeet(a,{'l':(-.298,1.727,.074),'r':(-.388,1.434,.074)})
 hand(a,'r',[(0,-.15,1.54,1.08,.98),(.82,-.08,1.58,1.11,1),(1.60,.045,1.57,1.18,1),(2.33,.102,1.60,1.19,1),(2.76,.115,1.62,1.18,.99),(3.18,-.038,1.52,1.045,.93),(3.83,-.24,1.45,.89,.73),(6,-.27,1.42,.84,.38)],[(0,.68),(2.25,.78),(2.83,.07),(3.4,.15),(6,.19)])
 hand(a,'l',[(0,-.165,1.80,1.08,1),(.95,-.036,1.77,1.12,1),(1.9,.070,1.78,1.17,1),(2.5,.075,1.78,1.18,1),(2.96,-.08,1.87,1.03,.86),(3.6,-.23,1.85,.88,.40),(6,-.31,1.79,.88,.27)],[(0,.48),(2.26,.53),(2.84,.11),(6,.22)])
 b=pose(.65,1.83,-89,[(0,0,-12,-2),(.88,11,-4,-1),(2,9,-2,1),(2.9,5,3,0),(4,-4,-11,0),(6,2,-15,2)],[(0,1,0,0),(1.04,5,0,-2),(2.16,12,-2,-1),(3.2,2,0,0),(6,1,0,1)])
 travel=[(0,0,0,0),(3.71,0,0,0),(4.23,.025,.004,.004),(5.07,.33,.041,.013),(6,.96,.095,.006)]
 b['root']=[[t,round(.65+x,5),round(1.83+y,5),-89] for t,x,y,z in travel]
 b['elevation']=[[t,.253+z] for t,x,y,z in travel]
 b['feet']={side:[[t,round(x+bx,5),round(y+by,5),round(.327+z,5)] for t,x,y,z in travel] for side,bx,by in [('l',.67,1.685),('r',.61,1.97)]}
 hand(b,'r',[(0,.47,1.95,1.14,.78),(.88,.365,1.87,1.16,.94),(1.72,.24,1.81,1.18,1),(2.24,.185,1.75,1.18,1),(2.7,.175,1.73,1.18,1),(3.2,.36,1.76,1.25,1),(3.71,.45,1.75,1.27,1),(4.23,.475,1.754,1.274,1),(5.07,.78,1.791,1.283,1),(6,1.41,1.845,1.276,1)],[(0,.14),(1.72,.10),(2.17,.23),(2.49,.73),(3,.80),(6,.76)])
 hand(b,'l',[(0,.46,1.59,1.14,.72),(.91,.34,1.59,1.15,.88),(1.87,.22,1.58,1.16,.98),(2.35,.17,1.57,1.16,1),(2.8,.21,1.59,1.19,1),(3.22,.36,1.62,1.26,1),(3.71,.44,1.63,1.28,1),(4.23,.465,1.634,1.284,1),(5.07,.77,1.671,1.293,1),(6,1.40,1.725,1.286,1)],[(0,.10),(1.85,.09),(2.24,.29),(2.57,.71),(3.4,.66),(6,.67)])
 props={'municipal_launch':tr(*travel),'folded_blanket':{'holdChain':[{'actor':'adulta','hand':'r','socket':'palm','offset':[0,-.047,0],'weight':rows((0,1),(2.28,1),(2.62,1),(2.86,0),(6,0))},{'actor':'adultb','hand':'r','socket':'palm','offset':[0,-.063,0],'weight':rows((0,0),(2.18,0),(2.44,.40),(2.68,.92),(2.85,1),(6,1))}]}}
 # The basin is the same launch with the published, tangible shore extension.
 # Rebuilding camera tracks must not roll a shipped environment back to its bare shell.
 s=private_set('e06_launch',[('adulta',14),('adultb',15)]);s['model']='assets/visual/e06_s05_basin.glb'
 return s,cam,dict(adulta=a,adultb=b),props,6
def terminal_wind():
 # The cloth turns around the roof socket, not the aircraft or screening view.
 return {'transform':[[t,0,0,0,0,pitch,yaw,1] for t,pitch,yaw in (
  (0,0,0),(.7,-.6,1.3),(1.6,-2.8,5.2),(2.6,-1.7,3.8),(3.3,-4.1,7.3),
  (4.1,-3.3,6.1),(5.4,.4,-1.1),(6.35,-1.8,3.4),(7.4,-.35,.8),(8,0,0))]}
def plane():
 # Camera never leaves the depot. A real geometric fuselage travels behind
 # the window mullions, separated from an independently wheeled local practical.
 cam={9:[[0,-1.06,-4.48,1.43,.25,3.98,2.32,31],[1.27,-1.04,-4.39,1.43,-.16,4.0,2.44,31],[4.1,-.97,-4.28,1.44,.32,4.07,2.48,32],[6.68,-.91,-4.26,1.46,1.13,4.04,2.37,32],[8,-.89,-4.22,1.47,1.27,3.74,2.19,32]],10:[[0,.96,-4.07,1.39,.02,3.50,2.05,31],[1.2,.96,-4.06,1.40,-.15,3.69,2.25,31],[3.6,.94,-4.01,1.43,-.08,3.96,2.50,32],[6.63,.93,-3.90,1.45,.64,4.0,2.41,32],[8,.89,-3.87,1.45,.64,3.83,2.20,32]]}
 a=pose(-1.36,1.35,84,[(0,3,-7,0),(.82,9,-5,2),(2,2,6,0),(3.98,-5,21,1),(5.54,2,0,0),(7.2,7,-4,-1),(8,7,-4,-1)],[(0,2,0,0),(1,7,2,0),(2,4,3,-1),(4.4,6,2,0),(6.1,4,0,0),(8,1,1,0)])
 move=[(0,0,0,0),(.63,0,0,0),(1.38,.096,.014,0),(2.84,.57,.10,0),(4.9,1.29,.21,0),(6.20,1.72,.32,0),(6.74,1.78,.33,0),(8,1.78,.33,0)]
 a['root']=[[t,-1.36+x,1.35+y,84] for t,x,y,z in move];bake(a,8)
 hand(a,'r',[(t,-1.15+x,1.69+y,.996,1) for t,x,y,z in move],[(0,.27),(.65,.66),(1.40,.74),(6.4,.71),(6.9,.34),(7.49,.14),(8,.16)])
 hand(a,'l',[(0,-1.49,1.52,1.09,.55),(1.38,-1.31,1.59,1.03,.64),(2.84,-.88,1.61,1.01,.70),(4.9,-.14,1.72,.98,.69),(6.2,.31,1.86,.99,.73),(6.74,.35,1.87,.98,.71),(8,.40,1.78,.94,.44)],[(0,.19),(2,.26),(4,.20),(6,.25),(8,.17)])
 # Closely spaced keys approximate constant ground speed, not an abrupt ease at every mullion.
 travel=[]
 for i in range(35):
  t=.6+i*.20;x=69.0*i/34;travel.append((round(t,4),round(x,4),round(-.47*i/34,4),round(.74*i/34,4)))
 props={'rolling_lamp':tr(*move),'far_airliner':tr((0,0,0,0),*travel,(8,69,-.47,.74))}
 props['far_airliner']['visible']=[[0,0],[.595,0],[.6,1],[7.395,1],[7.4,0],[8,0]]
 props['air_wind_fabric']=terminal_wind()
 return {**private_set('e07_airview',[('adulta',14)]),'dressing':{'model':'assets/visual/e07_airfield_atmosphere.glb'}},cam,{'adulta':a},props,8
def generate(root=ROOT,activate=True):
 root=Path(root);units={};clips={}
 for ep,builder in [('E06',boat),('E07',plane)]:
  unit={'schema':1,'shots':{}};static,cameras,actors,props,duration=builder()
  story=json.loads((root/f'story/episodes/{ep}.json').read_text())['scenes'][ep+'.S05'];actual={s['id']:s for s in story['shots']}
  for idx,cam in cameras.items():
   sid=f'{ep}.S05.P{idx:02d}';shot=actual[sid];assert shot['visibility']==('denis' if idx==9 else 'vera') and shot['durationMs']==duration*1000
   path=f'assets/visual/clips/{ep.lower()}_s05_p{idx:02d}_transit.json';clip={'version':1,'clock':'shot','duration':duration,'camera':cam,'actors':actors,'props':props};clips[path]=clip
   unit['shots'][sid]={**static,'clip':path}
  units['art/units/'+ep+'.json']=unit
 if activate:
  for unit in units.values():
   for s in unit['shots'].values():
    for path in [s['model'],*[a['model'] for a in s['cast']]]:assert (root/path).is_file()
  from merge_unit import write as merge_unit
  for path,update in units.items():merge_unit(root,Path(path).stem,update,update['shots'],replace=True)
  for path,obj in clips.items():
   dest=root/path;dest.parent.mkdir(exist_ok=True,parents=True);dest.write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n')
 return units,clips
if __name__=='__main__':u,c=generate();print(len(u),'units,',len(c),'distinct directed lenses')
