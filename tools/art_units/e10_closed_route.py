"""Existing W pair only: civil volunteer finds a closed approach and detours.
Shared entry/exit are source arrays; no story, cue, script, or approved media edits.
"""
from pathlib import Path
from copy import deepcopy
from e02_street_reels import ROOT,load,write,rig,rows,hand
from e04_balance import bake
from e04_reels import at,window
from e02_carbon_insert import aff
from e10_clean_layer import kit,V,actors
from merge_unit import write as merge

DRESS=V+'e10_closed_route.glb'
SPECS=(('denis',5,1,7),('vera',6,2,8))
def dressing(m):
 for tag,col,rough,metal in [('fence_old','59635d',.79,.44),('fence_capped','88917d',.69,.41),('used_board','9a7952',.91,0),('kraft_tape','c7ae7d',.82,0),('damp_ruts','686d62',.62,.12),('canvas_w','76644b',.92,0)]:
  m.mat(tag,col,rough,metal)
 n='closed_lane';B=lambda mat,pt,size:m.box(n,mat,pt,size);T=lambda mat,a,b,r:m.tube(n,mat,a,b,r,10)
 for x in (-3.82,-2.62,-1.23):
  B('fence_old',(x,4.447,.53),(.055,.058,1.05));B('fence_capped',(x,4.447,1.052),(.064,.066,.032));B('fence_old',(x,4.447,.027),(.21,.306,.052))
 for z in (.19,.90):
  B('fence_old',(-3.23,4.447,z),(1.15,.048,.045));B('fence_old',(-1.925,4.447,z),(1.325,.048,.045))
 for i in range(16):
  x=-3.76+i*.161
  if abs(x+2.62)>.057:B('fence_old',(x,4.448,.544),(.018,.021,.675))
 T('fence_capped',(-3.79,4.417,.907),(-2.66,4.417,.193),.014)
 B('fence_capped',(-2.67,4.410,.70),(.136,.032,.054));B('canvas_w',(-2.621,4.393,.67),(.071,.030,.070))
 for i,(x,y,z,d) in enumerate([(-2.37,3.775,.18,(.42,.42,.36)),(-1.78,3.804,.16,(.47,.40,.32))]):
  n=f'closed_carton_{i+1}'
  B('used_board',(x,y,z),d);B('kraft_tape',(x+.018,y,z+d[2]/2+.001),(.047,d[1]-.02,.003))
  B('kraft_tape',(x+.018,y-d[1]/2-.001,z+d[2]/2-.023),(.047,.003,.052))
  B('canvas_w',(x-.14,y-d[1]/2-.002,z+.024),(.084,.004,.014))
 n='closed_damp'
 for i in range(9):
  x=-3.55+i*.227;y=3.452-.08*(i%2);B('damp_ruts',(x,y,.004),(.091+.016*(i%3),.028,.0025))
 # Only an unmarked public folder, never a private image or disclosed writing.
 m.box('contest_closed_folder','canvas_w',(0,0,.002),(.245,.147,.005))
 m.box('contest_closed_folder','kraft_tape',(-.082,0,.006),(.028,.147,.004))
 m.box('contest_closed_folder','used_board',(.021,-.021,.001),(.177,.090,.004))

def volunteer():
 a=rig([(0,-3.36,3.59,6),(1.30,-3.36,3.60,9),(2.47,-3.28,4.013,5),(3.25,-3.29,4.017,10),(3.83,-3.26,3.81,31),(4.56,-3.15,3.44,62),(5.48,-2.75,3.37,87),(6.38,-2.22,3.34,91),(7.41,-1.76,3.32,103),(8.56,-1.49,3.43,95),(9,-1.48,3.43,95)],
  [(0,2,4,0),(2.18,7,9,0),(2.78,11,-11,-4),(3.37,8,-17,2),(4.25,8,11,0),(5.81,6,-14,0),(7.42,5,9,0),(9,6,9,0)],
  [(0,3,-2,0),(2.5,9,0,1),(3.36,4,2,0),(5.3,9,-3,1),(7.75,5,2,0),(9,6,0,0)],
  [(0,-.013),(2.45,-.03),(3.17,-.053),(4.8,-.028),(5.75,-.018),(7.91,-.028),(9,-.016)])
 a['costume']='everyday';bake(a,9);return a

def read_clips(root):
 return lambda i:load(root/V/f'clips/e10_clean_s05p{i:02}.json')

def folder_motion(a,p):
 point=[-.118,4.313,.936,0,0,-13,1]
 p['contest_closed_folder']={'transform':[[0,*point],[4.0,*point],[4.75,-.137,4.354,.981,13,0,-13,1],[5.49,-.126,4.305,1.012,19,0,-11,1],[6.68,-.168,4.309,.936,0,0,-12,1],[9,-.168,4.309,.936,0,0,-12,1]]}
 o=a['archivist'];k=o['hands']['l'];k['keys']=[k['keys'][0],[3.3,-.252,4.57,1.056,.39],[3.8,-.213,4.410,.971,.74],
 *[[round(v/12,6),*[round(j,6)for j in aff(at(p['contest_closed_folder']['transform'],v/12),(-.082,.055,.022))],1]for v in range(48,82)],
 [7.35,-.262,4.492,1.002,.39],k['keys'][-1]]
 k['grip']=[k['grip'][0],[4,.49],[6.75,.48],[7.63,.19],k['grip'][-1]]
 o['neck']=[o['neck'][0],[2.5,6,8,0],[4.05,18,-4,0],[5.45,17,-4,1],[6.75,15,4,1],[8.18,7,5,0],o['neck'][-1]]
 o['drop']=[o['drop'][0],[3.36,-.055],[4,-.131],[5.7,-.106],[6.85,-.136],[7.64,-.056],o['drop'][-1]]

def steer(clip,end,i):
 if i==5:
  middle=[(1.0,-1.26,3.69,1.70,-2.15,3.98,1.20,39),(2.16,-1.55,2.77,1.67,-2.98,4.02,1.20,31),(3.19,-1.60,2.75,1.66,-3.02,4.08,1.23,31),(4.38,-1.45,2.72,1.61,-2.91,3.68,1.02,32),(5.62,-1.06,2.57,1.58,-2.37,3.58,.85,30),(6.89,-1.29,2.68,1.54,-1.97,3.34,1.26,32),(7.89,-1.29,3.66,1.61,-.16,4.31,.96,40)]
 else:
  middle=[(1.2,-.12,4.00,1.74,-1.72,4.045,1.14,39),(2.29,-1.32,4.14,1.70,-2.98,4.13,1.01,27.5),(3.34,-1.37,4.139,1.68,-3.05,4.10,1.25,28),(4.48,-1.28,4.10,1.61,-2.79,3.66,.97,31),(5.87,-.92,4.11,1.68,-2.16,3.64,.56,27),(6.95,-.73,4.14,1.59,-.213,4.337,.96,42),(7.78,.41,3.99,1.58,-.10,4.32,.955,43)]
 return [[0,*clip['camera'][-1][1:]],*rows(*middle),[9,*end['camera'][0][1:]]]

def emit(root=ROOT,attach=False):
 root=Path(root);get=read_clips(root);src=load(root/'tools/art_units/e10_clean_layer_map.json')['shots'];truth=load(root/'story/episodes/E10.json')['scenes']['E10.S05']['shots'];maps={'schema':1,'shots':{}}
 kit(root/DRESS,False,decorate=dressing)
 stage=load(root/'art/units/E10.json')['shots']
 for who,i,b,e in SPECS:
  sid=f'E10.S05.P{i:02}';q=next(q for q in truth if q['id']==sid);assert(q['visibility'],q['atMs'],q['durationMs'],q['variant'])==(who,13000,9000,'W')
  before,end=get(b),get(e)
  # Recompute the public cast backbone from S04 and neutral generator only.
  # Do not open or consume the M shot or any family content.
  previous=load(root/stage['E10.S04.P0'+('5' if who=='denis'else '6')]['clip'])
  a=window(actors(previous),13,22);a['adulta']=volunteer()
  p=deepcopy(before['props'])
  for key,prop in p.items():
   row=prop['transform'];last=end['props'][key]['transform'][0];assert row[-1][1:]==last[1:]
   prop['transform']=[[0,*row[-1][1:]],[9,*last[1:]]]
  folder_motion(a,p)
  path=V+f'clips/e10_closed_p{i:02}.json'
  write(root/path,{'version':1,'clock':'shot','duration':9,'camera':steer(before,end,i),'actors':a,'props':p})
  base=deepcopy(src[f'E10.S05.P{b:02}']);base.pop('clip');base['dressing']={'model':DRESS};base['cast'].append({'role':'adulta','model':V+'actor14.glb'})
  base.update(variantOnly=True,performances={'W':{'clip':path}});maps['shots'][sid]=base
 write(root/'tools/art_units/e10_closed_route_map.json',maps)
 if attach:merge(root,'E10',maps,('E10.S05.P05','E10.S05.P06'),replace=True)
if __name__=='__main__':
 import sys
 emit(attach='--attach'in sys.argv)
