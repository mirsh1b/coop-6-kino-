"""Existing E05.S03 R2/R3, two independent 17-second views each.
No changes to R1, dialogue, scene conditions, audio, printed ink, or the common sequel.
Both branch inserts are put back behind the same closed drawer before the join."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from e02_street_reels import ROOT,load,write,rows
from e04_reels import at
from e02_carbon_insert import aff
from e09_print_set import model
from e05_witness_set import public,cat_glb,DOCK,DRAW,WET,PEN
from e05_witness_perform import anchor,from_last,stillprops,palm,obj,loc,CAM
from merge_unit import write as merge
V='assets/visual/'
D=17
def layers(path,v,who,root):
 w=model()
 public(w)
 # The public bench/drawer and receiver are identical to the already staged
 # path. Do not copy the witness's written/dusted sheets or personal inscriptions.
 for n in list(w.mesh):
  if n.startswith('witness_ink_')or n=='witness_original':del w.mesh[n]
 for n,col,r,me in [('act_wool','65776e',.86,0),('act_nickel','8e9990',.41,.63),('act_spring','66716a',.48,.61),('act_bone','d2c3a3',.91,0),('act_edge','a49a7f',.89,0),('act_fibre','c4b898',.89,0),('act_glint','a9b5a3',.66,.08),('act_rust','ab8f68',.62,.28),('act_lock','4e605a',.67,.13)]:w.mat(n,col,r,me)
 if v=='R2':
  n='act_cover';b=lambda m,p,s:w.box(n,m,p,s)
  b('act_wool',(0,0,.002),(.251,.171,.010));b('act_bone',(0,-.006,.010),(.226,.150,.008))
  for x in (-.116,.116):b('act_edge',(x,-.008,.013),(.003,.149,.003))
  for y in (.072,.079):b('act_lock',(0,y,.006),(.247,.005,.009))
  for i in range(13):
   x=-.100+.016*i
   w.tube(n,'act_fibre',(x,-.077,.010),(x+.006,-.077,.012),.0008,6)
  # Matched mounting points, a joint mouth, and rounded lip. No new line or seal text.
  n='act_clasp';w.box(n,'act_nickel',(0,-.026,.007),(.143,.054,.013))
  for x in (-.055,.055):
   w.tube(n,'act_spring',(x,0,.008),(x,-.049,.011),.005,11)
   w.tube(n,'act_spring',(x-.011,0,.004),(x+.011,0,.004),.006,11)
  w.tube(n,'act_spring',(-.066,-.052,.008),(.066,-.052,.008),.006,14)
  # Both backplates retain the same blank face, different real light-facing surfaces.
  if who=='denis':
   for i in range(4):w.box('act_cover','act_glint',(.043+i*.015,-.032,.015),(.003,.023,.002))
  else:
   for i in range(5):w.box('act_clasp','act_rust',(-.031+.015*i,-.053,.008),(.007,.0012,.004))
 else:
  for i,n in enumerate(('copy_leaf_l','copy_leaf_r')):
   w.box(n,'act_bone',(0,0,.002),(.171,.120,.004))
   for q in range(3):
    off=(q-1)*.0015;w.box(n,'act_fibre',(0,-.058+off,.0028+q*.0006),(.165,.001,.0008))
   # Real asymmetric folded corners permit an untextured timing comparison;
   # these are geometry, not an alteration to any ink or approved text layer.
   dx=(-1 if i==0 else 1);p=(dx*.065,.055,.004);q=(dx*.084,.038,.004);r=(dx*.084,.057,.015)
   w.mesh[n]['act_edge'].face([p,q,r])
   if (who=='denis')==(i==0):
    w.tube(n,'act_glint',(-.052,-.057,.0035),(.046,-.057,.0035),.0014,7)
  n='copy_spacer';w.box(n,'act_lock',(0,0,.002),(.235,.146,.006))
  for x in (-.116,.116):w.tube(n,'act_nickel',(x,-.069,.003),(x,.069,.003),.003,10)
 with TemporaryDirectory()as d:
  q=Path(d)/'layer.glb';w.emit(q)
  path.write_bytes(cat_glb((root/(V+'e05_ledger_end_neutral.glb')).read_bytes(),q.read_bytes()))
def trk(*coords):return [(t,*loc(pt,theta if theta else (0,0,0)))for t,pt,*r in coords for theta in [r[0]if r else None]]
def close(p,until):
 # Switch only once the item is entirely inside the now closed outer drawer.
 p['visible']=[[0,1],[until,1],[until+.001,0],[D,0]]
 return p
def contact(poly,st,en,offset):
 ts=sorted({st,en,*[z[0]for z in poly if st<z[0]<en],*[i/15 for i in range(256)if st<i/15<en]})
 return [[round(t,6),*[round(j,6)for j in aff(at(poly,t),offset)],1]for t in ts]
DR={
'R2':trk((0,DRAW),(2.62,DRAW),(3.29,(2.630,1.135,.781)),(4.05,(2.630,1.068,.781)),(13.91,(2.630,1.068,.781)),(14.55,(2.630,1.147,.781)),(15.10,DRAW),(17,DRAW)),
'R3':trk((0,DRAW),(2.70,DRAW),(3.52,(2.630,1.100,.781)),(4.06,(2.630,1.060,.781)),(13.96,(2.630,1.060,.781)),(14.55,(2.630,1.146,.781)),(15.10,DRAW),(17,DRAW))}
R2=trk((0,(2.63,1.224,.793)),(2.62,(2.63,1.224,.793)),(3.29,(2.63,1.139,.793)),(4.05,(2.63,1.072,.793)),(4.38,(2.63,1.073,.798)),(5.04,(2.626,1.046,.875),(12,-1,0)),(5.83,(2.624,1.095,.985),(19,-4,-1)),(6.76,(2.634,1.239,.984),(10,-1,2)),(7.43,(2.643,1.257,.943),(0,0,3)),(11.25,(2.643,1.257,.943),(0,0,3)),(11.82,(2.648,1.218,.990),(10,2,1)),(12.37,(2.626,1.098,.922),(17,-1,0)),(13.42,(2.630,1.050,.817),(4,0,0)),(13.90,(2.63,1.072,.793)),(14.55,(2.63,1.151,.793)),(15.10,(2.63,1.224,.793)),(17,(2.63,1.224,.793)))
R3SP=trk((0,(2.63,1.226,.793)),(2.70,(2.63,1.226,.793)),(3.52,(2.63,1.106,.793)),(4.06,(2.63,1.066,.793)),(13.96,(2.63,1.066,.793)),(14.55,(2.63,1.152,.793)),(15.1,(2.63,1.226,.793)),(17,(2.63,1.226,.793)))
def folio(i):
 a=-1 if i==0 else 1;z=.800+i*.006;shift=.006*i
 return trk((0,(2.63+shift,1.226,z)),(2.70,(2.63+shift,1.226,z)),(3.52,(2.63+shift,1.106,z)),(4.06,(2.63+shift,1.066,z)),(4.37+i*.21,(2.631+shift,1.071,z+.006)),(5.15+i*.39,(2.64+a*.028,1.012,.886),(16,2*a,2*a)),(6.01+i*.34,(2.64+a*.067,1.103,.994),(24,7*a,6*a)),(7.23+i*.41,(2.644+a*.119,1.244,.944),(2,0,5*a)),(9.48+i*.29,(2.646+a*.122,1.252,.942),(0,0,3*a)),(10.21+i*.25,(2.643+a*.107,1.234,.970),(9,2*a,4*a)),(11.31+i*.25,(2.644+a*.070,1.132,1.000),(23,3*a,2*a)),(12.34+i*.29,(2.636+a*.028,1.033,.880),(18,1*a,2*a)),(13.63+i*.16,(2.63+shift,1.066,z)),(13.96,(2.63+shift,1.066,z)),(14.55,(2.63+shift,1.152,z)),(15.10,(2.63+shift,1.226,z)),(17,(2.63+shift,1.226,z)))
def latch():
 # Child in an independent object track but parented algebraically to the rigid cover.
 # A hinged fold rotates in place at the unchanged pin through the open state.
 local0=(0,.073,.017);ts=sorted({q[0]for q in R2}|{t/8 for t in range(137)})
 l=[]
 for t in ts:
  raw=at(R2,t);p=aff(raw,local0);hinge=at([(0,0),(7.81,0),(8.33,46),(8.88,61),(10.35,61),(10.9,0),(D,0)],t)[0]
  l.append((round(t,6),*p,raw[3]-hinge,*raw[4:6]))
 return l
def joins(a,ref0,ref1):
 # Exact sampled endpoint equals the already shipped follow-up in both media lenses.
 # No changes to the common clip or outgoing world. Preserve existing components.
 for r,k in a.items():
  b=ref1['actors'][r];o=ref0['actors'][r]
  for fld in ('root','neck','spine','drop'):
   if fld in o:k[fld][0]=[0,*o[fld][-1][1:]]
   if fld in b:k[fld][-1]=[D,*b[fld][0][1:]]
  for s in ('l','r'):
   k['feet'][s][0]=[0,*o['feet'][s][-1][1:]];k['feet'][s][-1]=[D,*b['feet'][s][0][1:]]
  for s,h in b.get('hands',{}).items():
   assert s in k['hands']
   for p in ('keys','grip'):k['hands'][s][p][-1]=[D,*h[p][0][1:]]
 return a
def motion(v,previous,r1,then):
 draw=DR[v]
 # Keep the established walking marks and metric last stance, but the
 # archivist's head/torso/hand timing follows the actual branch prop below.
 a=deepcopy(r1['actors']);q=a['archivist'];o=previous['actors']['archivist']
 if v=='R2':
  q['spine']=rows((0,*anchor(o,'spine',3)),(2.20,11,0,1),(3.1,22,-2,1),(4.2,24,1,1),(5.4,17,-2,0),(6.72,16,-1,0),(7.7,12,2,1),(9.42,8,-3,1),(11.86,10,2,-1),(13.28,14,-1,1),(14.6,17,0,0),(15.75,7,0,0),(D,*then['actors']['archivist']['spine'][0][1:]))
  q['neck']=rows((0,*anchor(o,'neck',3)),(1.7,14,3,-1),(3.57,25,-4,1),(5.2,22,-3,0),(6.7,16,6,-1),(8.22,15,-1,1),(9.65,13,4,0),(11.90,17,-4,1),(13.7,18,0,1),(15.5,12,4,1),(D,*then['actors']['archivist']['neck'][0][1:]))
  pA=[(.72,1.97,1.56,1.04,.22),(1.6,2.44,1.13,1.02,.36),(2.33,2.65,1.054,.899,.75),*contact(draw,2.64,4.14,(.024,-.151,.061)),(4.62,2.754,.954,.911,.48),(5.72,2.809,1.045,1.034,.61),(7.47,2.762,1.098,.990,.69),*contact(latch(),7.81,10.94,(.031,-.052,.014)),(11.31,2.757,1.130,.99,.6),(12.47,2.685,.968,.915,.64),(13.53,2.65,.939,.895,.86),*contact(draw,13.93,15.10,(.024,-.149,.061)),(15.48,2.718,.949,.979,.42),(D,2.83,.93,1.01,0)]
  pB=[(.74,1.75,1.594,1.02,.17),(1.8,2.19,1.059,1.028,.24),(3.13,2.46,.914,.912,.44),*contact(R2,4.38,8.02,(-.084,-.057,.021)),(8.6,2.54,1.168,.950,.51),(10.43,2.55,1.170,.966,.69),*contact(R2,11.23,13.90,(-.084,-.057,.021)),(14.41,2.477,.944,.919,.41),(15.3,2.47,.973,1.023,.21),(D,2.48,.93,1.01,0)]
  gpA=[(2.64,.57),(4.14,.57),(4.62,.25),(7.81,.47),(10.94,.45),(12.8,.22),(13.93,.55),(15.10,.55),(15.75,.16),(D,.13)]
  gpB=[(3.2,.25),(4.38,.49),(8.02,.48),(8.8,.21),(11.23,.48),(13.9,.45),(14.43,.22),(D,.13)]
 else:
  q['spine']=rows((0,*anchor(o,'spine',3)),(2.51,13,1,1),(3.21,19,-2,1),(4.71,23,1,-1),(6.01,15,-3,0),(7.8,12,3,1),(9.45,15,-2,1),(11.32,12,3,0),(12.67,14,-3,1),(14.3,20,1,-1),(15.69,8,2,1),(D,*then['actors']['archivist']['spine'][0][1:]))
  q['neck']=rows((0,*anchor(o,'neck',3)),(1.7,11,1,0),(3.5,25,-3,0),(5.42,22,3,1),(6.97,14,-7,0),(8.45,17,9,0),(9.66,15,-9,1),(11.5,15,5,0),(13.3,17,-1,0),(15.4,10,5,0),(D,*then['actors']['archivist']['neck'][0][1:]))
  pA=[(.69,1.95,1.58,1.048,.25),(1.7,2.45,1.11,1.024,.36),(2.36,2.65,1.057,.901,.76),*contact(draw,2.72,4.14,(.024,-.149,.061)),(4.33,2.70,.994,.865,.62),*contact(folio(1),4.63,8.28,(.055,-.044,.015)),(8.83,2.816,1.138,.992,.63),*contact(folio(1),9.67,13.79,(.054,-.044,.015)),(13.86,2.70,.925,.89,.58),*contact(draw,13.99,15.10,(.024,-.149,.061)),(15.55,2.75,.958,1.02,.4),(D,2.83,.93,1.01,0)]
  pB=[(.79,1.76,1.56,1.014,.21),(1.74,2.17,.944,1.02,.25),(3.02,2.45,.943,.880,.48),*contact(folio(0),4.37,7.63,(-.056,-.045,.014)),(8.30,2.46,1.133,.996,.61),(9.01,2.45,1.15,.992,.62),*contact(folio(0),9.48,13.66,(-.055,-.045,.015)),(14.16,2.48,.955,.903,.46),(15.46,2.48,.952,1.012,.31),(D,2.48,.93,1.01,0)]
  gpA=[(2.72,.56),(4.14,.56),(4.63,.43),(8.28,.43),(8.85,.22),(9.67,.48),(13.79,.45),(14.0,.56),(15.1,.56),(15.84,.17),(D,.13)]
  gpB=[(4.37,.43),(7.63,.43),(8.0,.21),(9.48,.45),(13.66,.45),(14.83,.23),(D,.13)]
 q['drop']=rows((0,*anchor(o,'drop',1)),(2.4,-.14),(3.36,-.291),(4.38,-.268),(5.4,-.16),(6.45,-.087),(8.05,-.080),(9.5,-.076),(10.75,-.10),(12.22,-.134),(13.50,-.161),(14.67,-.171),(15.53,-.075),(D,*then['actors']['archivist']['drop'][0][1:]))
 palm(q,o,'r',(1.83,1.88,.96),pA,gpA);palm(q,o,'l',(1.47,1.91,.982),pB,gpB)
 a=joins(a,previous,then)
 p={n:x for n,x in stillprops(previous['props']).items() if not n.startswith('witness_')}
 p.update(witness_bench={'visible':[[0,1]]},witness_drawer=obj(draw),witness_pen=obj([(0,*loc((2.824,1.109,.941),(0,53,4)))]),witness_wet=obj([(0,*loc(WET))]),witness_radio=obj([(0,*loc(DOCK)),(17,*loc(DOCK))]))
 if v=='R2':p.update(act_cover=close(obj(R2),15.105),act_clasp=close(obj(latch()),15.105))
 else:p.update(copy_spacer=close(obj(R3SP),15.105),copy_leaf_l=close(obj(folio(0)),15.105),copy_leaf_r=close(obj(folio(1)),15.105))
 return a,p
LATE={
3:[(3.30,3.090,.906,1.167,2.641,1.066,.842,43),(4.7,3.14,.919,1.29,2.636,1.067,.85,42),(6.40,3.17,1.039,1.43,2.646,1.163,.976,43),(8.32,2.540,1.580,1.646,2.652,1.309,.982,44),(9.24,2.421,1.550,1.608,2.648,1.305,.983,44),(10.76,2.561,1.563,1.508,2.65,1.301,.970,43),(12.69,3.123,1.032,1.515,2.647,1.050,.870,43),(14.9,3.08,.933,1.336,2.653,1.066,.865,48),(15.82,3.293,.976,1.39,3.164,1.28,1.063,45),(17,3.32,1.26,1.49,2.65,.89,1.52,46)],
4:[(3.32,2.068,.752,1.034,2.631,1.041,.846,39),(4.7,2.135,.802,1.176,2.630,1.081,.888,39),(6.53,2.259,1.038,1.475,2.651,1.189,.973,41),(8.48,2.868,1.516,1.598,2.668,1.301,.974,43),(9.34,2.887,1.51,1.604,2.636,1.31,.983,42),(10.82,2.804,1.712,1.495,2.64,1.313,.973,44),(12.63,2.337,.943,1.358,2.636,1.087,.861,42),(14.6,2.343,.985,1.279,2.631,1.095,.860,42),(15.77,2.936,1.737,1.409,3.138,1.29,1.034,42),(17,2.93,1.99,1.49,3.43,1.51,1.51,40)],
5:[(3.31,3.12,.921,1.21,2.647,1.065,.848,45),(4.6,3.145,.964,1.289,2.629,1.034,.87,42),(6.46,3.07,1.20,1.63,2.616,1.176,.987,43),(8.18,3.121,1.185,1.489,2.619,1.235,.950,44),(9.26,3.146,1.262,1.516,2.619,1.256,.951,42),(10.49,3.179,1.256,1.551,2.636,1.201,.973,41),(11.29,3.137,1.161,1.495,2.746,1.233,.97,44),(12.21,3.137,1.025,1.524,2.637,1.117,.895,44),(14.63,3.119,1.011,1.445,2.652,1.060,.865,47),(15.71,3.285,.934,1.38,3.144,1.266,1.064,44),(17,3.32,1.26,1.49,2.65,.89,1.52,46)],
6:[(3.41,2.091,.741,1.137,2.602,1.041,.856,42),(4.64,2.139,.801,1.189,2.632,1.029,.882,42),(6.92,2.74,1.62,1.19,2.644,1.181,.997,42),(8.83,2.749,1.745,1.53,2.724,1.251,.949,43),(9.63,2.86,1.65,1.60,2.730,1.252,.949,44),(10.91,2.763,1.671,1.499,2.675,1.211,.97,44),(12.48,2.352,.935,1.368,2.652,1.106,.897,42),(14.50,2.351,1.005,1.322,2.633,1.097,.856,43),(15.76,2.886,1.719,1.42,3.129,1.274,1.053,44),(17,2.93,1.99,1.49,3.43,1.51,1.51,40)]
}
def emit(root=ROOT,attach=False):
 root=Path(root);cat=load(root/'art/units/E05.json')['shots'];r1=load(root/(V+'clips/e05_witness_p01_r1.json'))
 prev=load(root/(V+'clips/e05_ledger_end_neutral_21.json'));after=load(root/(V+'clips/e05_review_p07.json'));u={'schema':1,'shots':{}}
 spec={q['id']:q for q in load(root/'story/episodes/E05.json')['scenes']['E05.S03']['shots']}
 for i,who,v in [(3,'denis','R2'),(4,'vera','R2'),(5,'denis','R3'),(6,'vera','R3')]:
  key=f'E05.S03.P{i:02}';truth=spec[key];assert (truth['visibility'],truth['atMs'],truth['durationMs'],truth['variant'])==(who,0,17000,v)
  a,p=motion(v,prev,r1,after);d=V+f'e05_{v.lower()}_{who[0]}.glb';layers(root/d,v,who,root);fn=V+f'clips/e05_archive_p{i:02}_{v.lower()}.json'
  write(root/fn,{'version':1,'clock':'shot','duration':D,'camera':rows(*[q for q in CAM[who]if q[0]<3],*LATE[i]),'actors':a,'props':p})
  u['shots'][key]={**{k:deepcopy(cat['E05.S03.P01'][k])for k in ('set','setup','model','cast')},'variantOnly':True,'performances':{v:{'clip':fn}},'dressing':{'model':d}}
 write(root/'tools/art_units/e05_archive_variants_map.json',u)
 if attach:merge(root,'E05',u,u['shots'])
if __name__=='__main__':
 import sys
 emit(attach='--attach'in sys.argv)
