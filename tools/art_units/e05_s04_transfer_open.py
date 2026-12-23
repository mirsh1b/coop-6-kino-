"""E05.S04: one archive transfer, not a reconstruction of other shows or locations.
Two different measured views of the same hands, bodies and object history; no role-specific hidden cut.
Baselines: three performers and window-sill in the licensed reading hall, one case from E05.S03.
"""
from pathlib import Path
from math import sin,cos,pi,radians,degrees,atan2,hypot
from copy import deepcopy
import argparse,json
from e04_reels import at
from e05_transfer_arm import support_card
from e04_score import rows,hand
from e04_balance import bake
from e04_final_tracks import xform
from e05_s04_transfer_set import supply,local_surface,glass,stations
from e05_review_case import review_case_model,HINGE
from e09_print_set import model
from merge_unit import write as merge
ROOT=Path(__file__).resolve().parents[2];V='assets/visual/'
D='denis';E='vera';A='archivist';CAST={D:1,E:2,A:13}
O=(0,0,0);SILL=(4.32,.605,1.071);B0=(3.26,-.78,.872)
SOURCES={'original':(3.43,-.78,.646),'extract':(3.19,-.78,.583)}
TARGETS={'original':(4.285,-.450,1.064),'extract':(4.285,.035,1.064)}
def write(path,o):path.write_text(json.dumps(o,separators=(',',':'),ensure_ascii=False,allow_nan=False)+'\n')
def roots(r,n,s,drop=None):
 d={'root':rows(*r),'neck':rows(*n),'spine':rows(*s)}
 if drop:d['drop']=rows(*drop)
 return d
def hands(a,side,track):
 hand(a,side,[p[:5] for p in track],[(q[0],q[5]) for q in track]);a['hands'][side]['pad']='palm_locked'
def addpt(k,off):return (k[0],*(round(k[i+1]+off[i],6) for i in range(3)))
def ts(seq,*more):return sorted({q[0] for q in seq}|set(more))
def smoothblend(t,knot,a,b):
 p=at(knot,t)[0];return tuple(v+(z-v)*p for v,z in zip(a,b))
def zero(n):return [[0,*n]]
def setp(p,name,pos):p[name]=xform(O,(0,*pos))
def stance(role,pts,neck,spine,drop):
 n=roots(pts,neck,spine,drop)
 if role in (D,E):n['costume']='everyday'
 return n
def cord(p,events=None):
 # A weighted loop with a real ferrule hangs from the fixed brass eye.
 # All nine articulated segments meet without a hole; measured on the tooling side as well.
 for j in range(9):
  out=[]
  for t,x,y,z,sag in events or [(0,4.204,.736,1.115,.143)]:
   def atn(i):
    f=i/9;return (4.204+(x-4.204)*f,.85+(y-.85)*f-sag*sin(pi*f),2.215+(z-2.215)*f)
   u,v=atn(j),atn(j+1);dx,dy,dz=[b-a for a,b in zip(u,v)];l=(dx*dx+dy*dy+dz*dz)**.5
   # Current cords remain in the physical YZ window plane. Rx rotates local +Z toward -Y.
   assert abs(dx)<.00001
   out.append((t,*u,degrees(atan2(-dy,dz)),0,0,l/.15))
  p['transfer_cord'+str(j)]=xform(O,*out)
def start_set(p):
 for i in range(5):p['transfer_seam'+str(i)]={'visible':[[0,0],[.12+i*.68,0],[.14+i*.68,1]]}
 cord(p)
 from e05_review_station import WHEELS
 setp(p,"review_trolley",(3.35,-.78,0))
 for n,off in WHEELS.items():setp(p,n,(3.35+off[0],-.78+off[1],off[2]))
 for su,q in SOURCES.items():
  setp(p,'transfer_tray_'+su,q);setp(p,'transfer_reel_'+su,(q[0],q[1],q[2]+.011))
def special_shelf(w):
 # Middle displaced parcel tongues belong to this pile, not one of the three ledger boxes.
 for x,z in [(3.43,.646),(3.19,.583)]:
  w.box('transfer_second_shelf','oak',(x,-.78,z-.017),(.315,.210,.034))
  for xx in (x-.129,x+.129):
   w.tube('transfer_second_shelf','clip',(xx,-.69,z-.017),(xx,-.58,z-.129),.006,8)
def localemit(root,seat,index):
 w=model();supply(w);stations(w);review_case_model(w);special_shelf(w)
 try:from e05_review_station import review_station_model
 except ModuleNotFoundError:raise RuntimeError('Install the shared S03/S04 station source. No substitute placeholder.')
 review_station_model(w)
 local_surface(w,seat,index);name=V+'e05_transfer_'+str(index)+'_'+seat[0]+'.glb';w.emit(root/name);glass(root/name);return name
def casepos(p,path,open_at=None):
 p['review_blue_case']=xform(O,*path)
 tt=ts(path,*[t for t,*_ in (open_at or [])])
 p['review_blue_lid']=xform(O,*[(t,*[q+h for q,h in zip(at(path,t),HINGE)],at(open_at,t)[0] if open_at else 0,0,0) for t in tt])
def opening():
 link=[(0,*B0),(5.5,*B0),(6.35,*B0),(6.79,3.26,-.78,.907),(7.35,3.262,-.766,.987),(8.55,3.31,-.61,1.045),(9.30,3.34,-.43,1.072),(10.7,3.44,-.015,1.098),(12.3,3.67,.43,1.12),(14,4.0,.585,1.14),(15.1,4.22,.605,1.14),(15.69,4.30,.605,1.111),(16.15,4.32,.605,1.073),(16.45,*SILL),(19,*SILL)]
 card=[(0,4.30,.020,1.0632),(8.2,4.30,.02,1.0632),(9.32,4.29,.02,1.071),(10.32,4.29,.107,1.068),(11.66,4.299,.32,1.068),(13.14,4.31,.514,1.066),(13.81,4.32,.605,1.0632),(16.90,4.32,.605,1.0632),(19,4.32,.605,1.0632)]
 film=[(0,3.262,-.762,1.009),(3.92,3.262,-.762,1.009),(4.38,3.245,-.768,1.069),(4.98,3.21,-.808,1.178),(5.72,3.17,-.869,1.264),(7.19,3.142,-.993,1.232),(8.25,3.16,-1.14,1.188),(9.36,3.267,-1.296,1.165),(10.70,3.49,-1.302,1.175),(12.22,3.68,-1.147,1.207),(13.85,3.82,-.90,1.210),(15.44,3.92,-.703,1.180),(16.97,3.925,-.523,1.149),(18.04,3.907,-.498,1.144),(19,3.907,-.498,1.144)]
 d=stance(D,[(0,3.24,-.22,-146),(.86,3.23,-.20,-111),(2.12,3.24,-.23,-57),(3.72,3.25,-.28,-17),(5.46,3.26,-.33,1),(6.77,3.26,-.35,1),(7.62,3.27,-.32,1),(8.55,3.31,-.19,3),(9.30,3.34,-.005,3),(10.70,3.44,.392,2),(12.30,3.66,.84,3),(14,3.97,.994,9),(15.10,4.06,.998,19),(16.45,4.065,.97,30),(17.10,4.065,.97,30),(18.11,4.02,1.04,-6),(19,3.975,1.085,-28)],
 [(0,4,-8,0),(1.2,-2,-12,2),(2.85,10,8,1),(3.98,19,3,0),(6.48,20,-7,0),(7.26,9,-3,1),(8.62,-1,8,0),(10.36,2,13,1),(12.46,5,-12,0),(13.84,8,-14,-2),(15.73,23,-7,0),(17.12,20,-8,0),(18.38,2,-14,0),(19,5,-3,0)],
 [(0,3,-2,0),(2.81,2,-3,1),(5.37,16,-2,0),(6.47,23,1,1),(7.76,9,2,1),(9.53,7,-1,2),(12.3,7,0,-1),(15.77,17,-4,0),(16.86,14,-4,1),(19,4,0,1)],
 [(0,-.01),(3.53,-.01),(5.34,-.15),(6.37,-.20),(7.61,-.085),(9.57,-.06),(13.3,-.03),(15.69,-.081),(16.58,-.095),(17.62,-.017),(19,0)])
 v=stance(E,[(0,2.31,-.56,59),(1.60,2.56,-.63,70),(3.13,2.75,-.71,80),(4.18,2.83,-.76,87),(6.09,2.85,-.82,82),(7.34,2.858,-1.03,76),(8.52,2.91,-1.28,79),(9.48,3.06,-1.42,83),(10.72,3.30,-1.47,77),(12.22,3.49,-1.35,68),(13.85,3.61,-1.14,59),(15.44,3.71,-.923,56),(16.97,3.73,-.741,58),(19,3.715,-.727,57)],
 [(0,1,-9,-1),(2.74,16,5,0),(4.0,28,5,1),(5.23,7,2,0),(5.9,13,-4,0),(7.12,9,12,0),(8.43,2,12,-2),(10.8,4,8,-1),(12.24,2,-10,0),(14.19,5,16,2),(16.21,12,1,0),(19,10,7,1)],
 [(0,2,1,1),(3.87,17,-6,-2),(5.28,5,0,0),(7.94,4,2,-1),(12.2,5,-1,1),(18.38,4,2,-1)],[(0,0),(3.27,-.076),(4.29,-.105),(5.34,-.014),(7.64,0),(19,0)])
 a=stance(A,[(0,3.61,.71,-128),(1.14,3.61,.71,-103),(2.92,3.58,.65,-62),(4.68,3.66,.49,-24),(6.39,3.77,.27,28),(7.72,3.89,.151,62),(9.45,3.921,.127,75),(11.43,3.941,.091,96),(13.15,3.976,.129,110),(14.15,3.973,.21,116),(16.66,3.960,.25,112),(17.75,3.88,.17,66),(19,3.72,.085,50)],
 [(0,1,8,0),(1.75,7,14,0),(3.83,11,-11,-1),(5.38,17,5,1),(7.31,20,11,0),(9.56,24,2,-2),(11.56,9,9,0),(13.48,12,-15,1),(15.13,17,9,0),(16.81,20,-12,0),(18.63,1,-8,2)],
 [(0,2,2,0),(4.86,8,-4,1),(7.72,16,3,-1),(10.63,18,-2,0),(13.05,17,-4,-1),(15.14,15,2,-1),(17.01,13,3,0),(19,3,-1,1)],[(0,0),(6.2,-.01),(8.32,-.116),(12.61,-.113),(15.48,-.08),(17.35,-.022),(19,0)])
 for side,dx in [('l',.192),('r',-.192)]:
  knots=[(0,3.22+dx,-.31,1.0,0,.13),(2.2,3.19+dx,-.45,1.05,.24,.14),(3.55,3.245+dx,-.59,1.03,.69,.15),(5.32,3.26+dx,-.752,.958,.97,.18),(5.79,3.26+dx,-.78,.953,1,.62)]
  knots += [(t,x+dx,y,z+.081,1,.64) for t,x,y,z in link if 5.79<t<17]
  knots += [(16.93,SILL[0]+dx,.605,1.152,1,.61),(17.25,SILL[0]+dx,.643,1.173,.86,.27),(17.69,4.10+dx,.83,1.09,.4,.15),(18.36,3.97+dx,.99,.96,.04,.16),(19,3.91+dx,1.10,.91,0,.13)]
  hands(d,side,knots)
 # Vera picks up the opaque leg first and keeps her right palm and the emulsion 23mm apart; no direct film rubbing.
 knots=[(0,2.50,-.59,.979,0,.12),(2.12,2.74,-.70,1.067,.45,.17),(3.30,3.010,-.746,1.034,.87,.19),(3.92,3.262-.118,-.762,1.015,1,.25)]
 knots += [(t,x-.118,y,z+.006,1,.28) for t,x,y,z in film if t>3.92];hands(v,'r',knots)
 hands(v,'l',[(0,2.42,-.49,.89,.06,.12),(3.79,2.92,-.64,1.075,.50,.12),(5.22,3.00,-.66,1.18,.74,.12),(7.41,2.98,-.89,1.14,.43,.12),(10.36,3.33,-1.24,1.10,.38,.12),(13.9,3.72,-.95,1.10,.39,.12),(17.26,3.81,-.52,1.09,.38,.12),(19,3.80,-.50,1.08,.38,.12)])
 for side,dx,dy in [('l',-.12,.099),('r',-.134,-.072)]:
  start=[(0,3.56,.60,1.02,0,.12),(3.83,3.65,.53,1.065,.38,.12),(6.31,3.92,.34,1.09,.51,.13),(7.73,4.30+dx,.02+dy,1.077,.96,.18)]
  end=[(17.02,4.32+dx,.605+dy,1.071,1,.19),(17.43,4.24+dx,.50+dy,1.093,.66,.14),(18.44,3.86+dx,.15+dy,1.05,.22,.11),(19,3.84+dx,.09+dy,.94,0,.13)]
  hands(a,side,start+[(t,x+dx,y+dy,z+.009,1,.23) for t,x,y,z in card if 7.73<t<17]+end)
 p={};start_set(p);casepos(p,link);p['transfer_board']=xform(O,*card);p['transfer_film']=xform(O,*film)
 p['transfer_card_blank']=xform(O,(0,3.315,-.704,1.011),(3.98,3.315,-.704,1.012),(5.50,3.197,-.809,1.159,13,0,0),(7.13,3.152,-.937,1.118,13,0,0),(9.63,3.23,-1.204,1.067,10,0,0),(12.17,3.64,-1.088,1.11,13,0,0),(15.44,3.88,-.644,1.084,13,0,0),(16.97,3.916,-.461,1.054,13,0,0),(19,3.897,-.438,1.051,13,0,0))
 # The neutral card physically travels under the same left palm in both films. Only Vera gets the private ink surface.
 note=p["transfer_card_blank"]["transform"];knots=[(0,2.44,-.50,.95,0,.11),(2.09,2.82,-.59,1.10,.50,.12),(3.10,3.088,-.62,1.037,.78,.12)]
 for q in note:
  t,x,y,z,rx,ry,rz,k=q
  if t<3.1:continue
  off=.038;knots.append((t,x-.072,y+off*cos(radians(rx)),z+off*sin(radians(rx))-.003,1,.22))
 hands(v,"l",knots)

 # Select the restrained closed headphone from its native station, not an imaginary clone of the guest.
 pe={D:d,E:v,A:a}
 def lock(person,side,name,offset,t0,t1):
  old=person['hands'][side];p0=p[name]['transform'];dd=lambda t: at(p0,t)
  tt=sorted({round(t0+(t1-t0)*j/max(1,round((t1-t0)*8)),6) for j in range(max(1,round((t1-t0)*8))+1)}|{q[0] for q in p0 if t0<q[0]<t1})
  def point(t):
   x,y,z,rx,ry,rz,k=dd(t);dx,dy,dz=offset;u=radians(rx)
   return [t,x+dx,y+dy*cos(u)-dz*sin(u),z+dy*sin(u)+dz*cos(u),1]
  old['keys']=sorted([q for q in old['keys'] if q[0]<t0 or q[0]>t1]+[point(t) for t in tt],key=lambda q:q[0])
 for side,dx in [('l',.192),('r',-.192)]:lock(d,side,'review_blue_case',(dx,0,.081),5.79,16.93)
 lock(v,'r','transfer_film',(-.118,0,.006),3.92,19)
 # Approach from the performer's right, rather than threading the inactive
 # hand through her jacket. At 3.92 the original film-pinned track takes over.
 reach = v['hands']['r']['keys']
 v['hands']['r']['keys'] = [reach[0],
  [.48, 2.530, -.700, .995, .4725], [1.30, 2.700, -.760, .995, .75],
  [2.12, 2.770, -.810, 1.015, .75], [2.85, 2.9265, -.818, 1.01, .92],
  [3.30, 3.019, -.790, 1.024, .94], *[k for k in reach if k[0] >= 3.92]]
 lock(v,'l','transfer_card_blank',(-.072,.038,-.003),3.98,19)
 for side,dx,dy in [('l',-.12,.099),('r',-.134,-.072)]:lock(a,side,'transfer_board',(dx,dy,.009),8.2,17.02)
 for x in pe.values():bake(x,19)
 support_card(v, 1)
 return pe,p
def reverse_card_lens():
 # Stay on the inside face of the reading-window rail. The original crossed
 # behind the operator and photographed her collar instead of the two hands.
 # Follow the outer edge, rise to see the touch, then settle on the card.
 return rows(
  (0, 4.15, -1.954, 1.5, 2.6771, -0.6436, 1.3481, 33.3213),
  (1.1, 4.15, -1.954, 1.5, 2.8231, -0.6769, 1.3449, 33.3208),
  (2.28, 4.15, -1.954, 1.5, 2.9652, -0.7093, 1.3059, 33.3198),
  (3.35, 4.15, -1.954, 1.5, 3.1626, -0.7283, 1.1585, 33.319),
  (4, 4.15, -1.9541, 1.5, 3.219, -0.7313, 1.1082, 33.3189),
  (4.75, 4.15, -1.6078, 1.5, 3.1609, -0.772, 1.1946, 31.0886),
  (5.45, 4.1474, -1.6591, 1.5, 3.1148, -0.8218, 1.2734, 31.2336),
  (6.35, 4.1231, -1.3176, 1.75, 3.0998, -0.8839, 1.2655, 30.3771),
  (7.13, 4.102, -0.9874, 1.75, 3.0837, -0.9729, 1.2577, 29.8083),
  (8.35, 4.1396, -1.1161, 1.75, 3.115, -1.1328, 1.2332, 29.9183),
  (9.62, 4.15, -1.2543, 1.75, 3.2087, -1.2793, 1.2091, 29.8459),
  (10.6, 4.15, -1.2165, 1.75, 3.3807, -1.2754, 1.2231, 28.9384),
  (11.8, 4.15, -1.1451, 1.75, 3.5838, -1.1866, 1.2454, 27.3611),
  (12.5, 4.15, -1.1258, 1.75, 3.6216, -1.1558, 1.2421, 27.1976),
  (13.2, 4.15, -1.424, 1.8018, 3.6842, -1.0463, 1.2458, 27.899),
  (13.87, 4.15, -1.2932, 1.62, 3.743, -0.9411, 1.2355, 26.3461),
  (14.8, 4.15, -1.5388, 1.62, 3.8186, -0.7917, 1.2319, 28.5924),
  (15.9, 4.15, -1.4548, 1.6163, 3.8541, -0.693, 1.2166, 28.5514),
  (17.01, 4.15, -1.3114, 1.75, 3.8814, -0.5225, 1.1621, 29.6563),
  (18.05, 4.15, -1.2988, 1.75, 3.8698, -0.5075, 1.1599, 29.6821),
  (19, 4.15, -1.2884, 1.75, 3.8621, -0.4993, 1.159, 29.704))
def cameras():
 return [rows((0,2.57,.96,1.79,3.15,-.17,1.49,40),(1.25,2.54,.92,1.71,3.20,-.26,1.43,43),(3.56,2.48,.57,1.51,3.24,-.55,1.11,41),(5.81,2.46,.11,1.28,3.22,-.72,.979,40),(7.15,2.40,-.12,1.38,3.23,-.75,1.04,37),(8.56,2.39,-.08,1.46,3.29,-.50,1.11,35),(10.70,2.48,.00,1.55,3.44,-.003,1.19,35),(12.34,2.70,.20,1.62,3.68,.42,1.22,37),(14,3.10,.28,1.68,3.99,.60,1.22,43),(15.18,3.40,.33,1.63,4.22,.61,1.23,43),(16.47,3.49,.37,1.58,4.31,.616,1.154,43),(17.44,3.40,.52,1.70,4.11,.75,1.23,39),(19,2.99,.68,1.73,3.95,.62,1.37,37)),
 reverse_card_lens()]
def emit(root,activate=False):
 root=Path(root);people,p=opening();g={}
 for side,seat in enumerate((D,E)):
  sid='E05.S04.P0'+str(side+1);props=deepcopy(p)
  if seat==E:
   # Not on the actors' generic clip, not on Denis' survey geometry.
   # It rests in a small real tab clip at the same hand table until the section ends.
   props['transfer_versions']=deepcopy(props['transfer_card_blank'])
  fp=V+'clips/e05_s04_transfer_'+str(side+1)+'.json';file=localemit(root,seat,1)
  g[sid]={'set':'reading_hall','setup':'measured','model':V+'e05_reading.glb','cast':[{'role':k,'model':V+'actor%02d.glb'%v} for k,v in CAST.items()],'dressing':{'model':file},'clip':fp}
  write(root/fp,{'version':1,'clock':'shot','baked':True,'duration':19,'camera':cameras()[side],'actors':people,'props':props})
 if activate:merge(root,'E05',{'schema':1,'shots':g},list(g))
 return g
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=ROOT);p.add_argument('--activate',action='store_true');a=p.parse_args();emit(a.root,a.activate)

