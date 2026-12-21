"""Authored R1 free-standing restoration station in E05. Reconstruction uses original geometry and licensed scene-stock only.
Models retain the actual preceding press, public parcels and trolley. Only the correct camera's insert is serialized."""
from pathlib import Path
from copy import deepcopy
from math import sin,cos,pi
import json,struct,tempfile
from e09_print_set import model,painted,face,top
ROOT=Path(__file__).resolve().parents[2];V=ROOT/'assets/visual'
# Metric anchors shared with both role scores. The remote lamp is a silent side device, not a radio copy.
DRAW=(2.63,1.220,.781);PAP=(2.629,1.235,.797);WET=(2.878,1.288,.936);PEN=(2.723,1.118,.940)
DOCK=(3.132,1.292,.937);ORIGINAL_FIN=(2.768,1.281,.936)
INK=[(-.046,-.024),(-.038,-.012),(-.045,-.032),(-.027,-.018),(-.030,-.030),(-.018,-.015),(-.025,-.031),(-.006,-.025),(.013,-.024),(.032,-.023)]
def public(w):
 B=w.box;T=w.tube;k='witness_bench';x,y=2.755,1.275
 B(k,'oak',(x,y,.905),(1.095,.473,.06));B(k,'amber',(x,y-.234,.903),(1.085,.009,.031))
 for dx in (-.484,.486):
  for dy in (-.187,.187):T(k,'darkmetal',(x+dx,y+dy,.019),(x+dx,y+dy,.876),.020,12)
 for yy in (1.11,1.43):T(k,'steel',(2.28,yy,.226),(3.25,yy,.226),.017,12)
 # Slide assembly without solid fronts. Actual sheet is visible through a 4mm seam only after the open.
 for xx in (DRAW[0]-.156,DRAW[0]+.156):
  B(k,'oak',(xx,1.227,.826),(.021,.291,.186));B(k,'darkmetal',(xx,1.22,.766),(.023,.321,.020))
 B(k,'ink',(DRAW[0],1.377,.830),(.315,.034,.177))
 k='witness_drawer';B(k,'oak',(0,.016,.004),(.297,.261,.011));B(k,'darkmetal',(0,-.116,.065),(.311,.017,.127))
 for xx in (-.142,.142):B(k,'oak',(xx,.025,.038),(.011,.248,.063))
 for xx in (-.051,.051):T(k,'steel',(xx,-.127,.059),(xx,-.148,.059),.0054,10)
 T(k,'steel',(-.051,-.148,.059),(.051,-.148,.059),.0072,12)
 # Blank public underside, aged edges, staple and printed registration ticks. No pre-written signature.
 k='witness_original';B(k,'paper',(0,0,0),(.175,.137,.004))
 for xx in (-.080,.081):B(k,'ochre',(xx,0,.0023),(.0015,.127,.0005))
 T(k,'steel',(-.067,.053,.0025),(-.043,.053,.0025),.0014,6)
 B(k,'ink',(0,-.033,.0023),(.131,.0012,.0004));B(k,'ink',(-.004,.008,.0023),(.142,.0008,.0004))
 k='witness_wet';B(k,'paper',(0,0,-.00015),(.206,.168,.002))
 for i in range(8):B(k,'type',(-.004,.055-i*.015,.0013),(.154-.009*(i%3),.0014,.0005))
 for a,b in [((-.080,.019),(-.029,.026)),((-.029,.026),(.001,.008)),((.001,.008),(.054,.027)),((.054,.027),(.084,.014))]:T(k,'puddle',(*a,.0017),(*b,.0017),.0025,8)
 k='witness_pen';T(k,'ink',(0,0,0),(.016,0,.021),.0021,8,.0045);T(k,'ochre',(.016,0,.021),(.075,0,.103),.0045,10)
 T(k,'steel',(.060,-.002,.087),(.048,-.002,.071),.0011,8)
 for i,(a,b) in enumerate(zip(INK,INK[1:])):
  dd=(b[0]-a[0],b[1]-a[1]);T('witness_ink_%02d'%i,'ink',(0,0,0),(dd[0],dd[1],0),.00090,6)
 # Stationary cloth, ink bottle and sharp shadow under the raised work surface.
 for t in range(3):B('witness_bench','rubber',(3.046,1.40,.938+.002*t),(.101,.091,.002))
 B('witness_bench','steel',(2.392,1.422,.949),(.13,.092,.026));B('witness_bench','ink',(2.392,1.419,.967),(.104,.066,.015))
 k='witness_radio';B(k,'darkmetal',(0,0,.036),(.173,.118,.071))
 for j in range(9):B(k,'steel',(-.060+j*.014,-.059,.040),(.006,.002,.033))
 B(k,'rubber',(0,0,.075),(.149,.086,.009))
 B(k,'darkmetal',(.048,.038,.115),(.020,.017,.080));T(k,'ink',(.048,.037,.151),(.042,.038,.271),.0055,8)
def localview(w,role):
 if role=='denis':
  painted(w,'witness_time',[('ОПОРНЫЙ ОРИГИНАЛ',32),('метка 00:01',30)],palette=('dfd2b2','343630'),size=(460,118))
  top(w,'witness_original','witness_time',0,.024,.0027,.139,.040)
 else:
  painted(w,'witness_link',[('РД  СВЯЗЬ',37)],palette=('25423a','d8cda2'),size=(242,66))
  top(w,'witness_radio','witness_link',-.010,0,.080,.104,.033);B=w.box;B('witness_lamp','red',(0,0,0),(.012,.009,.005));B('witness_lamp','amber',(0,0,.0022),(.006,.006,.003))
def split(raw):
 l=struct.unpack_from('<I',raw,12)[0];return json.loads(raw[20:20+l]),raw[28+l:]
def cat_glb(baseline,add):
 g,base=split(baseline);j,other=split(add);assert not(set(j)&{'skins','cameras','animations'});assert not any(k in g for k in ('images','textures'))
 offset=len(base);assert not offset%4
 ix={k:len(g.get(k,[])) for k in ('nodes','materials','meshes','accessors','bufferViews')}
 for v in j['bufferViews']:v['byteOffset']=v.get('byteOffset',0)+offset
 for v in j['accessors']:v['bufferView']+=ix['bufferViews']
 for m in j['meshes']:
  for p in m['primitives']:
   p['indices']+=ix['accessors'];p['attributes']={k:x+ix['accessors']for k,x in p['attributes'].items()};p['material']+=ix['materials']
 for n in j['nodes']:
  n['mesh']+=ix['meshes'];assert 'children' not in n
  n['extras']={'stageGrantOnly':True}
 for im in j.get('images',[]):im['bufferView']+=ix['bufferViews']
 for k in ix:g[k]+=j[k]
 for k in ('images','textures','samplers'):
  if k in j:g[k]=j[k]
 g['scenes'][g['scene']]['nodes'] += [n+ix['nodes'] for n in j['scenes'][j['scene']]['nodes']]
 buf=base+other;g['buffers'][0]['byteLength']=len(buf);m=json.dumps(g,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode();m+=b' '*(-len(m)%4)
 return b'glTF'+struct.pack('<II',2,28+len(buf)+len(m))+struct.pack('<I4s',len(m),b'JSON')+m+struct.pack('<I4s',len(buf),b'BIN\x00')+buf
def emit(root=ROOT):
 root=Path(root);v=root/'assets/visual';b=(v/'e05_ledger_end_neutral.glb').read_bytes()
 for role in ('denis','vera'):
  w=model();public(w);localview(w,role)
  with tempfile.TemporaryDirectory() as td:
   f=Path(td)/'station.glb';w.emit(f);out=cat_glb(b,f.read_bytes())
  (v/('e05_witness_'+role[0]+'.glb')).write_bytes(out)
if __name__=='__main__':emit()
