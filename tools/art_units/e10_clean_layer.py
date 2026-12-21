"""E10.S05 normal M and selected A resolution. Physical papers do not carry
unissued case text. Final primer setup remains registered only by E10.PR.*."""
from pathlib import Path
from copy import deepcopy
from math import cos,sin,pi,hypot
from e02_street_reels import ROOT,MODELS,load,rig,rows,hand,tr,write
from e04_balance import bake
from e04_reels import at,window
from e02_carbon_insert import aff
from e09_print_set import model,top
from e06_relief_square import printed
from merge_unit import write as merge
V='assets/visual/'
D=40.5
def kit(path,ending,decorate=None):
 m=model()
 for n,col,r,me in [('scanbevel','867b68',.71,.14),('scaniron','5b6b68',.52,.38),('scanlinen','455953',.94,0),('scanwool','586d6a',.91,0),('scansheet','dfd4b8',.88,0),('scarred','b4aa8d',.87,0),('scanmark','a39268',.77,.06),('scanlight','bfcaa2',.34,.08),('pencilwood','967c5d',.77,0),('cool_glint','9aafab',.45,.16)]:
  m.mat(n,col,r,me)
 n='contest_scan_frame';x,y,z=-.17,4.282,.902
 B=lambda s,p,d:m.box(n,s,p,d)
 B('scanlinen',(x,y,z+.004),(.666,.344,.008));B('scanbevel',(x,y-.171,z+.011),(.671,.018,.02));B('scanbevel',(x,y+.171,z+.010),(.672,.016,.018))
 for xx in (x-.324,x+.324):
  B('scaniron',(xx,y,z+.012),(.021,.359,.022));B('cool_glint',(xx,y-.117,z+.025),(.008,.047,.006))
 for j in range(10):
  xx=x-.292+.061*j;B('scanmark',(xx,y-.165,z+.021),(.003,.010,.0014))
 # A physical old layer, a loose copy, and a removable sheet. Only A has the
 # additional correction layer. Inline print says no names and no case detail.
 for name,tag,label,c in [('contest_source_leaf','source_stub','ИСХОДНЫЙ ЛИСТ','scansheet'),('contest_carbon_leaf','carbon_stub','СЛОЙ КОПИИ','scarred'),('contest_verified_leaf','check_stub','СВЕРКА','scansheet')]+([('contest_correction_leaf','correct_stub','ИСПРАВЛЕНИЕ','scansheet')] if ending else []):
  m.box(name,c,(0,0,.001),(.256,.172,.003));printed(m,tag,[(label,43,73)],size=(640,148))
  top(m,name,tag,0,.041,.0029,.247,.067)
  for j in range(6):m.box(name,'scaniron',(-.015,-.017-j*.009,.0032),(.160-.010*(j%3),.0014,.0005))
  if name=='contest_correction_leaf':
   for j in range(5):m.tube(name,'scanmark',(.053+.01*j,-.057+.004*sin(j),.004),(.063+.01*j,-.057+.004*sin(j+1),.004),.0008,6)
  if name=='contest_verified_leaf':
   for j in range(3):m.box(name,'scanmark',(-.084,-.014-j*.024,.0034),(.017,.013,.0007))
 n='contest_read_radio'
 m.box(n,'scaniron',(0,0,.041),(.172,.112,.082));m.box(n,'scanwool',(0,-.045,.040),(.158,.021,.074))
 for j in range(8):m.box(n,'cool_glint',(-.055+j*.014,-.056,.045),(.006,.004,.03))
 m.tube(n,'rubber',(.055,.041,.061),(.062,.035,.224),.0047,10);m.box(n,'scanlight',(-.059,-.049,.057),(.015,.006,.003))
 n='contest_witness_pencil';m.tube(n,'pencilwood',(-.059,0,0),(.052,0,0),.0035,10);m.tube(n,'ink',(-.064,0,0),(-.058,0,0),.0011,9,.0033)
 n='contest_copy_lamp';m.box(n,'scaniron',(0,0,0),(.184,.172,.017));m.tube(n,'scaniron',(-.046,0,.003),(-.041,0,.351),.009,11)
 m.tube(n,'scanmark',(-.041,0,.351),(.048,-.042,.351),.011,12);m.tube(n,'scaniron',(.048,-.042,.35),(.057,-.084,.314),.047,15,.063)
 m.tube(n,'scanlight',(.057,-.084,.314),(.059,-.086,.310),.041,16)
 if decorate:decorate(m)
 m.emit(path)
PATH={
'denis':[(0,4.42,4.72,148),(1.2,4.27,4.37,-71),(3.1,3.39,3.86,-78),(5.2,2.24,3.53,-82),(7.63,1.0,3.47,-87),(9.82,-.24,3.52,-97),(11.85,-.85,3.72,119),(13,-.85,3.74,115),(16.0,-.81,3.75,119),(18.8,-.81,3.74,114),(22,-.82,3.73,116),(25.3,-.89,3.64,115),(28.5,-.88,3.63,110),(30.61,-.87,3.65,114),(34.6,-.84,3.62,104),(37.4,-.78,3.63,107),(40.5,-.81,3.62,109)],
'vera':[(0,5.44,4.79,-116),(1.9,5.12,4.41,-63),(4.5,4.18,4.105,-87),(6.85,3.15,3.95,-85),(9.1,2.13,3.84,-88),(11.23,1.13,3.70,-96),(12.47,.67,3.66,-131),(13,.66,3.68,-121),(16.25,.66,3.68,-117),(19.9,.68,3.67,-114),(22,.72,3.66,-118),(25.66,.82,3.60,-136),(28.5,.81,3.62,-123),(31.48,.78,3.65,-123),(34.5,.77,3.64,-119),(37.1,.75,3.67,-124),(40.5,.76,3.66,-123)],
'archivist':[(0,-.42,4.994,10),(1.86,-.38,4.92,12),(4.5,-.36,4.912,8),(7.22,-.36,4.888,10),(10.7,-.367,4.887,4),(13,-.373,4.917,5),(16.6,-.37,4.92,6),(19.4,-.35,4.878,6),(22,-.34,4.895,8),(24.5,-.34,4.91,6),(28.5,-.35,4.932,3),(30.6,-.34,4.90,7),(33.7,-.350,4.90,6),(36.62,-.321,4.884,5),(40.5,-.316,4.915,1)],
'major':[(0,4.58,5.91,21),(2.49,4.30,5.15,-41),(4.93,3.79,4.74,-81),(7.6,2.88,4.36,-88),(10.6,1.9,4.28,-80),(13,1.29,4.23,-52),(16.8,1.20,4.233,-61),(20,1.14,4.19,-66),(22,1.13,4.17,-74),(25.1,1.11,4.16,-70),(28.5,1.12,4.18,-73),(33.9,1.10,4.18,-75),(38.17,1.12,4.19,-72),(40.5,1.14,4.18,-70)]
}
CARBON=[(0,-.338,4.300,.918,0,0,4),(3.65,-.338,4.30,.918,0,0,4),(4.41,-.347,4.389,.973,14,2,9),(5.70,-.256,4.469,1.067,29,-1,15),(6.72,-.245,4.490,1.082,33,2,16),(7.68,-.29,4.501,1.034,24,0,13),(8.45,-.444,4.485,.922,2,0,7),(9.05,-.444,4.471,.917,0,0,6),(40.5,-.444,4.471,.917,0,0,6)]
CORR=[(0,-.405,4.496,.920,0,0,-13),(28.80,-.405,4.496,.920,0,0,-13),(29.98,-.39,4.492,.965,13,1,-11),(31.77,-.32,4.447,1.058,22,1,-8),(33.40,-.215,4.368,1.009,14,-3,-5),(34.43,-.205,4.291,.921,0,0,-5),(40.5,-.205,4.291,.921,0,0,-5)]
CHECK=[(0,.110,4.425,.922,0,0,13),(34.28,.110,4.425,.922,0,0,13),(35.91,.094,4.415,1.024,14,-3,10),(37.32,.061,4.332,.996,10,1,7),(38.26,.051,4.290,.921,0,0,8),(40.5,.051,4.290,.921,0,0,8)]
def carry_in(past,k):
 prev=past.get('actors',{}).get(k,{})
 # Public establishing cut, not a continuous camera move out of the family booth.
 # Never snap the archivist's Y to a table while inheriting a far side-room X or hand.
 root=prev.get('root')
 if k=='archivist' and root and hypot(root[-1][1]-PATH[k][0][1],root[-1][2]-4.759)>.28:return {}
 return prev
def actors(past):
 a={}
 for idx,(k,route0) in enumerate(PATH.items()):
  sign=(-1)**idx;prev=carry_in(past,k)
  def keep(field,seq):
   return [(0,*prev[field][-1][1:]),*seq[1:]] if prev.get(field)else seq
  route=keep('root',route0)
  if k=='archivist':route=[(t,x,4.759+.025*sin(t*.4),yaw)for t,x,y,yaw in route]
  q=rig(route,keep('neck',[(0,7,5*sign,0),(2.7,5,8*sign,0),(5.34,13,-4*sign,1),(8.77,9,4*sign,0),(12.48,12,-5*sign,-1),(15.42,7,4*sign,0),(19.61,11,-4*sign,1),(22.58,7,-5*sign,0),(25.01,4,8*sign,0),(28.5,6,6*sign,0),(31.66,11,4*sign,-1),(35.55,13,-5*sign,0),(38.31,7,4*sign,1),(40.5,6,3*sign,0)]),
   keep('spine',[(0,3,-1,0),(3.34,8,2*sign,0),(6,13,3*sign,0),(9.1,10,2,1),(13.5,7,1,0),(18.4,8,-2,0),(23.73,4,3*sign,1),(28.5,3,-2*sign,0),(31.50,13 if k=='archivist'else 5,0,0),(34.52,17 if k=='archivist'else 6,1,0),(37.73,15 if k=='archivist'else 7,1,1),(40.5,4,1,0)]),keep('drop',[(0,0),(3.1,-.035),(6,-.068 if k=='archivist'else -.032),(9,-.089 if k=='archivist'else -.028),(12,-.033),(17,-.017),(22.5,-.027),(28.5,-.018),(32.4,-.099 if k=='archivist'else -.024),(34.38,-.146 if k=='archivist'else -.03),(36.85,-.129 if k=='archivist'else -.026),(38.91,-.129 if k=='archivist'else -.019),(40.5,-.015)]))
  costume=past.get('actors',{}).get(k,{}).get('costume')
  if costume:q['costume']=costume
  bake(q,D,{s:tuple(v[-1][1:]) for s,v in prev['feet'].items()}if prev.get('feet')else None);a[k]=q
  if k=='archivist':q['feet']={side:[[0,-.52 if side=='r'else -.274,4.74 if side=='r'else 4.775,.074],[D,-.52 if side=='r'else -.274,4.74 if side=='r'else 4.775,.074]]for side in ('r','l')}
  for side,h in prev.get('hands',{}).items():
   hand(q,side,[[0,*h['keys'][-1][1:]],[.76,*h['keys'][-1][1:4],.63],[2.5,*h['keys'][-1][1:4],0],[D,*h['keys'][-1][1:4],0]],[[0,h['grip'][-1][1]],[2.5,.15],[D,.15]])
   q['hands'][side]['pad']=h.get('pad','palm_locked')
 o=a['archivist'];prior=carry_in(past,'archivist')
 def choose(side,sequence,grip):
  h=prior.get('hands',{}).get(side);hh=rows(*sequence);gs=rows(*grip)
  if h:hh[0]=[0,*h['keys'][-1][1:]];gs[0]=[0,*h['grip'][-1][1:]]
  hand(o,side,hh,gs);o['hands'][side]['pad']='palm_locked'
 def touch(track,start,end,offset):
  marks=sorted({start,end,*[x[0]for x in track if start<x[0]<end],*[i/12 for i in range(int(start*12)+1,int(end*12)+1)if start<i/12<end]})
  return [[round(t,6),*[round(j,6)for j in aff(at(track,t),offset)],1]for t in marks]
 choose('r',[(0,-.54,4.718,1.032,0),(2.72,-.508,4.659,1.036,.33),(3.5,-.447,4.352,.966,.81),*touch(CARBON,3.65,8.85,(-.085,.057,.024)),(9.26,-.517,4.50,.967,.68),(10.3,-.536,4.60,1.03,.31),(12.0,-.53,4.75,1.043,0),(22.7,-.54,4.667,1.031,.22),(28.5,-.551,4.712,1.035,0),(28.79,-.500,4.544,.951,.74),*touch(CORR,28.8,34.59,(-.085,.054,.023)),(34.85,-.446,4.445,.954,.56),(35.19,-.479,4.534,1.019,.31),(36.66,-.49,4.687,1.041,.17),(40.5,-.492,4.733,1.032,0)],[(0,.14),(3.65,.52),(8.85,.49),(10.4,.15),(28.5,.14),(28.8,.51),(34.6,.47),(36.2,.15),(40.5,.13)])
 choose('l',[(0,-.231,4.749,1.028,0),(4,-.29,4.658,1.054,.23),(6.1,-.194,4.609,1.132,.43),(8.2,-.218,4.653,1.070,.24),(13,-.226,4.739,1.04,0),(19.5,-.164,4.722,1.132,.37),(22.41,-.216,4.743,1.04,0),(28.5,-.229,4.713,1.031,0),(34.05,-.069,4.558,1.017,.61),*touch(CHECK,34.31,38.52,(-.086,.058,.022)),(38.91,-.088,4.472,.978,.61),(39.45,-.123,4.550,1.019,.35),(40.5,-.19,4.710,1.022,0)],[(0,.13),(5,.21),(12,.15),(34.31,.49),(38.52,.49),(40.5,.13)])
 return a
CAM={
1:[(0,-1.51,3.13,1.49,-.41,4.9,1.42,45),(1.99,-1.41,3.43,1.57,-.41,4.89,1.43,47),(3.82,-.93,3.68,1.40,-.34,4.328,.969,43),(5.59,-.84,3.84,1.44,-.264,4.456,1.027,41),(7.16,-.860,3.93,1.43,-.25,4.480,1.045,43),(8.99,-.92,4.091,1.43,-.439,4.464,.923,43),(11.09,-1.12,4.16,1.57,-.382,4.91,1.433,45),(13,-1.10,4.14,1.55,-.33,4.91,1.44,45)],
2:[(0,1.34,3.18,1.49,-.32,4.93,1.39,43),(1.86,1.12,3.37,1.53,-.42,4.91,1.43,45),(3.92,.96,3.62,1.42,-.33,4.315,.949,43),(5.68,.64,3.85,1.43,-.259,4.465,1.06,40),(7.5,.54,3.92,1.47,-.28,4.47,1.02,41),(9.09,.41,3.81,1.41,-.253,4.286,.948,44),(11.68,.72,3.91,1.56,-.39,4.89,1.40,43),(13,.72,3.88,1.52,-.31,4.87,1.39,41)],
3:[(0,-1.10,4.14,1.55,-.33,4.91,1.44,45),(1.42,-.97,4.06,1.42,.163,4.234,1.02,45),(3.66,-.85,4.06,1.32,.188,4.234,.958,42),(5.45,-.88,4.11,1.42,-.023,4.230,.941,43),(7.6,-.97,4.12,1.46,-.239,4.274,.936,43),(8.30,-.97,4.12,1.46,-.239,4.274,.936,42),(9,-1.11,4.03,1.55,.97,4.13,1.52,45)],
4:[(0,.72,3.88,1.52,-.31,4.87,1.39,41),(1.69,.67,3.82,1.41,.148,4.248,.976,43),(4.66,.62,3.85,1.41,.021,4.26,.956,43),(6.2,.62,3.8,1.42,.108,4.416,.944,40),(7.81,.59,3.84,1.47,.112,4.421,.943,42),(9,.65,3.89,1.55,1.12,4.164,1.517,43)],
7:[(0,-1.11,4.03,1.55,.97,4.13,1.52,45),(1.7,-.83,4.02,1.55,1.12,4.16,1.51,45),(4.06,-.66,4.05,1.57,1.118,4.20,1.52,43),(5.38,-.72,4.035,1.47,-.238,4.268,.926,42),(6.5,-.68,4.068,1.45,-.188,4.278,.923,40)],
8:[(0,.65,3.89,1.55,1.12,4.164,1.517,43),(2.2,.51,3.78,1.55,1.13,4.16,1.515,44),(4.29,.50,3.84,1.55,1.13,4.17,1.508,45),(6.5,.51,3.86,1.43,-.205,4.27,.932,41)],
61:[(0,-.68,4.068,1.45,-.188,4.278,.923,40),(1.17,-.72,4.095,1.44,-.397,4.493,.949,41),(3.47,-.67,4.077,1.44,-.293,4.413,1.042,42),(5.51,-.71,4.025,1.43,-.226,4.292,.931,44),(7.94,-.66,4.0,1.45,.09,4.392,1.014,44),(10.09,-.65,4.02,1.44,-.052,4.281,.927,44),(12,-.810,4.105,1.37,-.160,4.260,.932,40)],
62:[(0,.51,3.86,1.43,-.205,4.27,.932,41),(1.67,.53,3.88,1.44,-.365,4.479,.974,43),(3.42,.55,3.917,1.48,-.265,4.42,1.049,44),(5.7,.53,3.94,1.49,-.218,4.303,.93,43),(7.48,.47,3.83,1.41,.103,4.403,1.034,44),(9.92,.47,3.83,1.44,.056,4.316,.960,44),(12,.502,3.774,1.40,-.164,4.24,.934,40)]
}
SPECS=[('S05',1,0,13,None),('S05',2,0,13,None),('S05',3,13,22,'M'),('S05',4,13,22,'M'),('S05',7,22,28.5,None),('S05',8,22,28.5,None),('S06A',1,28.5,40.5,'A'),('S06A',2,28.5,40.5,'A')]
def emit(root=ROOT,attach=False):
 root=Path(root);published=load(root/'art/units/E10.json')['shots']if (root/'art/units/E10.json').is_file()else {}
 u={'schema':1,'shots':{}};story=load(root/'story/episodes/E10.json')['scenes'];geo={'S05':V+'e10_clean_layer.glb','S06A':V+'e10_clean_layer_a.glb'}
 for k,path in geo.items():kit(root/path,k=='S06A')
 for s,n,b,e,var in SPECS:
  sid=f'E10.{s}.P{n:02}';truth=next(q for q in story['E10.'+s]['shots']if q['id']==sid);assert truth.get('variant')==var and truth['durationMs']==(e-b)*1000
  seat=truth['visibility'];pkey='E10.S04.P'+('05'if seat=='denis'else '06')
  past=load(root/published[pkey]['clip'])if pkey in published else {}
  a=actors(past);p={
   'contest_source_leaf':tr((0,-.355,4.297,.913),(D,-.355,4.297,.913)),
   'contest_carbon_leaf':tr(*CARBON),'contest_verified_leaf':tr(*CHECK),
   'contest_read_radio':tr((0,.281,4.245,.913),(D,.281,4.245,.913)),
   'contest_witness_pencil':tr((0,-.041,4.385,.924,0,0,23),(D,-.041,4.385,.924,0,0,23)),
   'contest_copy_lamp':tr((0,.27,4.542,.906),(D,.27,4.542,.906))
  }
  if s=='S06A':p['contest_correction_leaf']=tr(*CORR)
  cam=rows(*CAM[n+60 if s=='S06A'else n])
  # A deliberate public-room cut, not movement from the family call through furniture.
  # The incoming physical actors retain their real stance if already published.
  fn=V+f'clips/e10_clean_{s.lower()}p{n:02}.json'
  write(root/fn,{'version':1,'clock':'shot','duration':e-b,'camera':cam,'actors':window(a,b,e),'props':window(p,b,e)})
  # The host, not the clip, decides who can be physically seen. The archivist
  # handles the selected document while live-reassignment is entirely canonical.
  z=dict(set='contest_hall',setup='measured',model=V+'e10_competition_hall.glb',dressing={'model':geo[s]},cast=[{'role':q,'model':V+MODELS[q]+'.glb',**({'when':{'not':{'eq':['state.'+q,'dead']}}}if q in ('denis','vera','major')else {})}for q in a])
  z.update({'variantOnly':True,'performances':{var:{'clip':fn}}}if var else {'clip':fn})
  u['shots'][sid]=z
 write(root/'tools/art_units/e10_clean_layer_map.json',u)
 if attach:merge(root,'E10',u,u['shots'],replace=True)
if __name__=='__main__':
 import sys
 emit(attach='--attach'in sys.argv)
