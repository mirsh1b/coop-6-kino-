"""E07.S04, ordinary route: two body lenses observing one physical public bench.
Only printwork, channel selection and shared blocking: no new interactions or branches."""
from pathlib import Path
from math import cos,sin,pi,hypot
from copy import deepcopy
from e02_street_reels import ROOT,MODELS,load,rig,rows,hand,tr,write
from e04_balance import bake
from e04_reels import at,window
from e09_print_set import model,top
from e06_relief_square import printed
from merge_unit import write as merge
D=53
V='assets/visual/'
def kit(p):
 m=model()
 for k,h,r,z in [('receipt_steel','69716b',.48,.45),('receipt_dark','42514c',.66,.25),('receipt_wood','968872',.85,0),('receipt_bevel','a39579',.83,0),('receipt_cloth','556961',.86,0),('receipt_paper','dfd4b8',.90,0),('receipt_age','c2b9a2',.92,0),('receipt_green','a7bd88',.36,.06),('receipt_gold','c6a579',.55,.13),('receipt_ink','495e55',.85,0)]:m.mat(k,h,r,z)
 n='receipt_counter';x=-2.75;y=10.46
 def b(mat,pos,sz):m.box(n,mat,pos,sz)
 def ln(mat,p,q,r):m.tube(n,mat,p,q,r,12)
 b('receipt_dark',(x,y,1.041),(.901,.591,.049));b('receipt_wood',(x,y,1.074),(.916,.609,.026))
 for dx in (-.41,.41):
  for dy in (-.25,.25):
   xx=x+dx;yy=y+dy
   ln('receipt_steel',(xx,yy,.09),(xx,yy,1.05),.022);b('rubber',(xx,yy,.081),(.063,.063,.034))
   ln('receipt_dark',(xx-.031,yy,.44),(x+dx*.84,yy,.865),.008)
 for dx in (-.451,.451):b('receipt_bevel',(x+dx,y,1.083),(.021,.603,.012))
 for dy in (-.294,.294):b('receipt_bevel',(x,y+dy,1.081),(.905,.016,.018))
 for k in range(14):
  xx=x-.409+k*.061
  ln('receipt_bevel',(xx,y-.271,1.088),(xx+.033,y-.263,1.088),.0008)
 # Look at a neutral municipal form beside a separate dry envelope. No route-specific allegation is painted into it.
 printed(m,'handover_card',[('МУНИЦИПАЛЬНЫЙ ПУНКТ',43,58),('ДВА КАНАЛА  /  ВХОДЯЩИЕ',33,117)],size=(740,180))
 n='receipt_sheet';m.box(n,'receipt_age',(0,0,.002),(.267,.175,.004));top(m,n,'handover_card',0,0,.0042,.260,.169)
 for j in range(4):m.box(n,'receipt_ink',(0,-.055-j*.005,.0045),(.179-(j%2)*.034,.0008,.0006))
 n='receipt_sleeve';m.box(n,'receipt_cloth',(0,0,.003),(.235,.164,.006));m.box(n,'receipt_steel',(.092,0,.007),(.022,.035,.008));m.box(n,'receipt_gold',(-.069,.055,.008),(.038,.019,.0009))
 n='receipt_pencil';m.tube(n,'receipt_wood',(-.045,0,0),(.061,0,0),.0042,8);m.tube(n,'receipt_ink',(-.065,0,0),(-.045,0,0),.001,8,.0042);m.tube(n,'receipt_dark',(.060,0,0),(.068,0,0),.0041,8)
 n='receipt_radio';m.box(n,'receipt_dark',(0,0,.035),(.149,.104,.070));m.box(n,'rubber',(0,-.044,.039),(.144,.017,.062))
 for j in range(9):m.box(n,'receipt_steel',(-.055+j*.013,-.054,.042),(.006,.004,.028))
 m.box(n,'receipt_steel',(0,0,.071),(.118,.076,.003))
 for xx in (-.055,.052):m.tube(n,'receipt_dark',(xx,.025,.073),(xx,.025,.093),.009,14)
 m.tube(n,'rubber',(.052,.035,.064),(.058,.034,.203),.0042,10)
 m.box('receipt_radio_light','receipt_green',(0,0,0),(.013,.005,.004))
 # Additional floor detail is out of the action lane: the service cabinet, damp rag and anodized tubes.
 n='receipt_cabinet';m.box(n,'receipt_dark',(-3.65,11.31,.418),(.208,.448,.72));m.box(n,'receipt_steel',(-3.534,11.31,.408),(.018,.403,.635));m.box(n,'ink',(-3.52,11.29,.50),(.014,.113,.039))
 for i in range(9):m.box(n,'receipt_cloth',(-3.522,11.31,.160+i*.007),(.008,.286,.0027))
 m.box(n,'receipt_bevel',(-3.65,11.33,.79),(.207,.421,.028))
 for j in range(5):m.tube(n,'receipt_steel',(-3.68+.037*j,11.12,.798),(-3.598+.021*j,11.34,.802),.0032,8)
 m.emit(p)
ROOTS={
'denis':[(0,-3.15,9.91,153),(2.0,-3.04,9.91,153),(4.9,-3.02,9.96,163),(7.7,-3.04,9.91,153),(10.1,-3.09,9.88,111),(13.8,-3.12,9.89,121),(16.4,-3.04,9.96,153),(20.3,-3.02,9.98,155),(23.1,-3.14,9.95,133),(24,-3.14,9.97,135),(26.53,-3.15,10.03,112),(29.23,-3.24,10.05,125),(31.12,-3.40,10.18,163),(33.25,-3.44,10.61,-178),(35.2,-3.41,11.21,-175),(37.4,-3.37,11.67,159),(39,-3.36,11.74,143),(40.8,-3.34,11.85,135),(43.62,-3.37,11.89,131),(45.31,-3.36,11.93,112),(47.3,-3.36,11.91,116),(48.94,-3.31,11.97,144),(50.76,-3.20,12.07,155),(53,-3.12,12.15,157)],
'vera':[(0,-2.26,9.91,-142),(2.9,-2.28,9.93,-130),(5.5,-2.30,9.94,-121),(7.68,-2.34,9.99,-156),(10.2,-2.38,9.98,-166),(12.48,-2.35,9.95,-149),(15.0,-2.31,9.94,-132),(19.36,-2.29,9.95,-152),(22,-2.27,9.96,-157),(24,-2.30,10.02,-154),(26.6,-2.29,10.00,-123),(29.7,-2.19,10.00,-134),(31.45,-2.08,10.33,-175),(33.94,-2.01,10.92,-173),(35.67,-2.02,11.47,-163),(37.6,-2.15,11.86,-140),(39,-2.27,11.91,-123),(41.53,-2.36,12.05,-135),(43.68,-2.42,12.27,-128),(45.5,-2.45,12.31,-112),(47.34,-2.48,12.36,-114),(49.13,-2.48,12.37,-145),(51.4,-2.46,12.46,-174),(53,-2.46,12.49,163)]
}
GAZE={
'denis':[(0,-2.88,10.32,1.10,24),(1.6,-2.87,10.33,1.08,27),(3.3,-2.885,10.325,1.095,30),(5.4,-2.871,10.323,1.09,28),(7.2,-2.38,10.07,1.39,25),(8.9,-2.37,10.03,1.46,27),(11.55,-2.49,10.286,1.088,27),(13.64,-2.47,10.30,1.10,28),(15.09,-2.69,10.64,1.15,26),(18.45,-2.66,10.658,1.14,28),(20.8,-2.68,10.66,1.14,28),(23.3,-2.71,10.51,1.16,25),(24,-2.71,10.52,1.16,25),(25.8,-2.667,10.595,1.153,26),(29.12,-2.34,10.05,1.45,28),(31.9,-3.32,11.25,1.33,23),(34.5,-2.12,11.27,1.40,27),(36.55,-2.221,11.76,1.41,29),(39,-2.29,11.91,1.43,27),(41.4,-2.35,12.02,1.43,27),(44.2,-2.421,12.25,1.19,25),(46.7,-2.48,12.34,1.46,27),(48.6,-2.48,12.39,1.44,27),(50.45,-2.59,13.43,1.34,24),(53,-2.71,14.18,1.35,24)],
'vera':[(0,-2.878,10.34,1.10,25),(1.75,-3.02,10.00,1.53,26),(4.7,-3.015,10.042,1.52,29),(6.0,-2.99,10.02,1.47,28),(7.40,-2.484,10.291,1.086,28),(9.2,-2.49,10.285,1.086,30),(12.75,-2.49,10.29,1.09,28),(14.16,-2.665,10.651,1.15,26),(16.45,-2.665,10.655,1.15,28),(19.6,-2.66,10.66,1.148,27),(22.46,-2.669,10.645,1.144,26),(24,-2.669,10.641,1.14,26),(26.74,-2.65,10.63,1.151,28),(28.92,-3.13,10.05,1.45,24),(31.45,-2.09,11.24,1.31,23),(34.4,-3.41,10.96,1.46,26),(36.38,-3.372,11.50,1.47,27),(39,-3.36,11.74,1.46,27),(41.73,-3.34,11.85,1.47,28),(44.50,-3.364,11.91,1.40,25),(46.4,-3.37,11.94,1.50,28),(49.19,-3.23,12.06,1.44,26),(51.4,-2.73,13.58,1.36,23),(53,-2.63,14.35,1.34,23)]}
XMETR=-.045
def addhero(who):
 d=who=='denis';sign=1 if d else -1
 q=rig(ROOTS[who],[(0,8,-2*sign,0),(2.2,15,2*sign,1),(4.65,19,3*sign,0),(8.5,4,10*sign,1),(11.4,16,5*sign,-1),(15.3,9,-7*sign,0),(17.65,7,5*sign,0),(21,12,-2*sign,1),(24,9,3*sign,0),(27.5,7,6*sign,1),(30.2,12,-4*sign,0),(33.55,3,4*sign,0),(36.45,8,7*sign,1),(39,4,2*sign,0),(43.78,5,4*sign,0),(45.7,9,8*sign,-1),(48.62,3,-4*sign,0),(51.31,4,4*sign,0),(53,4,4*sign,0)],[(0,3,-1,0),(2.0,12,2*sign,1),(5.6,13,-2*sign,0),(8.3,6,1,1),(11.22,10,2*sign,0),(13.15,10,1,0),(16.6,8,0,1),(19.17,10,1,-1),(22.8,5,-2*sign,1),(26,4,1,0),(29.94,6,3*sign,0),(32,4,2*sign,-1),(37,3,1,0),(39,1,1,0),(44.2,4,1,0),(48,1,2*sign,0),(53,1,1,0)],[(0,0),(3.3,-.03),(6.7,-.018),(9.52,-.040),(12.56,-.052),(14,-.024),(19.4,-.038),(26.4,-.009),(35,-.001),(39,0),(53,0)])
 # 6 cm raised covered footpath; its visible entrance apron bridges the cut from the preceding garage.
 q['elevation']=[[0,.060],[53,.060]];bake(q,D)
 for k,f in q['feet'].items():
  q['feet'][k]=[[t,x,y,round(z+.060,5)]for t,x,y,z in f]
 return q
# All held bits remain physical and remain where released, independent of lens.
def radio_light(root=ROOT):
 # The first two exchanges are conditional; their staging is left unchanged.
 # Last two are unconditionally granted to both seats. Measure the receive
 # lamp from the exact authored entry and local decoded-voice duration, not
 # the estimated end of a read or a frame taken from one of the seats.
 scene=load(Path(root)/'story/episodes/E07.json')['scenes']['E07.S04']
 audio=load(Path(root)/'audio/catalog.json')
 keys=[[0,0],[14.54,0],[14.55,1],[22.87,1],[22.88,0],[24.49,0],[24.5,1],[31.50,1],[31.52,0]]
 for cue in sorted((c for c in scene['cues'] if c['bus']=='radio' and not c.get('when')),key=lambda c:c['atMs']):
  if cue['visibility']!='both':raise ValueError('a private cue must not change the shared physical light')
  start=cue['atMs'];end=start+audio[cue['lineId']]['durationMs']
  if start/1000<=keys[-1][0] or end>scene['durationMs']:raise ValueError('overlapping or truncated practical')
  keys.extend([[(start-1)/1000,0],[start/1000,1],[(end-1)/1000,1],[end/1000,0]])
 return keys

def master(root=ROOT):
 a={k:addhero(k)for k in ROOTS}
 p={'receipt_sheet':tr((0,-2.913,10.34,1.088),(D,-2.913,10.34,1.088)),
    'receipt_sleeve':tr((0,-2.482,10.345,1.088),(8.2,-2.482,10.345,1.088),(8.64,-2.507,10.324,1.110,2,0,-1),(9.68,-2.595,10.230,1.145,8,3,-5),(11.9,-2.598,10.236,1.137,5,0,-7),(12.94,-2.591,10.326,1.087,0,0,-7),(53,-2.591,10.326,1.087,0,0,-7)),
    'receipt_pencil':tr((0,-2.952,10.235,1.096,0,0,22),(1.81,-2.952,10.235,1.096,0,0,22),(2.24,-2.938,10.252,1.136,0,-11,48),(3.24,-2.874,10.329,1.102,0,-9,62),(4.09,-2.858,10.334,1.102,0,-9,62),(5.02,-2.841,10.328,1.102,0,-9,62),(5.9,-2.879,10.258,1.136,0,14,34),(6.4,-2.951,10.232,1.094,0,0,23),(53,-2.951,10.232,1.094,0,0,23)),
    'receipt_radio':tr((0,-2.675,10.630,1.090),(53,-2.675,10.630,1.090)),
    'receipt_radio_light':{'transform':tr((0,-2.643,10.577,1.15),(53,-2.643,10.577,1.15))['transform'],'visible':radio_light(root)}}
 for who,side,keys,grip in [
 ('denis','r',[(0,-2.995,10.114,1.128,0),(1.81,-2.926,10.240,1.116,1),(2.24,-2.916,10.268,1.155,1),(3.24,-2.860,10.356,1.124,1),(4.09,-2.844,10.360,1.124,1),(5.02,-2.826,10.351,1.124,1),(5.9,-2.851,10.280,1.153,1),(6.4,-2.926,10.245,1.115,1),(6.83,-2.96,10.198,1.13,.48),(7.43,-3.0,10.141,1.12,0),(17.55,-2.91,10.195,1.15,.42),(19.1,-2.825,10.335,1.107,.91),(20.5,-2.863,10.32,1.115,.88),(23.5,-3.0,10.09,1.11,0),(39,-3.24,11.93,1.149,0),(45.5,-3.08,12.08,1.19,.67),(47.2,-3.11,12.07,1.163,.42),(50.22,-3.09,12.25,1.16,.19),(53,-3.02,12.36,1.11,0)],[(0,.16),(1.81,.61),(6.4,.61),(7.3,.14),(19.6,.19),(23,.15),(45.51,.21),(50,.14),(53,.14)]),
 ('vera','l',[(0,-2.427,10.147,1.135,0),(7.10,-2.43,10.175,1.125,.39),(8.2,-2.504,10.320,1.115,1),(8.64,-2.529,10.30,1.137,1),(9.68,-2.617,10.213,1.173,1),(11.9,-2.62,10.22,1.164,1),(12.94,-2.614,10.307,1.114,1),(13.2,-2.53,10.252,1.134,.61),(14.03,-2.38,10.131,1.13,0),(39,-2.39,12.08,1.134,0),(45.82,-2.65,12.24,1.175,.68),(47.81,-2.67,12.25,1.171,.60),(49.54,-2.60,12.31,1.141,.28),(53,-2.60,12.64,1.12,0)],[(0,.13),(8.2,.52),(12.94,.52),(14.03,.15),(46.55,.21),(53,.13)])]:
  hand(a[who],side,rows(*keys),rows(*grip));a[who]['hands'][side]['pad']='palm_locked'
 return a,p
def lens(who,start,end):
 a=ROOTS[who];voice=GAZE[who];ks=sorted({start,end,*[p[0]for p in voice if start<p[0]<end],*[p[0]for p in a if start<p[0]<end],*[j/2 for j in range(start*2,end*2+1)]})
 out=[]
 for t in ks:
  x,y,yaw=at(a,t);tx,ty,tz,f=at(voice,t);dx=tx-x;dy=ty-y;ln=max(.02,hypot(dx,dy));z=(1.61 if who=='denis'else 1.535)+.007*sin(t*2.7)+(0 if t>29 else -.015*max(0,sin(t*.4)))
  eye=at([(0,.322),(1.2,.350),(2.6,.429),(5.5,.429),(8,.344),(9,.357),(11.9,.423),(13.50,.417),(15.78,.344),(18,.323),(49.25,.318),(53,.167)],t)[0]
  cx=x+eye*dx/ln;cy=y+eye*dy/ln
  if who=='denis':
   a0=at([(0,0),(1.6,0),(2.65,1),(4.9,1),(6.75,0),(53,0)],t)[0];cx+=.044*a0;cy+=.037*a0;z+=.033*a0
  else:
   a0=at([(0,0),(10.1,0),(11.8,1),(13.65,1),(15.1,0),(53,0)],t)[0];cx-=.098*a0;cy-=.037*a0;z+=.036*a0
  out.append([round(t-start,6),cx,cy,z,tx,ty,tz,f])
 return out
def emit(root=ROOT,attach=False,part='all'):
 root=Path(root);a,p=master(root);asset=V+'e07_receipt_review.glb';kit(root/asset);allrows=load(root/'story/episodes/E07.json')['scenes']['E07.S04']['shots'];actual={row['id']:row for row in allrows}
 u={'schema':1,'shots':{}}
 segs=[(1,2,0,24,'R1'),(5,6,24,39,None),(7,8,39,53,None)]
 if part=='front':segs=segs[:1]
 if part=='tail':segs=segs[1:]
 for i,j,st,en,branch in segs:
  for n,who in [(i,'denis'),(j,'vera')]:
   k='E07.S04.P%02d'%n;fn=V+'clips/e07_receipt_p%02d.json'%n
   assert actual[k]['visibility']==who and actual[k]['atMs']==st*1000 and actual[k]['durationMs']==(en-st)*1000
   write(root/fn,{'version':1,'clock':'shot','duration':en-st,'camera':lens(who,st,en),'actors':window(a,st,en),'props':window(p,st,en)})
   q={'set':'e07_civic_link','setup':'measured','model':V+'e07_civic_link.glb','dressing':{'model':asset},'cast':[{'role':r,'model':V+MODELS[r]+'.glb'}for r in a]}
   q.update({'variantOnly':True,'performances':{branch:{'clip':fn}}} if branch else {'clip':fn});u['shots'][k]=q
 if attach:merge(root,'E07',u,u['shots'])
 write(root/f'tools/art_units/e07_receipt_review_{part}_map.json',u)
if __name__=='__main__':
 import sys
 emit(attach='--attach'in sys.argv,part=next((x for x in ('front','tail') if '--'+x in sys.argv),'all'))
