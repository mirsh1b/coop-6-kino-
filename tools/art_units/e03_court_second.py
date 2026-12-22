"""Wind, a rolling empty mic case and a physical side monitor, E03.S01 14–30s.
The monitor only receives a still, properly licensed photograph on the designated
seat. Public figures are neither modeled nor animated. All action is performed by
the existing fictional cast. Run after e03_court_opening.py.
"""
from e03_court_entry import WORLD
from pathlib import Path
import math,sys,hashlib
from PIL import Image,ImageOps
from e03_court_opening import cast as opening
from e03_court_model import Model,insert,ROOT
from e02_street_reels import MODELS,rows,rig,tr,hand,write
from e04_balance import bake
from e04_reels import at
from merge_unit import write as merge_unit
V='assets/visual/'
def photo(source):
 raw=Path(source).read_bytes()
 if hashlib.sha256(raw).hexdigest()!='6e47482e822da9343a73a882cf120cac174e036a8a3bacb719667684550468cf':raise ValueError('wrong public source photograph')
 im=Image.open(source);assert im.size==(1880,1160)
 # 4:3 crop: remove blank space to the left, preserve the unaltered subject.
 im=im.crop((181,0,1728,1160)).resize((640,480),Image.Resampling.LANCZOS)
 p=ROOT/(V+'portraits/g03.webp');p.parent.mkdir(parents=True,exist_ok=True);im.save(p,format='WEBP',quality=90,method=6,exif=b'')
def second_set(seat):
 w=insert(seat)
 if seat=='d':
  # First sheet is blown off the chair; the second remains. Rebase the first actual
  # draw near its centre so the moving sheet can rotate, avoiding rotations about world zero.
  first=w.mesh.pop('court_record_0')
  for surf in first.values():surf.p=[(x+1.63,y-.479,z+1.723) for x,y,z in surf.p]
  w.mesh['court_sheet']=first
 else:
  w.mat('plain','dfdac3',.83)
  w.quad('court_sheet','plain',(-.148,-.098,0),(.148,-.098,0),(.148,.098,0),(-.148,.098,0))
 w.mat('back','e1ddc6',.81);w.quad('court_sheet','back',(-.148,.098,-.0012),(.148,.098,-.0012),(.148,-.098,-.0012),(-.148,-.098,-.0012))
 for n,col,r,m in [('rim','262e30',.47,.27),('shell','38414a',.67,.24),('strap','76604c',.84,0),('latch','8d9794',.32,.72),('wood','b08551',.83,0),('graphite','363739',.82,.12),('pencil','9f7942',.73,0),('bezel','2e3439',.48,.3),('display','929896',.40,.12),('badge','47655b',.72,0)]:w.mat(n,col,r,m)
 # Fitted empty microphone case closed and rolling through a shallow arc. Rails,
 # spring clasps, swivel feet and a molded handle are genuine silhouette detail.
 n='court_case';w.box(n,'shell',(0,0,.117),(.346,.211,.195));w.box(n,'rim',(0,0,.177),(.35,.217,.022))
 for x in (-.126,.126):
  for y in (-.073,.073):w.tube(n,'rim',(x,y-.012,.039),(x,y+.012,.039),.038,12)
  w.box(n,'latch',(x,-.110,.173),(.036,.008,.039))
 for x in (-.052,.052):w.tube(n,'rim',(x,-.005,.211),(x,-.005,.248),.009)
 w.tube(n,'rim',(-.052,-.005,.248),(.052,-.005,.248),.011)
 n='court_puck';w.tube(n,'wood',(0,0,0),(0,0,.019),.036,24);w.tube(n,'strap',(0,0,.007),(0,0,.012),.0364,24)
 n='court_pencil';w.tube(n,'pencil',(0,0,-.078),(0,0,.07),.0042,6);w.tube(n,'graphite',(0,0,.07),(0,0,.083),.0042,6,.00015)
 # Monitor physically points south. Wall-facing side and cable are public; photo is never public set texture.
 x,y,z=2.84,3.19,1.52;n='court_monitor_frame'
 w.box(n,'rim',(x,y,.04),(.46,.3,.08));w.tube(n,'latch',(x,y,.07),(x,y,1.36),.033,16);w.box(n,'bezel',(x,y,z),(.78,.072,.605));w.box(n,'rim',(x,y+.041,z),(.38,.075,.27))
 for j in range(10):w.box(n,'latch',(x-.145+j*.033,y+.081,z+.06),(.016,.004,.021))
 if seat=='v':
  w.quad('court_monitor_still','display',(x-.368,y-.037,z-.276),(x+.368,y-.037,z-.276),(x+.368,y-.037,z+.276),(x-.368,y-.037,z+.276),[(0,1),(1,1),(1,0),(0,0)])
 return w
def motion():
 prev,p0=opening();a={}
 endArcs={
 'major':[(1.9,2.77,4.35,145),(5.4,2.85,4.52,125),(10.1,3.10,4.72,116),(16,3.12,4.75,111)],
 'denis':[(.65,-1.89,1.27,-164),(2.0,-1.81,1.19,131),(3.50,-1.62,1.07,153),(5.0,-1.55,1.19,156),(8.2,-1.54,1.29,171),(11.0,-1.54,1.32,-171),(13.5,-1.63,1.31,-162),(16,-1.68,1.29,-157)],
 'vera':[(1.5,.87,2.12,-99),(3.7,.58,2.16,-98),(5.7,.49,2.08,-74),(8.7,.74,2.22,127),(11.2,1.13,2.34,110),(13.3,1.52,2.34,93),(16,1.55,2.35,108)],
 'nina':[(1.9,-2.84,3.25,-29),(4.1,-2.66,2.99,85),(6.1,-2.62,2.96,63),(9.8,-2.63,2.95,69),(12.2,-2.62,2.93,74),(16,-2.64,2.97,69)],
 'gleb':[(2.0,2.20,2.63,-49),(5.6,2.15,2.62,-41),(8.1,2.13,2.63,-99),(11.8,2.10,2.61,-110),(16,2.13,2.63,-84)],
 'adulta':[(3.0,-3.39,2.62,84),(7.7,-3.10,2.63,82),(12.5,-2.86,2.59,83),(16,-2.82,2.59,79)],
 'adultb':[(3.0,-1.41,2.62,-91),(7.7,-1.12,2.63,-91),(12.5,-.88,2.59,-90),(16,-.84,2.59,-88)]}
 for idx,(r,old) in enumerate(prev.items()):
  body=rig([(0,*old['root'][-1][1:]),*endArcs[r]],
    [(0,*old.get('neck',[[0,0,0,0]])[-1][1:]),(1+.12*idx,5,7-idx,0),(3.5+.13*idx,15-idx,4*idx-11,-1),(6.8+.16*idx,9+idx,12-2*idx,0),(10.3,3,7-idx,0),(13.2,13,-12+idx,1),(16,4,8,-1)],
    [(0,*old.get('spine',[[0,0,0,0]])[-1][1:]),(3.4,9 if r=='denis' else 3,2,-1),(6.1,6 if r=='nina' else 1,-3,1),(11,4,1,-1),(16,2,-2,0)])
  bake(body,16,{s:v[-1][1:] for s,v in old['feet'].items()});a[r]=body
 # Anchor the lowered desk surface motion to its bearers' already constrained aisle.
 deck=rows((0,-2.41,2.61,.82),(3,-2.40,2.62,.82),(7.7,-2.11,2.63,.82),(12.5,-1.87,2.59,.815),(16,-1.83,2.59,.815))
 for r,sign in [('adulta',-1),('adultb',1)]:
  for side,dy in [('l',.139*sign),('r',-.139*sign)]:hand(a[r],side,[[t,x+.737*sign,y+dy,z-.005,1] for t,x,y,z in deck],[[0,.71],[16,.71]])
 # A curling lightweight sheet catches the wind twice; neither camera changes its flight.
 sheet=rows((0,-1.63,1.723,.479,0,0,0),(.65,-1.63,1.723,.479,0,0,0),(1.05,-1.621,1.703,.503,14,-4,1),
 (1.42,-1.589,1.692,.595,39,-12,-8),(1.89,-1.542,1.615,.704,48,13,-17),(2.32,-1.49,1.563,.792,22,18,-22),
 (2.7,-1.432,1.49,.86,-4,-11,-17),(3.10,-1.402,1.448,.904,-11,-14,-13),(3.54,-1.426,1.415,.898,-5,-7,-9),
 (4.11,-1.45,1.453,.923,5,-4,-9),(6.47,-1.50,1.54,.797,8,-6,-5),(8.42,-1.581,1.674,.537,3,-2,-4),
 (9.1,-1.61,1.711,.479,0,0,-4),(16,-1.61,1.711,.479,0,0,-4))
 # Grip the sheet's near edge only after contact. Fingers do not follow the wind.
 t=[0,2.72,3.05,3.35,4.11,6.47,8.42,9.1,9.7,10.3,16]
 keys=[]
 for j in t:
  x,y,z,*_=at(sheet,j);keys.append([j,x-.091,y-.067,z+.004,at([[0,0],[2.72,0],[3.35,1],[9.7,1],[10.3,0],[16,0]],j)[0]])
 hand(a['denis'],'r',keys,[[0,.02],[3.05,.05],[3.4,.48],[9.7,.45],[10.3,.04],[16,.04]])
 puck=rows((0,-1.88,1.70,.47),(8.1,-1.88,1.70,.47),(9.55,-1.87,1.68,.478),(10.4,-1.76,1.67,.557),(11.1,-1.73,1.714,.480),(16,-1.73,1.714,.480))
 # A fitted case rolls to the standing partner's near shoe, decelerates & stays there.
 case=rows((0,1.77,1.68,.001,0,0,-8),(2.05,1.77,1.68,.001,0,0,-8),(2.75,1.53,1.70,.001,0,0,-13),(3.55,1.09,1.78,.001,0,0,-22),
 (4.2,.812,1.845,.001,0,0,-29),(4.57,.711,1.875,.001,0,0,-32),(4.78,.688,1.88,.001,0,0,-33),(16,.688,1.88,.001,0,0,-33))
 book=[];pencil=[]
 for j in sorted({q[0] for q in a['nina']['root']}|{0,6,7.5,9,10.3,11.4,12.6,13.4,14.4,16}):
  x,y,yaw=at(a['nina']['root'],j)
  if j==0:
   bx,by,bz,*_=p0['court_register']['transform'][-1][1:];book.append([0,bx,by,bz,0,0,0])
  else:book.append([j,x+.115,y-.199,.925,0,0,0])
  u=at([[0,0],[10.3,0],[11.4,.36],[12.6,.89],[13.4,1],[16,1]],j)[0]
  pencil.append([j,x+.091-.179*u,y-.222+.238*u,.965+.686*u,0,56-37*u,0])
 hand(a['nina'],'l',[[j,x-.072,y-.003,z-.065,1] for j,x,y,z,*_ in book],[[0,.63],[16,.63]])
 hand(a['nina'],'r',[[j,x,y,z,at([[0,1],[13.1,1],[14.4,0],[16,0]],j)[0]] for j,x,y,z,*_ in pencil],[[0,.46],[13.4,.46],[14.4,.06],[16,.06]])
 p={'court_bundle':{'transform':[[0,*p0['court_bundle']['transform'][-1][1:]]]},'court_deck':tr(*deck),'court_register':tr(*book),'court_sheet':tr(*sheet),'court_puck':tr(*puck),'court_case':tr(*case),'court_pencil':tr(*pencil)}
 return a,p
def create(root=ROOT,merge=True):
 root=Path(root);a,p=motion();entries={}
 cams=[
 [[0,-2.14,-.50,1.48,-.55,1.95,1.27,43],[1.0,-1.89,-.39,1.43,-1.34,1.62,.92,40],[2.5,-.87,-.13,1.68,-1.45,1.55,.80,40],[3.6,-.65,.02,1.76,-1.42,1.43,.93,43],[5.3,-.56,.18,1.62,-1.47,1.49,.89,41],[7.3,-.69,.75,1.18,-1.52,1.66,.59,39],[9.2,-.79,.96,1.09,-1.43,1.71,.51,38],[10.9,-.80,.96,1.09,-1.57,1.71,.485,40],[12.35,-1.78,.41,1.29,-2.24,2.52,1.25,43],[14.20,-2.01,.31,1.42,-2.57,2.92,1.52,47],[16,-2.12,.33,1.42,-2.62,2.95,1.52,47]],
 [[0,2.55,.47,1.59,-.34,1.92,1.18,43],[1.2,2.45,.46,1.51,.71,2.00,1.01,40],[2.53,2.20,.41,1.34,1.39,1.77,.62,39],[3.9,1.92,.52,1.10,.96,1.90,.37,40],[5.4,1.75,.50,1.08,.67,1.97,.34,40],[7.4,1.92,.37,1.39,1.44,2.64,1.02,41],[9.4,2.05,.34,1.47,2.42,2.91,1.33,43],[11.3,2.07,.69,1.53,2.84,3.19,1.52,48],[13.2,2.07,.76,1.54,2.81,3.19,1.51,48],[14.59,2.06,.40,1.48,1.73,2.60,1.31,43],[16,2.01,.29,1.48,1.27,2.40,1.30,42]]]
 for i,(seat,letter,cam) in enumerate(zip(('denis','vera'),'dv',cams),3):
  model=V+f'e03_court_second_{letter}.glb';second_set(letter).emit(root/model);clip=V+f'clips/ce03s01p0{i}.json'
  write(root/clip,dict(version=1,clock='shot',baked=True,duration=16,camera=cam,actors=a,props=p));entry=dict(set='courtyard',setup='measured',model=WORLD,dressing=dict(model=model),cast=[dict(role=r,model=V+MODELS[r]+'.glb') for r in a],clip=clip)
  if seat=='vera':entry['portraits']=[dict(visibility='vera',node='court_monitor_still',photo=V+'portraits/g03.webp')]
  entries[f'E03.S01.P0{i}']=entry
 if merge:merge_unit(root,'E03',dict(schema=1,shots=entries),entries,replace=True)
 return entries
if __name__=='__main__':
 if '--source-photo' in sys.argv:photo(sys.argv[sys.argv.index('--source-photo')+1])
 create(merge='--no-merge' not in sys.argv)
