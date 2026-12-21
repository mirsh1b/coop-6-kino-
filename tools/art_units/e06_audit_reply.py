"""E06.S05 0–15s: two private offices, original score unchanged.
S04 already authored the first frame; inherit its exact visible rig, set and authorized cue image."""
from pathlib import Path
from copy import deepcopy
from e02_street_reels import ROOT,load,rig,rows,hand,write
from e04_balance import bake
from merge_unit import write as merge
V='assets/visual/'
D=15
CAMS={
1:[(.15,-.085,-.247,1.55,-.092,.024,.809,25),(.38,-.120,-.245,1.56,-.092,.024,.835,25),(1.4,.51,-.20,1.53,.022,-.47,1.45,39),(2.65,.63,-.007,1.52,.012,-.48,1.57,42),(4.36,.62,.019,1.53,.013,-.47,1.59,43),(6.09,.60,.024,1.53,.012,-.46,1.58,43),(7.7,.58,-.38,1.52,-.083,.49,1.35,40),(9.40,.64,.06,1.54,-.13,1.06,1.44,47),(10.7,.57,.10,1.53,-.154,1.068,1.441,51),(12.48,.52,.103,1.54,-.162,1.074,1.44,51),(14.03,.60,.03,1.53,-.05,-.28,1.31,38),(15,.60,-.04,1.47,-.17,-.55,1.23,42)],
2:[(.42,.02,-.31,1.5,-.078,.031,.798,25),(1.3,-.48,-.30,1.51,.012,-.463,1.45,36),(2.57,-.62,-.13,1.50,.01,-.463,1.44,41),(4.14,-.63,-.033,1.51,-.015,-.475,1.46,46),(6.37,-.59,.015,1.53,-.006,-.475,1.47,43),(8.2,-.53,-.36,1.48,.23,.366,.971,36),(9.67,-.23,-.33,1.43,.347,.402,.957,36),(10.65,-.13,-.34,1.43,.350,.403,.951,42),(12.63,-.13,-.36,1.461,.355,.403,.960,42),(13.48,-.41,-.35,1.50,.14,-.16,1.22,38),(15,-.57,-.18,1.46,.21,-.57,1.29,43)]}
def score(prior,seat):
 a={};old=prior['actors'];o=old[seat];d=seat=='denis';sign=1 if d else -1
 anchor=lambda track:tuple(track[-1][1:])
 z=lambda name:(0,*anchor(o[name])) if o.get(name) else (0,0,0,0)
 # Keep two editable pads: the hand comes off the fixed pen; the actor never passes through the desk.
 move=[(0,*anchor(o['root'])),(2.81,.006,-.505,176-sign*4),(5.4,.012,-.517,176-sign*3),(8.00,.002,-.514,177-sign*3),(10.32,-.005,-.51,179),(12.72,-.021*sign,-.514,177),(13.51,-.043*sign,-.552,164 if d else 186),(14.30,-.107*sign,-.687,128 if d else 210),(15,-.212*sign,-.856,99 if d else 242)]
 a[seat]=v=rig(move,[z('neck'),(.62,10,6*sign,0),(1.6,3,-7*sign,1),(3.1,-1,7*sign,-1),(4.75,4,0,0),(6.3,1,-7*sign,0),(8.64,14,7*sign,-1),(9.3,5,4*sign,0),(11.5,4,6*sign,1),(13.2,9,-9*sign,1),(14.2,3,-4*sign,0),(15,5,8*sign,0)],[z('spine'),(2.2,3,2*sign,0),(4.15,5,1*sign,-1),(6.34,3,-1*sign,0),(8,8,1*sign,0),(9.4,14,2*sign,0),(10.43,15,2*sign,1),(11.7,14,1*sign,0),(12.3,6,2*sign,0),(13.52,6,-3*sign,1),(15,4,2*sign,0)],[(0,anchor(o['drop'])[0] if o.get('drop') else 0),(2.35,-.014),(5.81,-.012),(8.9,-.109),(10,-.122),(11.73,-.112),(12.45,-.03),(13,-.009),(15,0)])
 bake(v,D,{k:anchor(q)for k,q in o['feet'].items()})
 rs=o['hands']['r'];hand(v,'r',rows((0,*anchor(rs['keys'])),(.48,.159,-.160,.871,.94),(.90,.163,-.168,.901,.72),(1.6,.184,-.231,1.068,.26),(2.54,.166,-.226,1.116,.61),(3.55,.170,-.197,1.107,.74),(4.64,.204,-.215,1.047,.58),(5.5,.206,-.281,1.019,.15),(7.72,.218,-.244,.931,.35),(8.74,.224,-.198,.843,.85),(9.44,.220,-.201,.826,1),(11.60,.220,-.201,.826,1),(12.7,.220,-.230,.868,.52),(13.53,.192,-.390,.986,.15),(15,.02*sign,-.44,1,.0)),rows((0,*anchor(rs['grip'])),(.5,.15),(2.6,.28),(4.1,.22),(6.6,.12),(10.2,.19),(12.2,.17),(15,.12)));v['hands']['r']['pad']=rs.get('pad','palm_locked')
 if d:
  o=old['inspector'];q=rig([(0,*anchor(o['root'])),(8.7,-.14,1.08,-7),(10.5,-.142,1.078,-9),(13.62,-.137,1.071,-5),(15,-.14,1.08,-6)],[(0,*anchor(o['neck'])),(1.7,1,-5,0),(3.45,9,3,-1),(5.66,6,-7,0),(7.96,15,2,-1),(9.5,2,1,-1),(11.32,1,5,0),(13.5,7,-4,1),(15,13,0,0)],[(0,0,0,0),(4.2,3,0,1),(7.2,5,-2,0),(9.35,4,1,0),(11.63,6,1,-1),(14.2,3,0,0)])
  q['costume']=o['costume'];bake(q,D,{k:anchor(f)for k,f in o['feet'].items()})
  l=o['hands']['l'];hand(q,'l',rows((0,*anchor(l['keys'])),(3.44,.095,.865,.98,.15),(8.67,.118,.818,.99,.42),(9.28,.134,.789,1.025,.75),(10.09,.174,.798,1.044,.82),(11.73,.124,.805,1.048,.76),(12.82,.094,.838,1.02,.43),(14.08,.109,.855,.976,.21),(15,.105,.895,.979,.15)),rows((0,*anchor(l['grip'])),(8.6,.12),(10.2,.25),(11.7,.22),(14.5,.11)));q['hands']['l']['pad']=l.get('pad','palm');a['inspector']=q
 return a
def emit(root=ROOT,attach=False):
 root=Path(root);published=load(root/'art/units/E06.json')['shots'];unit={'schema':1,'shots':{}}
 for n,seat in [(1,'denis'),(2,'vera')]:
  ent=deepcopy(published['E06.S04.P%02d'%(n+8)]);past=load(root/ent['clip']);a=score(past,seat)
  p=V+'clips/e06_audit_p%02d.json'%n;ent['clip']=p
  write(root/p,{'version':1,'clock':'shot','baked':True,'duration':D,'camera':rows([0,*past['camera'][-1][1:]],*CAMS[n]),'actors':a,'props':deepcopy(past['props'])})
  unit['shots']['E06.S05.P%02d'%n]=ent
 write(root/'tools/art_units/e06_audit_reply_map.json',unit)
 if attach:merge(root,'E06',unit,unit['shots'])
if __name__=='__main__':
 import sys
 emit(attach='--attach'in sys.argv)
