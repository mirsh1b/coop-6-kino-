"""Existing E08.S06 R1/R2 at the wet shelter, 0–20 s, no change to the story.
Moving fabric edge, folded carrier, medic, wrist/shoulder wrap and seated safe join.
A chapter ticket contains only its actual accident and neither future nor other injury.
"""
from pathlib import Path
from copy import deepcopy
from math import sin,cos,pi,radians
import json,struct,tempfile
from e02_street_reels import ROOT,load,write,tr,hand
from e04_reels import at
from e04_balance import bake
from e02_carbon_insert import aff
from e09_print_set import model
from e05_witness_set import cat_glb
from merge_unit import write as merge
V='assets/visual/'
D=20
BASE=(.66,4.876,.973)
def unpack(b):
 l=struct.unpack_from('<I',b,12)[0];return json.loads(b[20:20+l]),b[20+l:]
def pack(g,last):
 b=json.dumps(g,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode();b+=b' '*(-len(b)%4)
 return b'glTF'+struct.pack('<II',2,20+len(b)+len(last))+struct.pack('<I4s',len(b),b'JSON')+b+last
def prop_layer(root,v,path):
 w=model()
 for key,col,rough,metal in [('binder','879694',.48,.46),('seam','9d997e',.85,0),('canvas','565f5d',.79,.02),('canvas_wet','4c5759',.48,.07),('twill','ded9bc',.96,0),('rib','9c9b8a',.91,0),('shell','474c49',.58,.12),('leather','656654',.74,.01)]:
  w.mat(key,col,rough,metal)
 # A narrow temporary canvas return under the fixed metal roof. Attached at the
 # two upper eyelets; the sagging lower batten flexes down at the already named beat.
 n='thresh_fabric';x=.80;y=4.61
 for i in range(15):
  for j in range(9):
   def pt(k,l):return (x+(k/15-.5)*.51,y+.035*cos(k*.78)*sin(pi*l/9)-.058*l/9,1.22+.42*l/9+.012*sin(k*1.59)*sin(pi*l/9))
   p,q,r,s=pt(i,j),pt(i+1,j),pt(i+1,j+1),pt(i,j+1);w.quad(n,'canvas_wet' if i%5==1 else 'canvas',p,q,r,s)
 for i in range(15):
  x0=x+(i/15-.5)*.51;x1=x+((i+1)/15-.5)*.51
  w.tube(n,'seam',(x0,y,1.22),(x1,y,1.22),.005,7)
 w.tube(n,'binder',(x-.278,y,1.222),(x+.278,y,1.222),.013,11)
 for dx in (-.249,.249):
  w.tube('thresh_guides','binder',(x+dx,y-.067,1.625),(x+dx,y-.067,2.526),.008,9)
 # Sewn wrap is a tube rather than a solid overlapping pair of cuffs. Bone+Y is
 # the long axis in glTF; the cloth is modelled on Blender Z, glTF Y.
 if v=='R1':
  from e08_r1_sleeve import fitted_mesh
  fitted_mesh(w,root)
 else:
  n='thresh_wrap';rad=.083;ht=.096
  def ring(i,z,layer):
   a=i*2*pi/36;r=rad*(1+.025*sin(i*.88))+.0015*layer
   return (r*cos(a)*.94,r*sin(a),z+.0016*sin(a*3+layer))
  for layer in range(3):
   za=ht*(layer/3-.5);zb=za+ht/3
   for i in range(36):
    q=(ring(i,za,layer),ring(i+1,za,layer),ring(i+1,zb,layer),ring(i,zb,layer));w.quad(n,'twill',*q);w.quad(n,'twill',*reversed(q))
    if i%2==0:w.tube(n,'rib',ring(i,za,layer),ring(i+1,za,layer),.001,5)
 # A modest cotton rescue tab identifies the existing adult helper in this take only.
 n='thresh_medic';w.box(n,'twill',(0,0,0),(.047,.004,.043))
 for i in range(4):w.box(n,'rib',(-.015+i*.01,-.003,.008),(.004,.003,.012))
 if v=='R1':
  n='thresh_receiver'
  for i in range(20):
   a=pi*i/20;b=pi*(i+1)/20
   w.tube(n,'binder',(.064*cos(a),.046*sin(a),.013),(.064*cos(b),.046*sin(b),.013),.004,8)
  for xx in (-.064,.064):
   w.tube(n,'leather',(xx,0,.013),(xx,-.016,.013),.017,12);w.tube(n,'shell',(xx,-.016,.013),(xx,-.019,.013),.012,12)
  w.tube(n,'shell',(-.063,-.009,.013),(-.071,-.066,.003),.003,7);w.tube(n,'shell',(-.071,-.066,.003),(-.068,-.076,.002),.007,8)
 with tempfile.TemporaryDirectory() as td:
  f=Path(td)/'added.glb';w.emit(f);extra=f.read_bytes();base=(root/(V+'e08_canopy_exit.glb')).read_bytes()
  # Mesh/index relocation uses the existing append helper (texture-bearing source
  # must be second). Preserve public furniture's original visibility metadata.
  b=cat_glb(extra,base);doc,buf=unpack(b);baseg,_=unpack(base);lookup={n['name']:n for n in baseg['nodes']}
  for n in doc['nodes']:
   orig=lookup.get(n['name'])
   if orig is not None:
    if 'extras' in orig:n['extras']=orig['extras']
    else:n.pop('extras',None)
   elif n['name']!='thresh_guides':n['extras']={'stageGrantOnly':True}
  path.write_bytes(pack(doc,buf))
def wrapped_angle(prev,a):
 return prev+(a-prev+180)%360-180
def retarget(base,role,marks,neck,spine,drop):
 o=deepcopy(base[role]);start,end=o['root'][0],o['root'][-1]
 u=[start,*marks,end];old=u[0][3]
 for i,item in enumerate(u):
  if i not in (0,len(u)-1):u[i]=[item[0],item[1],item[2],wrapped_angle(old,item[3])]
  old=u[i][3]
 o['root']=u
 for k,vals in [('neck',neck),('spine',spine),('drop',drop)]:
  xs=o.get(k,[[0,0],[20,0]]);o[k]=[xs[0],*vals,xs[-1]]
 first={s:r[0][1:] for s,r in o['feet'].items()};last={s:r[-1][1:] for s,r in o['feet'].items()}
 del o['feet'];bake(o,D,first)
 # Let a last settling step find the existing shared cut, not a snap at t=20.
 for s,foot in o['feet'].items():
  old=at(foot,19.1);o['feet'][s]=[r for r in foot if r[0]<19.1]+[[19.1,*old],[19.54,(old[0]+last[s][0])/2,(old[1]+last[s][1])/2,max(old[2],last[s][2])+.033],[19.92,*last[s]],[D,*last[s]]]
 return o
def blend_gate(t,start,end):
 return min(1,max(0,(t-start)*4),max(0,(end-t)*4))
def attach(a,s,rows,origin):
 h=deepcopy(origin.get('hands',{}).get(s));deflt=([0,*a['root'][0][1:3],1,0],[20,*a['root'][-1][1:3],1,0],[0,.1],[20,.1])
 start,end,g0,g1=(h['keys'][0],h['keys'][-1],h['grip'][0],h['grip'][-1]) if h else deflt
 hand(a,s,[start,*rows,end],[g0,[2,.14],[4.4,.51],[6.75,.56],[8.65,.27],[11,.35],[14.9,.47],[17.55,.29],[19,.16],g1]);a['hands'][s]['pad']='palm_locked'
def rel(actor,t,offset):
 x,y,yaw=at(actor['root'],t);return aff((x,y,0,0,0,yaw),offset)
def director(root,v):
 old=load(root/(V+'clips/e08_canopy_s06p05.json'));src=old['actors'];a=deepcopy(src);p=deepcopy(old['props']);patient='denis' if v=='R1' else 'vera'
 where=[(1.05,-.65,4.13,92),(2.87,.05,4.13,98),(4.38,.54,4.405,160),(6.28,.62,4.405,166),(7.02,.52,4.23,153),(8.05,.48,4.17,105),(9.46,.41,4.18,-85),(11,.28,4.23,150),(12.71,.19,4.16,145),(14.43,-.11,4.02,-70),(16.64,-1.34,3.98,-75),(18.9,-2.62,4,108)] if v=='R1' else [(1.27,1.21,4.16,173),(2.9,1.05,4.33,-145),(4.16,.94,4.31,-152),(5.4,.975,4.35,-155),(6.43,.95,4.38,-142),(7.13,.97,4.26,-122),(8.53,1.02,4.24,-114),(10.37,.96,4.31,-120),(12.44,.95,4.46,-143),(13.65,.96,4.46,-144),(14.74,.92,4.40,-118),(16.13,.58,4.12,-87),(17.65,-.43,3.82,-78),(19.03,-1.22,3.41,-98)]
 a[patient]=retarget(src,patient,where,[(1.4,8,-9,0),(3.8,24,5,-2),(5.82,21,-4,-1),(6.91,29,18,5),(7.4,17,-13,4),(9.14,12,-16,3),(10.47,20,7,-1),(12.62,8,-4,1),(14.63,12,11,0),(16.82,3,7,-1),(18.9,5,0,0)],[(2.4,7,0,0),(4.46,12,2,-1),(6.27,11,0,0),(6.84,20,-7,4),(7.60,12,-3,3),(9.12,8,-2,1),(12.14,7,2,0),(14.64,6,-3,0),(18.81,5,1,0)],[(2,-.01),(5.2,-.025),(6.45,-.028),(6.98,-.095),(7.9,-.058),(10.63,-.037),(14.75,-.025),(19.1,-.005)])
 m1=[(1.01,-2.84,4.43,61),(3.51,-1.70,4.61,86),(5.51,-.89,4.53,83),(6.98,-.38,4.45,78),(8.21,-.01,4.46,70),(9.73,-.03,4.49,80),(10.78,-.18,4.5,104),(12.42,-.33,4.42,145),(13.54,-.48,4.44,162),(14.73,-.79,4.49,-90),(16,-1.70,4.52,-80),(17.45,-2.29,4.51,-84),(19.04,-3.04,4.44,140)]
 m2=[(1.01,-2.84,4.45,61),(3.51,-1.70,4.67,86),(5.51,-.54,4.48,83),(6.98,.12,4.38,78),(8.21,.49,4.19,94),(9.73,.51,4.16,95),(10.78,.44,4.25,145),(12.42,.38,4.44,162),(13.54,.37,4.46,161),(14.73,.37,4.44,166),(16,-.26,4.51,-82),(17.45,-1.42,4.51,-81),(19.04,-3.04,4.44,140)]
 med=a['adulta']=retarget(src,'adulta',m1 if v=='R1' else m2,[(1.3,9,3,0),(3.8,8,7,-1),(6.3,4,12,2),(7.37,20,7,-2),(8.6,22,-7,2),(10.88,27,6,-3),(12.4,21,-6,-1),(14.65,16,2,-1),(17.26,5,-6,0)],[(3,4,0,0),(6.7,7,-2,0),(8.93,15,3,-1),(11.02,14,-2,1),(14.04,10,4,0),(17.26,3,0,0)],[(3,0),(6.8,-.028),(9.07,-.074),(12.4,-.052),(14.85,-.031),(18.92,0)])
 if v=='R1':
  # The unhurt partner begins at the right side, observes from there then follows
  # the public exit; never overlaps either player's near-hand beat.
  r='vera';a[r]=retarget(src,r,[(1.8,1.35,3.90,-114),(4.35,1.53,3.92,-123),(6.75,1.56,3.79,-110),(8.95,1.41,3.77,-101),(11.4,1.22,3.72,-93),(14.81,.81,3.65,-89),(17.61,-.58,3.38,-94),(19.12,-1.22,3.41,-98)],[(2.2,5,-8,0),(5,9,7,0),(7.1,13,-8,2),(10.4,3,-12,0),(13.5,6,9,0),(16.3,8,-5,0)],[(3,5,2,0),(7,8,-2,0),(11,4,1,0),(15,5,1,0)],[(3,0),(7,-.03),(12,-.01),(17,0)])
 # Physical source: tube's underside at rest z=1.209. The translated batten moves
 # downward to the sleeve. The original metal roof never teleports or drops.
 sag=[(0,0),(4.65,0),(5.35,-.014 if v=='R1' else .184),(6.13,-.035 if v=='R1' else .280),(6.72,-.132 if v=='R1' else .175),(6.92,-.118 if v=='R1' else .166),(7.21,-.126 if v=='R1' else .171),(7.75,-.042 if v=='R1' else .224),(8.82,-.020 if v=='R1' else .247),(12.47,-.021 if v=='R1' else .248),(16.3,0),(20,0)]
 p['thresh_fabric']=tr(*[(t,0,0,z) for t,z in sag])
 p['thresh_wrap']={'visible':[[0,0],[9.36,0],[9.40,1],[D,1]],'worn':{'actor':patient,'bone':'lowerarm_r' if v=='R1' else 'upperarm_l','offset':[0,.156 if v=='R1' else .060,0]}}
 p['thresh_medic']={'worn':{'actor':'adulta','bone':'upperarm_l','offset':[.068,.097,0],'rotation':[0,82,0]}}
 # Original case geometry is baked in world coordinates: translate relative to
 # its 0.66,4.876 tabletop mark. No duplicate case or shelf-floating pile.
 case=[(0,0,0,0),(4.38,0,0,0),(5.79,0,-.074,.016),(6.63,-.011,-.127,.022),(7.84,.009,-.092,.014),(9.21,0,0,0),(D,0,0,0)] if v=='R1' else [(0,0,0,0),(10.76,0,0,0),(11.65,-.032,-.041,.039),(12.41,-.034,-.070,.095),(13.62,-.083,-.093,.100),(14.29,-.088,-.078,.076),(14.93,-.044,-.040,.038),(15.37,0,0,0),(20,0,0,0)]
 p['night_wet_cover']=tr(*case)
 if v=='R1':
  p['thresh_receiver']={'transform':tr((0,.182,4.634,.981),(20,.182,4.634,.981))['transform'],'held':{'actor':'denis','hand':'l','socket':'palm','weight':[[0,0],[11.34,0],[11.62,1],[D,1]]}}
 def cover(t,side):
  x,y,z=at(case,t);return (BASE[0]+x+(.148 if side=='r' else -.147),BASE[1]+y-.109,BASE[2]+z+.005)
 picker=a[patient];ts=sorted(set([i/7 for i in range(1,140)]+[4.38,5.79,6.63,7.84,9.21,9.4,11.34,11.62,12.41,13.62,14.93,15.37]))
 def mix(base,other,w):return [b+(c-b)*w for b,c in zip(base,other)]
 def make_hand(actor,side,fn):
  out=[]
  for t in ts:
   xyz,weight=fn(t);out.append([round(t,6),*[round(j,6)for j in xyz],round(weight,6)])
  attach(a[actor],side,out,src[actor])
 def p_act(t):
  hold=rel(picker,t,(-.17 if v=='R1' else .16,-.225,1.028))
  if v=='R1':
   grab=blend_gate(t,4.72,6.94);touch=blend_gate(t,6.36,7.35)
   pose=mix(mix(hold,cover(t,'l'),grab),(.615,4.599,1.181+at(sag,t)[0]),touch);ww=blend_gate(t,7.62,10.26);pose=mix(pose,(.205,4.347,1.103),ww);return pose,.55+max(grab,touch,ww)*.45
  touch=blend_gate(t,4.8,7.32);grab=blend_gate(t,11.03,15.1)
  pose=mix(mix(hold,(.957,4.581,1.213+at(sag,t)[0]),touch),cover(t,'r'),grab);return pose,.53+max(grab,touch)*.47
 make_hand(patient,'r' if v=='R1' else 'l',p_act)
 def med_act(t):
  rest=rel(med,t,(.15,-.239,1.047));support=blend_gate(t,8.35,9.73);grab=blend_gate(t,11.40,15.12) if v=='R2' else 0
  pp=(.23,4.339,1.113) if v=='R1' else rel(picker,t,(.132,-.010,1.375));return mix(mix(rest,pp,support),cover(t,'l'),grab),.43+max(support,grab)*.57
 make_hand('adulta','l',med_act)
 if v=='R1':
  def receiver(t):
   rest=rel(picker,t,(.153,-.164,1.045));w=blend_gate(t,10.15,11.98);carry=blend_gate(t,11.56,19.99);pos=mix(rest,(.182,4.630,.994),w)
   return mix(pos,rel(picker,t,(.175,-.24,1.30)),carry),.48+max(w,carry)*.52
  make_hand('denis','l',receiver)
 return a,p
# Camera anchors are authored in stage metres, not crop transforms. We carry the
# partner's reaction and working hand in different compositions and land exactly
# on the existing communal shot; the common scene is not duplicated as a variant.
def lens(root,v,seat):
 n=5 if seat=='denis' else 6
 old=load(root/(V+f'clips/e08_canopy_s06p{n:02}.json'))['camera']
 rigs={
 ('R1','denis'):[(1.40,-1.62,3.54,1.37,-.63,4.12,1.44,34),(3.36,-.28,3.58,1.32,.27,4.38,1.36,34),(4.77,-.04,3.91,1.25,.592,4.64,1.045,39),(6.22,-.01,3.91,1.28,.646,4.59,1.11,41),(6.96,.11,3.87,1.31,.642,4.602,1.105,40),(7.98,.13,3.67,1.41,.467,4.18,1.44,37),(9.05,.20,3.52,1.35,.27,4.128,1.10,37),(10.32,.52,3.42,1.36,.18,4.11,1.12,39),(11.61,.71,3.78,1.27,.147,4.59,1.02,36),(13.28,.65,3.43,1.46,.21,4.078,1.35,40),(14.78,.42,3.452,1.49,-.13,4.062,1.38,43),(16.6,-.785,3.26,1.52,-1.38,4.04,1.42,41),(18.68,-2.083,3.36,1.53,-2.57,4.09,1.42,43)],
 ('R1','vera'):[(1.51,1.73,3.21,1.52,1.31,3.94,1.43,37),(3.64,1.59,3.06,1.60,.76,4.32,1.42,29),(5.10,1.63,3.34,1.44,.68,4.53,1.19,32),(6.85,1.61,3.36,1.39,.641,4.56,1.10,35),(7.63,1.60,3.28,1.47,.509,4.16,1.38,35),(9.54,1.53,3.27,1.41,.23,4.13,1.21,34),(11.13,1.50,3.18,1.48,.21,4.10,1.35,32),(13.52,1.35,3.21,1.43,.10,4.06,1.34,34),(15.37,.74,2.88,1.49,.38,3.58,1.46,39),(17.16,-.16,2.77,1.47,-.37,3.49,1.46,40),(19.09,-1.61,2.78,1.48,-1.19,3.469,1.46,40)],
 ('R2','denis'):[(1.44,-1.54,3.37,1.50,-.93,4.18,1.44,38),(3.05,-.86,3.23,1.53,1.04,4.36,1.45,33),(5.28,-.04,3.34,1.51,.930,4.496,1.33,37),(6.71,.12,3.29,1.52,.953,4.491,1.42,39),(7.98,-.10,3.30,1.49,.95,4.26,1.39,35),(9.71,-.61,3.42,1.39,.56,4.192,1.39,33),(11.53,-.42,3.46,1.52,.62,4.67,1.07,36),(13.33,-.24,3.49,1.45,.64,4.68,1.06,37),(14.72,-.25,3.45,1.46,.591,4.69,1.08,36),(16.03,-.94,3.16,1.56,-.11,3.81,1.44,34),(18.17,-2.08,3.24,1.51,-2.64,4.05,1.45,39)],
 ('R2','vera'):[(1.34,1.70,3.45,1.49,1.144,4.17,1.44,38),(3.08,1.68,3.61,1.49,.995,4.340,1.47,39),(4.74,1.72,3.76,1.42,.952,4.549,1.30,37),(6.23,1.64,3.67,1.41,.962,4.526,1.40,40),(7.02,1.59,3.64,1.51,.951,4.385,1.41,40),(8.88,1.66,3.48,1.46,.918,4.209,1.39,40),(10.35,1.74,3.52,1.45,1.035,4.295,1.42,41),(11.69,1.56,3.74,1.36,.745,4.712,1.042,38),(13.14,1.65,3.72,1.36,.686,4.69,1.083,36),(14.97,1.63,3.66,1.41,.785,4.37,1.34,36),(16.44,1.22,3.46,1.49,.42,3.97,1.44,39),(18.02,.04,3.12,1.47,-.67,3.64,1.44,41),(19.15,-1.57,2.86,1.48,-1.18,3.46,1.46,41)]}
 # Side / reverse lenses move around the *end* of the table, never through the
 # patient's body. Favor the actual low contact plane instead of the headline.
 edit={
 ('R1','denis'):[(3.36,-.62,4.90,1.48,.53,4.55,1.15,31),(4.77,-.10,5.22,1.64,.63,4.635,1.13,37),(6.22,-.07,5.245,1.63,.637,4.61,1.16,38),(6.96,-.24,5.018,1.37,.64,4.604,1.10,42),(7.98,-.19,4.88,1.46,.47,4.18,1.45,39),(9.05,-.27,4.86,1.43,.25,4.34,1.15,38),(10.32,-.34,4.92,1.40,.23,4.343,1.14,37),(11.61,-.43,4.95,1.53,.252,4.51,1.29,36),(13.28,.91,4.94,1.59,.18,4.10,1.43,40)],
 ('R1','vera'):[(3.64,1.98,4.86,1.67,.66,4.57,1.39,30),(5.10,1.94,4.91,1.49,.657,4.59,1.22,35),(6.85,1.85,4.93,1.48,.64,4.585,1.11,37),(7.63,1.75,4.92,1.52,.37,4.36,1.41,32),(9.54,1.51,5.09,1.59,.18,4.41,1.32,34),(11.13,1.32,4.93,1.54,.20,4.14,1.40,33)],
 ('R2','denis'):[(2.12,-.273,3.56,1.56,.12,4.25,1.42,33),(3.05,-.48,4.95,1.60,.84,4.41,1.40,34),(5.28,-.12,5.06,1.62,.94,4.61,1.42,37),(6.71,-.06,5.075,1.58,.95,4.61,1.40,41),(7.98,-.07,5.04,1.56,.95,4.28,1.43,37),(9.71,-.24,5.00,1.56,.93,4.29,1.38,34),(11.53,-.42,4.98,1.44,.63,4.73,1.05,35),(13.33,-.45,5.045,1.42,.61,4.714,1.075,39),(14.72,-.50,5.024,1.45,.64,4.72,1.05,37)],
 ('R2','vera'):[(3.08,1.85,4.96,1.55,.97,4.40,1.45,38),(4.74,1.90,4.99,1.58,.95,4.60,1.39,38),(6.23,1.86,4.983,1.59,.96,4.62,1.48,39),(7.02,1.83,4.96,1.57,.96,4.37,1.39,37),(8.88,1.79,4.93,1.54,.94,4.26,1.37,39),(10.35,1.74,4.90,1.49,.94,4.32,1.43,37),(11.69,1.74,5.06,1.38,.72,4.70,1.042,38),(13.14,1.69,5.07,1.37,.68,4.72,1.085,40),(14.97,1.65,4.97,1.49,.82,4.40,1.36,37)]}
 rows={x[0]:x for x in rigs[v,seat]};rows.update({x[0]:x for x in edit[v,seat]});return [old[0],*[rows[t] for t in sorted(rows)],old[-1]]
def emit(root=ROOT,activate=False):
 root=Path(root);base=load(root/'art/units/E08.json')['shots'];scope={'schema':1,'shots':{}};story=load(root/'story/episodes/E08.json')['scenes']['E08.S06']
 for v,ix in [('R1',1),('R2',3)]:
  glb=V+'e08_threshold_'+v.lower()+'.glb';prop_layer(root,v,root/glb);a,p=director(root,v)
  for n,seat in [(ix,'denis'),(ix+1,'vera')]:
   sid=f'E08.S06.P{n:02}';decl=next(z for z in story['shots']if z['id']==sid);assert(decl['visibility'],decl['variant'],decl['durationMs'])==(seat,v,20000)
   fp=V+f'clips/e08_threshold_p{n:02}.json';write(root/fp,dict(version=1,clock='shot',duration=20,camera=lens(root,v,seat),actors=a,props=p));row=deepcopy(base['E08.S06.P05']);row['dressing']['model']=glb;row['performances']={v:{'clip':fp}};scope['shots'][sid]=row
 write(root/'tools/art_units/e08_threshold_variants_map.json',scope)
 if activate:merge(root,'E08',scope,scope['shots'])
 return scope
if __name__=='__main__':
 import sys
 emit(activate='--attach' in sys.argv)
