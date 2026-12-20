"""Public archive threshold. Coordinates in Blender XYZ; role grants are separate.
No voice, choices, private writing or later developments are encoded here."""
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/art_units'))
from e04_balance import bake
from e04_reels import window
D,V,A='denis','vera','archivist'
ROLES={D:1,V:2,A:13}
SCENE='E05.S01'
CUP=(1.91,2.245,.931)
GLOVE=(1.38,1.98,.914)
BOOK=(1.77,1.95,.914)
PEN=(1.78,1.97,.94)
def actor(root,neck,spine):return {'root':root,'neck':neck,'spine':spine}
def hand(a,side,keys,grip):
 a.setdefault('hands',{})[side]={'space':'world','pad':'palm_locked','keys':keys,'grip':grip}
def move(base,world):
 return {'transform':[[r[0],*[round(r[i+1]-base[i],6) for i in range(3)],0,0,0,1] for r in world]}
def contact(world,ofs):return [[t,round(x+ofs[0],6),round(y+ofs[1],6),round(z+ofs[2],6),1] for t,x,y,z in world]
def score():
 d=actor([[0,2.21,3.19,-17],[2.5,2.16,3.02,-15],[5.3,2.12,2.71,-12],[7.6,2.11,2.605,-15],[13.2,2.09,2.575,-18],[16,2.09,2.575,-19]],
  [[0,3,-8,0],[2.7,1,-3,1],[5.1,10,7,0],[7.2,-4,-12,1],[10.45,-1,-18,1],[12.2,2,-13,1],[13.5,14,9,1],[14.5,16,5,0],[16,3,-14,0]],
  [[0,3,1,1],[3.3,2,-2,1],[6,0,2,1],[10.6,0,0,2],[13.3,9,-2,1],[14.5,15,-5,-1],[16,4,-3,0]])
 v=actor([[0,1.65,3.16,3],[2.4,1.51,2.96,-17],[4.9,1.31,2.76,-19],[7.2,1.26,2.64,8],[12.3,1.255,2.62,13],[16,1.265,2.61,18]],
  [[0,1,7,1],[2,5,-12,1],[4.5,-4,7,1],[7.2,2,-12,0],[10.4,4,13,1],[11.3,-4,-6,1],[13.7,13,8,-2],[16,9,5,1]],
  [[0,2,0,1],[3.7,3,-1,2],[6.4,1,3,1],[11.3,0,-1,1],[14.7,7,0,1],[16,9,2,1]])
 a=actor([[0,1.61,1.575,166],[3.2,1.62,1.59,164],[6.8,1.61,1.655,170],[10.54,1.61,1.655,174],[14.1,1.64,1.65,158],[16,1.64,1.65,158]],
  [[0,11,8,2],[2.3,13,9,1],[3.9,-2,-10,0],[5.6,-4,14,1],[8.15,10,4,-2],[10.3,3,-5,1],[11.5,-3,-9,1],[12.8,5,12,2],[14.7,8,-11,1],[16,0,8,1]],
  [[0,9,3,1],[3.9,0,2,1],[6.4,3,-1,1],[8.5,9,4,2],[10.5,5,3,0],[13.4,7,-4,1],[16,3,-2,1]])
 # A level cup travels with its handle under the right palm. It first touches
 # the fixed coaster exactly on the Foley mark, not halfway through a release.
 cup=[[0,1.987,2.985,1.064],[2.5,1.966,2.827,1.069],[5.3,1.927,2.509,1.063],[7.6,1.942,2.452,1.070],[10.58,1.944,2.449,1.069],[11.75,1.956,2.448,1.078],[12.63,1.953,2.411,1.078],[13.18,1.932,2.337,1.054],[13.89,1.916,2.260,.958],[14.22,1.911,2.246,.936],[14.35,*CUP],[16,*CUP]]
 hand(d,'r',contact(cup[:-1],(.065,.004,.046))+[[14.75,1.975,2.249,.979,.99],[15.18,2.021,2.337,1.015,.83],[16,2.13,2.545,.993,.38]],[[0,.67],[12.5,.67],[14.38,.68],[14.85,.22],[15.28,.08],[16,.06]])
 # The archivist straightens the loose glove pair toward the public lip; no
 # detached floating cloth and no document identifiers on the common set.
 gl=[[0,*GLOVE],[6.65,*GLOVE],[7.72,1.379,1.986,.914],[8.42,1.379,2.045,.914],[9.07,1.385,2.104,.914],[16,1.385,2.104,.914]]
 hand(a,'l',[[0,1.48,1.84,.981,.62],[3.3,1.46,1.83,.994,.55],[5.28,1.41,1.91,.956,.82],[6.3,1.39,1.949,.935,.96],*contact(gl[1:-1],(.010,-.028,.018)),[10.05,1.419,2.04,.96,.93],[11.25,1.46,1.918,1.035,.74],[12.9,1.493,1.909,1.07,.75],[14.74,1.482,1.877,.975,.6],[16,1.49,1.868,.977,.6]],[[0,.16],[6,.2],[7.45,.38],[9.1,.38],[10.4,.15],[16,.08]])
 hand(v,'l',[[0,1.77,3.053,.91,.26],[4.9,1.47,2.66,.974,.38],[10.32,1.41,2.51,.982,.61],[12.88,1.421,2.415,1.026,.85],[14.15,1.421,2.296,1.018,.90],[16,1.412,2.231,.965,.96]],[[0,.09],[12.4,.09],[14.1,.24],[16,.19]])
 cast={D:d,V:v,A:a}
 for performer in cast.values():bake(performer,16)
 base=json.loads((ROOT/'art/support/e05_reading.json').read_text())['pivots']
 p={k:{'visible':[[0,0]]} for k in base if k not in ('hall_door','hall_chair','coat_chair')}
 p.update(intake_station={'visible':[[0,1]]},intake_box_d={'transform':[[0,0,0,0,0,0,0,1]]},intake_box_v={'transform':[[0,0,0,0,0,0,0,1]]},intake_cup=move(CUP,cup),intake_gloves=move(GLOVE,gl),intake_book={'visible':[[0,1]]},intake_pen={'visible':[[0,1]]})
 return cast,p
CAMS={
 1:[[0,2.91,3.22,1.69,1.60,1.62,1.31,35],[3.35,2.82,3.09,1.65,1.59,1.65,1.29,37],[6.55,2.78,2.96,1.59,1.59,1.73,1.27,40],[9.05,2.76,2.90,1.51,1.48,1.99,1.095,39],[10.60,2.75,2.91,1.55,1.61,1.61,1.46,40],[12.65,2.73,2.23,1.71,1.70,1.82,1.30,38],[14.35,2.70,2.05,1.74,1.91,2.245,.991,43],[16,2.72,2.10,1.76,1.84,2.11,1.06,42]],
 2:[[0,.73,3.075,1.60,1.79,2.34,1.13,33],[2.65,.76,3.04,1.61,1.72,2.13,1.19,34],[5.4,.77,2.91,1.54,1.60,1.63,1.39,38],[7.65,.80,2.73,1.34,1.4,2.01,.979,43],[9.1,.82,2.69,1.27,1.414,2.10,.967,44],[10.58,.81,2.72,1.42,1.60,1.61,1.40,37],[13.35,.81,2.66,1.41,1.61,1.625,1.40,38],[16,.83,2.66,1.30,1.415,2.17,.999,40]]}
def produce():
 from e05_intake_middle import score as middle, CAMS as cam2
 from e05_intake_final import score as last, CAMS as cam3
 first=score();second=middle(*first);stages=[(first,CAMS,16),(second,cam2,18),(last(*second),cam3,14)];rows={};files={}
 for (actors,p),cameras,duration in stages:
  for role in (D,V):actors[role]['costume']='everyday'  # same faces and earned rank; only the shot's outer layer changes
  for n,cam in cameras.items():
   sid=SCENE+'.P'+str(n).zfill(2);fp='assets/visual/clips/e05_intake_p'+str(n).zfill(2)+'.json'
   files[fp]={'version':1,'clock':'shot','duration':duration,'camera':cam,'actors':actors,'props':p}
   rows[sid]={'set':'reading_hall','setup':'measured','model':'assets/visual/e05_reading.glb','dressing':{'model':'assets/visual/e05_intake.glb'},'cast':[{'role':r,'model':f'assets/visual/actor{i:02}.glb'} for r,i in ROLES.items()],'clip':fp}
 return rows,files
def write():
 rows,clips=produce();p=ROOT/'art/units/E05.json';unit=json.loads(p.read_bytes());assert all(k not in unit['shots'] or unit['shots'][k]==row for k,row in rows.items())
 for fp,c in clips.items():(ROOT/fp).write_text(json.dumps(c,separators=(',',':'),allow_nan=False)+'\n')
 unit['shots'].update(rows);p.write_text(json.dumps(unit,ensure_ascii=False,separators=(',',':'))+'\n')
if __name__=='__main__':write()
