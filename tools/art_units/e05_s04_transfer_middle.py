"""E05.S04 19..35s: two actual conservation cart trips and independent grants.
No remote guests are duplicated as physical participants and no new choice is introduced.
"""
import argparse,json,math
from math import sin,cos,radians,degrees
from pathlib import Path
from copy import deepcopy
from e05_s04_transfer_open import *
from e04_balance import bake
from e05_transfer_arm import give_sill_clearance
from e05_review_station import review_station_model,WHEELS
from e09_print_set import painted,top
def supplies2(w):
 # Raised banknote-like stamp is just an ordinary municipal workshop foil with correction dots.
 n='transfer_foil';w.mat('transfer_tin','989a87',.41,.63);w.box(n,'transfer_tin',(0,0,0),(.075,.037,.0016))
 painted(w,'transfer_stamp_print',[('ГОРОДСКАЯ МАСТЕРСКАЯ',14),('ДАТА НЕ СВЕРЕНА',14)],('b7b7a3','424c4c'),(245,60));top(w,n,'transfer_stamp_print',0,0,.0010,.072,.034)
 for j in range(2):
  n='transfer_label_stock'+str(j);w.box(n,'record',(0,0,0),(.139,.074,.0023))
  w.tube(n,'clip',(-.056,.026,.002),(-.040,.026,.002),.0014,6)
 # Ordinary wet handling edge, clearly separate from authorization.
 n='transfer_wetlip'
 for i,(x,y) in enumerate([(.041,.084),(.049,.0848),(.058,.085),(.063,.086),(.068,.086)]):
  w.tube(n,'wet',(x,y,.026),(x+.003,y,.0267),.0025 if i%2 else .003,7)
def set2(root,seat,index,extra=None):
 w=model();supply(w);stations(w);review_case_model(w);special_shelf(w);review_station_model(w);supplies2(w);local_surface(w,seat,index)
 if extra:extra(w,seat)
 n=V+'e05_transfer_'+str(index)+'_'+seat[0]+'.glb';w.emit(root/n);glass(root/n);return n
def tail(track):return [0,*track[-1][1:]]
def endacts(old,role,root,neck,spine,drop):
 o=old[role];keys=lambda m,k:[tail(o[m]) if m in o else [0,*k[0][1:]],*k]
 return stance(role,keys('root',root),keys('neck',neck),keys('spine',spine),keys('drop',drop))
def pointlock(a,s,prop,offset,first,last,k_before,k_after,grip=.52,tweaks=None):
 """Real, measured pad on the moving support. Hands sample the exact smooth prop path, not ballasted key centres."""
 track=prop['transform'];tt=sorted({round(first+(last-first)*j/max(1,round((last-first)*8)),6) for j in range(max(1,round((last-first)*8))+1)}|{k[0] for k in track if first<k[0]<last})
 follow=[]
 for t in tt:
  x,y,z,rx,ry,rz,f=at(track,t);dx,dy,dz=offset(t) if callable(offset) else offset;u=radians(rx);ty=dy*cos(u)-dz*sin(u);tz=dy*sin(u)+dz*cos(u);q=radians(rz)
  follow.append((t,x+dx*cos(q)-ty*sin(q),y+dx*sin(q)+ty*cos(q),z+tz,1,grip if not callable(grip) else grip(t)))
 hands(a,s,list(k_before)+follow+list(k_after))
 if tweaks:pass
def offsettrack(src,dx=0,dy=0,dz=0,rx=0,ry=0,rz=0):
 return xform(O,*[(t,x+dx,y+dy,z+dz,ux+rx,uy+ry,uz+rz,sc) for t,x,y,z,ux,uy,uz,sc in src['transform']])
def labels(pr):
 for i,sf in enumerate(('original','extract')):pr['transfer_label_stock'+str(i)]=offsettrack(pr['transfer_tray_'+sf],-.074,.075,.034,14)
 pr['transfer_foil']=offsettrack(pr['transfer_tray_original'],.034,-.066,.029)
 pr['transfer_wetlip']=deepcopy(pr['transfer_tray_original'])
def entry(root,seat,number,duration,pe,props,cam,g,index,extra=None):
 fp=V+'clips/e05_s04_transfer_'+str(number)+'.json';f=set2(root,seat,index,extra)
 sid='E05.S04.P0'+str(number);g[sid]={'set':'reading_hall','setup':'measured','model':V+'e05_reading.glb','cast':[{'role':k,'model':V+'actor%02d.glb'%z}for k,z in CAST.items()],'dressing':{'model':f},'clip':fp}
 write(root/fp,{'version':1,'clock':'shot','baked':True,'duration':duration,'camera':cam,'actors':pe,'props':props})
def mid():
 old,bef=opening();p={}
 # All incoming screens, props and feet are from the preceding real shot; the upcoming tray world ends at stone top.
 for n,v in bef.items():p[n]={k:[tail(tr)] for k,tr in v.items()}
 a={}
 a[D]=endacts(old,D,[(.72,3.83,.99,-54),(1.54,3.48,.67,-50),(2.28,3.27,.15,-20),(2.81,3.35,-.12,0),(3.34,3.35,-.10,1),(4.20,3.35,.03,0),(4.78,3.41,-.009,3),(5.62,3.45,.002,-2),(6.37,3.46,.162,-4),(7.22,3.53,.189,9),(7.89,3.67,.08,27),(8.64,3.85,-.03,39),(9.16,3.91,-.085,45),(9.72,3.90,-.096,45),(10.75,3.70,.052,30),(11.96,3.46,.29,-24),(13.80,3.29,.38,-37),(15.10,3.40,.317,28),(16,3.52,.252,64)],
 [(1.74,2,-14,0),(2.90,15,3,1),(3.67,4,-3,1),(4.67,26,2,2),(5.34,27,-4,1),(6.80,13,5,0),(7.63,8,-8,0),(8.64,11,6,2),(9.55,20,-7,0),(11.25,4,8,-1),(13.80,1,-17,0),(16,8,7,-1)],
 [(2.61,14,1,0),(3.77,17,-2,1),(4.45,25,-1,0),(5.57,31,2,0),(6.74,15,-2,-1),(8.37,8,-4,1),(9.49,20,-3,0),(10.4,5,0,1),(14.6,4,-3,0),(16,4,1,0)],
 [(2.75,-.10),(3.88,-.10),(4.52,-.30),(4.86,-.407),(5.81,-.402),(6.36,-.238),(7.15,-.096),(8.11,-.04),(9.08,-.075),(9.7,-.075),(10.54,0),(16,0)])
 a[E]=endacts(old,E,[(.65,3.81,-.72,78),(1.42,3.86,-.70,87),(2.04,3.88,-.68,86),(2.84,3.80,-.98,105),(3.88,3.65,-1.34,111),(5.06,3.43,-1.55,80),(6.52,3.32,-1.52,116),(7.78,3.30,-1.41,157),(8.58,3.33,-1.26,176),(9.81,3.29,-1.19,179),(10.82,3.23,-1.30,179),(11.79,3.22,-1.47,176),(12.47,3.36,-1.46,146),(13.13,3.62,-1.355,114),(13.76,3.93,-1.035,91),(14.38,4.04,-.658,97),(15.05,4.055,-.34,98),(15.76,4.057,-.167,97),(16,4.057,-.167,97)],
 [(1.18,20,-3,0),(2.37,13,5,0),(3.26,3,-11,-1),(4.85,-1,6,0),(5.67,6,-13,0),(7.42,10,8,0),(8.91,22,6,1),(10.50,26,-2,1),(12.15,10,6,0),(13.06,4,-6,0),(14.47,8,-5,1),(15.89,18,3,-1)],
 [(1.48,18,-2,-1),(2.19,14,2,-1),(3.10,4,1,0),(6.19,5,0,0),(8.75,19,3,1),(9.98,28,-1,0),(10.99,30,1,0),(11.81,22,-1,1),(12.53,7,-1,0),(13.87,6,2,1),(15.49,13,-2,0),(16,14,-1,1)],
 [(1.24,-.095),(2.01,-.08),(3.03,0),(7.74,-.034),(8.73,-.215),(9.41,-.27),(10.38,-.403),(11.16,-.407),(11.89,-.276),(12.49,-.091),(13.65,-.035),(15.48,-.08),(16,-.08)])
 a[A]=endacts(old,A,[(1.07,3.69,.13,55),(2.03,3.78,.26,7),(2.94,3.95,.275,-5),(3.79,4.02,.216,-3),(5.22,4.04,.177,-10),(5.82,4.015,.043,-10),(6.24,4.00,-.264,-7),(6.85,4.00,-.617,-3),(7.51,3.99,-.978,-1),(8.08,3.92,-1.26,-18),(8.92,3.78,-1.52,-34),(10.24,3.73,-1.66,9),(11.46,3.71,-1.70,82),(12.65,3.73,-1.76,134),(14.45,3.72,-1.56,133),(16,3.72,-1.37,102)],
 [(1.14,8,-5,0),(2.48,1,11,1),(3.88,4,-13,0),(5.62,9,15,1),(6.05,3,-6,0),(7.32,7,-9,-1),(8.65,10,10,0),(10.60,14,-17,1),(12.35,19,-8,0),(13.85,5,15,1),(15.75,3,-7,1)],
 [(1.95,4,3,1),(3.76,3,-2,1),(5.65,8,-3,0),(6.88,6,1,0),(8.63,5,1,1),(11.42,13,2,-1),(14.05,4,-2,1),(16,3,-2,0)],
 [(2.03,-.01),(5.9,-.025),(7.72,-.03),(10.55,-.06),(12.64,-.07),(16,-.01)])
 # Slightly to window and back: two separate pushes occur around the archivist's intact clear aisle.
 cart=[(0,3.35,-.78,0),(2.91,3.35,-.78,0),(3.33,3.355,-.726,0),(3.82,3.360,-.620,0),(4.18,3.36,-.555,0),(4.45,3.36,-.546,0),(8.54,3.36,-.546,0),(9.01,3.36,-.566,0),(9.65,3.36,-.625,0),(10.05,3.36,-.663,0),(10.28,3.36,-.675,0),(16,3.36,-.675,0)]
 p['review_trolley']=xform(O,*cart)
 for n,(x,y,z) in WHEELS.items():p[n]=xform(O,*[(t,xx+x,yy+y,z,-degrees((yy+.78)/.084),0,0) for t,xx,yy,zz in cart])
 p['transfer_second_shelf']=xform(O,*[(t,x-3.35,y+.78,0) for t,x,y,z in cart])
 def tray_until(su,t):xyz=SOURCES[su];return [(u,xyz[0]+x-3.35,xyz[1]+y+.78,xyz[2]) for u,x,y,z in cart if u<=t]
 orig=tray_until('original',4.45)+[(4.9,3.44,-.546,.646),(5.18,3.44,-.494,.647),(5.58,3.44,-.302,.648),(5.94,3.44,-.166,.651),(6.16,3.44,-.14,.704),(6.51,3.46,-.135,.865),(6.98,3.53,-.154,1.077),(7.52,3.71,-.21,1.125),(8.12,3.94,-.303,1.14),(8.65,4.19,-.414,1.116),(9.05,4.282,-.45,1.073),(9.25,*TARGETS['original']),(16,*TARGETS['original'])]
 ext=tray_until('extract',10.28)+[(10.50,3.20,-.675,.583),(10.81,3.201,-.753,.584),(11.18,3.20,-.92,.586),(11.53,3.218,-1.075,.598),(11.85,3.255,-1.098,.770),(12.22,3.30,-1.119,.994),(12.62,3.48,-1.083,1.091),(13.14,3.74,-.95,1.136),(13.70,3.96,-.722,1.127),(14.26,4.13,-.449,1.128),(14.87,4.235,-.178,1.119),(15.29,4.268,-.035,1.104),(15.67,4.285,.035,1.068),(15.86,*TARGETS['extract']),(16,*TARGETS['extract'])]
 for kind,path in [('original',orig),('extract',ext)]:
  p['transfer_tray_'+kind]=xform(O,*path);p['transfer_reel_'+kind]=offsettrack(p['transfer_tray_'+kind],dz=.011)
 for n,targ in [('transfer_film',(4.295,-.719,1.065)),('transfer_card_blank',(4.290,-.809,1.066))]:
  init=bef[n]['transform'][-1][1:];mid=(4.084,-.603,1.131) if n=='transfer_film' else (4.080,-.690,1.095)
  p[n]=xform(O,(0,*init),(.77,*mid),(1.41,targ[0]-.022,targ[1]+.027,targ[2]+.025),(1.71,*targ),(16,*targ))
 labels(p)
 # Both actors use the rail before changing hands to the parcel. The first hand through the loading slot is below its shelf.
 for side,sgn in [('l',1),('r',-1)]:
  cpt=lambda t: tuple(at(p['review_trolley']['transform'],t)[i]+(sgn*.178,.265,.971)[i] for i in range(3))
  before=[(0,*old[D]['hands'][side]['keys'][-1][1:4],0,.13),(1.25,3.64+sgn*.19,.727,.95,.18,.12),(2.15,3.38+sgn*.18,.111,1.03,.62,.14),(2.74,*cpt(2.74),1,.40),(2.91,*cpt(2.91),1,.55)]
  before += [(t,*cpt(t),1,.55) for t in (3.15,3.33,3.57,3.82,4.02,4.18)]
  before += [(4.42,3.43+sgn*.115,-.432,.825,.81,.21),(4.77,3.44+sgn*.116,-.494,.677,.99,.25)]
  after=[(9.69,4.285+sgn*.115,-.390,1.116,.84,.19),(10.18,3.948+sgn*.17,-.092,1.05,.34,.14),(11.77,3.46+sgn*.16,.23,.927,0,.13),(16,3.52+sgn*.14,.25,.95,0,.13)]
  pointlock(a[D],side,p['transfer_tray_original'],(sgn*.115,.051,.021),4.88,9.49,before,after,lambda t:.59 if t<9.20 else .43)
  # The wet edge is on the clerk-facing positive Y lip and D's left distal fingertips graze it backing off.
  path=p['transfer_film' if side=='r' else 'transfer_card_blank'];off=(-.118,0,.006) if side=='r' else (-.072,.038,-.003)
  initial=[]
  z=old[E]['hands'][side];pointlock(a[E],side,path,off,0,1.86,[],[(2.18,4.11,-.71,1.11,.70,.16),(2.72,3.88,-.95,1.02,.2,.11),(4.56,3.44+sgn*.17,-1.49,.95,0,.13),(6.78,3.30+sgn*.17,-1.39,.94,.18,.12),(8.03,3.30-sgn*.16,-1.052,.681,.83,.21)],.25)
  initial=[(*q[:5],at(a[E]['hands'][side]['grip'],q[0])[0])for q in a[E]['hands'][side]['keys']]
  # Thumb rests on projecting SOUTH rubber shelf edge in the delayed second trip, never in the lid.
  for t in (8.54,9.01,9.65,10.05):
   xx,yy,zz=at(cart,t);initial.append((t,xx-sgn*.148,yy-.266,.855,1,.46))
  initial += [(10.29,3.20-sgn*.109,-.759,.690,.93,.22)]
  after=[(16,4.285-sgn*.113,-.020,1.085,1,.36)]
  pointlock(a[E],side,p['transfer_tray_extract'],(-sgn*.113,-.055,.021),10.50,15.92,initial,after,.54)
 # The archivist passes once at walking pace in the measured empty space between the cart and driven east sill.
 hands(a[A],'l',[(0,3.77,.18,.91,.08,.14),(1.91,3.83,.17,1.046,.48,.12),(3.33,3.90,.12,1.092,.61,.09),(5.61,3.89,.04,1.049,.52,.11),(7.06,3.89,-.87,1.014,.54,.11),(8.26,3.94,-1.42,.97,.24,.15),(10.92,3.68,-1.49,1.08,.54,.18),(12.45,3.71,-1.52,1.08,.46,.13),(16,3.77,-1.30,.98,.18,.12)])
 give_sill_clearance(a[E], 2)
 for n,v in a.items():bake(v,16,{s:tuple(rr[-1][1:]) for s,rr in old[n]['feet'].items()})
 support_card(a[E], 2)
 return a,p
def midcameras():
 return [rows((0,2.63,.69,1.61,3.80,.36,1.20,37),(1.68,2.40,.74,1.51,3.57,.27,1.12,35),(3.17,2.48,.21,1.23,3.34,-.41,.985,42),(4.41,2.72,.035,1.07,3.37,-.414,.77,43),(5.22,2.43,-.14,1.14,3.41,-.392,.700,39),(5.5,2.4,-.16,1.14,3.42,-.33,.706,40),(5.75,2.4,-.38,1.14,3.45,-.25,.702,41),(6,2.4,-.38,1.14,3.48,-.20,.74,41),(6.64,2.90,-.18,1.17,3.47,-.132,.976,39),(7.95,3.04,-.43,1.47,3.89,-.26,1.13,40),(9.19,3.41,-.81,1.53,4.27,-.434,1.12,43),(10.62,3.10,-.44,1.68,3.90,-.23,1.22,37),(12.24,2.85,-.34,1.57,3.68,-.57,1.12,36),(14.45,2.97,-.17,1.66,4.14,-.27,1.17,38),(16,3.13,-.05,1.61,4.26,.04,1.15,38)),
 rows((0,3.40,-1.42,1.64,3.99,-.53,1.156,42),(1.76,3.52,-1.45,1.67,4.27,-.73,1.085,44),(3.53,3.93,-2.14,1.49,3.53,-.79,1.08,37),(5.74,3.84,-2.02,1.41,3.62,-.54,1.0,39),(7.41,3.35,-2.12,1.46,3.69,-.74,1.027,36),(8.76,2.83,-1.77,1.12,3.24,-.84,.85,38),(10.39,2.65,-1.45,.91,3.18,-.744,.652,35),(11.60,2.56,-1.57,.99,3.20,-1.066,.69,36),(12.57,2.52,-.65,1.54,3.48,-1.032,1.14,39),(13.72,2.95,.19,2.06,3.97,-.68,1.18,40),(14.63,3.41,.84,2.10,4.16,-.16,1.16,38),(15.34,3.41,.84,2.10,4.17,.055,1.14,37),(16,3.41,.84,2.10,4.20,.105,1.12,38))]
def emit2(root=ROOT,activate=False):
 root=Path(root);a,p=mid();g={}
 for i,seat in enumerate((D,E)):
  props=deepcopy(p)
  if i:
   for j in range(2):props['transfer_origin_'+str(j)]=offsettrack(props['transfer_label_stock'+str(j)],dy=-.0004,dz=.0016)
  entry(root,seat,3+i,16,a,props,midcameras()[i],g,2)
 if activate:merge(root,'E05',{'schema':1,'shots':g},list(g))
 return g
if __name__=='__main__':
 arg=argparse.ArgumentParser();arg.add_argument('--root',type=Path,default=ROOT);arg.add_argument('--activate',action='store_true');q=arg.parse_args();emit2(q.root,q.activate)

