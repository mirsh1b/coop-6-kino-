"""Film the authentic previous E01 source on the real contest screen, then look back to the niche.
No replay actors live in the room. One existing neutral staff member, no added audio.
"""
from pathlib import Path
import argparse
from e10_competition_hall import tools,ROOT,V
from e05_s04_transfer_open import stance,hands,write
from e04_balance import bake
from e04_final_tracks import xform
from e04_score import rows
from merge_unit import write as merge
from e10_quiet_call import recess, TABLE
O=(0,0,0);FOLDER=(4.77,5.50,TABLE[2]+.0085);COPY=(4.69,5.59,1.02)
def niche(w):
 # Match the exact later quiet-room bench and glazing, not a second table
 # that changes colour, width and rear wall at the screen-to-room cut.
 shared=recess()
 for n in ('call_partition','call_workbench'):
  dest='contest_archive_table' if n=='call_workbench' else n
  for material,surface in shared.mesh[n].items():
   if material=='glass':continue # next shot has the same fully cut-out panes
   w.mats[material]=shared.mats[material]
   w.mesh[dest][material]=surface
 n='contest_archive_folder'
 w.box(n,'cork',(0,0,.013),(.325,.234,.026));w.box(n,'paper',(0,.008,.021),(.302,.192,.019))
 for dx in (-.123,.125):w.box(n,'brass',(dx,-.082,.031),(.016,.017,.007))
 for i in range(7):w.box(n,'seam',(0,-.061+.017*i,.031),(.236-(i%3)*.016,.002,.001))
 n='contest_archive_copy'
 w.box(n,'paper',(0,0,0),(.211,.143,.0035))
 for j in range(9):w.box(n,'panel',(0,-.056+j*.014,.002),(.174-(j%3)*.019,.0012,.001))
 return w
def motion():
 a=stance('major',[(14,4.69,5.95,19),(15.51,4.68,5.95,12),(18.70,4.69,5.94,15),(20.55,4.68,5.94,10),(22.91,4.66,5.93,2),(24,4.66,5.93,2)],
  [(14,5,12,0),(16.3,1,16,-1),(18.8,11,-4,1),(20.4,17,-3,1),(22.4,17,0,0),(24,12,3,0)],
  [(14,2,-2,0),(16,4,0,1),(19.8,10,1,0),(21.89,12,1,0),(24,9,-2,1)],
  [(14,0),(18.9,-.014),(21.12,-.048),(24,-.042)])
 bake(a,24)
 props={}
 props['contest_archive_folder']=xform(O,(14,*FOLDER),(24,*FOLDER))
 copy=[(14,4.69,5.69,1.090,13,0,4),(16.82,4.698,5.63,1.08,-8,0,7),(18.79,4.70,5.57,1.104,-17,0,5),(21.12,4.704,5.54,1.058,-18,0,2),(22.93,4.69,5.58,1.025,-8,0,3),(24,*COPY,-8,0,2)]
 props['contest_archive_copy']=xform(O,*copy)
 for s,dx in (('l',.079),('r',-.078)):
  knots=[(t,x+dx,y+.031,z+.009,1,.28) for t,x,y,z,rx,ry,rz in copy]
  hands(a,s,knots)
 return {'major':a},props
D=[(14,3.02,3.84,1.82,.06,6.409,2.16,35),(14.67,3.15,3.80,1.87,.06,6.409,2.16,32),(15.51,3.29,3.77,1.88,.06,6.409,2.16,31),
 (18.2,3.33,3.76,1.88,.085,6.407,2.153,31),(19.61,3.35,3.78,1.86,.17,6.36,2.10,32),(20.75,3.08,3.91,1.78,.65,6.13,1.99,33),
 (21.66,2.63,4.17,1.73,2.26,5.99,1.67,34),(22.48,3.21,4.29,1.66,4.26,5.94,1.379,37),(23.43,3.79,4.55,1.53,4.71,5.40,1.199,37),(24,3.85,4.59,1.51,4.69,5.30,1.16,35)]
W=[(14,-1.10,3.75,1.55,.06,6.409,2.16,37),(14.63,-1.16,3.66,1.60,.06,6.409,2.16,31),(16.3,-1.14,3.64,1.66,.08,6.41,2.15,30),
 (18.0,-.80,3.61,1.66,.11,6.396,2.16,30),(19.46,-.68,3.54,1.69,.258,6.378,2.153,30),
 (20.48,.76,3.41,1.76,1.21,6.193,1.97,32),(21.38,2.39,3.44,1.79,3.81,5.89,1.56,35),
 (22.31,4.11,4.11,1.64,4.68,5.82,1.39,36),(23.38,5.26,4.52,1.60,4.81,5.39,1.0,35),(24,5.39,4.89,1.66,4.72,5.32,1.18,35)]
def cell(root=ROOT,activate=False):
 root=Path(root);g={};a,p=motion();dress=V+'e10_cell_niche.glb';niche(tools()).emit(root/dress)
 for i,(r,cam) in enumerate([('denis',D),('vera',W)]):
  sid=f'E10.S02.P0{7+i}';fp=V+f'clips/e10_s02_cell_{r[0]}.json'
  write(root/fp,{'version':1,'clock':'scene','baked':True,'duration':42,'actors':a,'props':p,'camera':rows(*cam)})
  g[sid]={'set':'contest_hall','setup':'measured','model':V+'e10_competition_hall.glb','cast':[{'role':'major','model':V+'actor05.glb'}],'dressing':{'model':dress},'clip':fp,
   'portraits':[{'node':'contest_screen','photo':V+f'portraits/e10_cell_{r[0]}.webp','visibility':r,'atlas':{'cols':10,'rows':12,'fps':12,'frames':120}}]}
 if activate:merge(root,'E10',{'schema':1,'shots':g},list(g),replace=True)
 return g
if __name__=='__main__':
 arg=argparse.ArgumentParser();arg.add_argument('--root',type=Path,default=ROOT);arg.add_argument('--activate',action='store_true');q=arg.parse_args();cell(q.root,q.activate)
