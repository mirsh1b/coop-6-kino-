"""Idempotent art finishing pass for the original reading-room GLB. Keep its published
asset path and *every* original mesh/material/animation stream. No scene grant changes.
The structural baseline is reconstructible from the finished asset without Git or a duplicate
8.7 MB file. Only the added root bundle has new materials/geometry, never private content.
"""
import argparse
from copy import deepcopy
from io import BytesIO
from pathlib import Path
import hashlib,json,math,struct
from e03_court_model import Model,align,js
from e06_observer_yard import pages

ROOT=Path(__file__).resolve().parents[2]
ASSET='assets/visual/e05_reading.glb'
PREFIX='lib5_'
VECTORS=('nodes','meshes','materials','bufferViews','accessors','images','textures')
TAG='p52ReadingSouthWing'

def sha(b):return hashlib.sha256(b).hexdigest()
def pack(j,b):
 h=align(js(j),b' ');return struct.pack('<5I',0x46546c67,2,28+len(h)+len(b),len(h),0x4e4f534a)+h+struct.pack('<2I',len(b),0x004e4942)+b

def clean(j,bin):
 j=deepcopy(j);e=j['asset'].get('extras',{});meta=e.get(TAG)
 if meta:
  if meta['version']!=1: raise ValueError('unknown source trim format')
  for field in VECTORS:j[field]=j[field][:meta['sizes'][field]]
  root=j['scenes'][j.get('scene',0)];root['nodes']=root['nodes'][:meta['roots']];bin=bin[:meta['bytes']];j['buffers'][0]['byteLength']=meta['buffer'];del e[TAG]
  if not e and not meta['hadExtras']:del j['asset']['extras']
 if any(n.get('name','').startswith(PREFIX)for n in j['nodes']):raise ValueError('duplicate or damaged layer')
 return j,bin

def mesh():
 m=Model()
 for n in ('chalk','sage','walnut','honey','paint','oak','pages','stone','distance','glass','pine','gilt','charcoal','kraft','ochre','wrought','copper','slate','leaffog','patina'):
  m.mat('use_'+n,'ffffff') # Resolved below to the original scanned room's exact PBR material.
 def B(g,n,p,d):m.box(PREFIX+g,'use_'+n,p,d)
 def T(g,n,a,b,r,steps=8,r2=None):m.tube(PREFIX+g,'use_'+n,a,b,r,steps,r2)
 def Q(g,n,*p):m.quad(PREFIX+g,'use_'+n,*p)
 # Original parquet ends at Y=-3.925. Window sills and cornices now return
 # around its southern wall. The tall filing recess is an actual 44cm niche,
 # leaving the existing performance and camera paths completely unobstructed.
 y=-4.015;z=4.125;lo,hi=-3.83,-.63
 for a,b in [(-4.53,lo),(hi,4.52)]:
  x=(a+b)/2;w=b-a;B('joinery','chalk',(x,y,2.50),(w,.19,3.28));B('joinery','sage',(x,y,.533),(w,.19,1.08))
  for zz,th,h,n in [(.082,.22,.15,'walnut'),(.170,.214,.031,'honey'),(1.039,.225,.083,'honey'),(1.102,.22,.027,'paint')]:B('joinery',n,(x,y+.01,zz),(w,th,h))
 B('joinery','chalk',((lo+hi)/2,y,2.91),(hi-lo,.19,2.38));B('joinery','chalk',((lo+hi)/2,-4.40,.911),(hi-lo,.16,1.83))
 for x in (lo,hi):B('joinery','oak',(x,-4.21,.92),(.12,.48,1.86))
 B('joinery','oak',((lo+hi)/2,-4.21,.027),(hi-lo,.49,.07));B('joinery','walnut',((lo+hi)/2,-4.20,1.795),(hi-lo,.52,.085))
 for zz,th,h,n in [(3.892,.24,.082,'paint'),(3.976,.28,.044,'chalk')]:B('joinery',n,(0,y+.016,zz),(9.04,th,h))
 # The old outside face and two jambs physically meet, rather than relying on fog.
 B('joinery','chalk',(0,-3.961,4.063),(9.07,.23,.145));B('joinery','oak',(0,-3.989,-.060),(9.03,.173,.089))
 # Recessed drawers of a reference index: restrained brass finger pulls & blank
 # paper label carriers, one fixed header above; not movable or interactive.
 cx=(lo+hi)/2;B('file_index','walnut',(cx,-4.245,.903),(3.10,.33,1.70));
 for iz in range(5):
  for ix in range(6):
   x=lo+.346+ix*.5;zz=.275+iz*.279;n='oak' if (ix+iz)%3 else 'honey';B('file_index',n,(x,-4.046,zz),(.476,.073,.255));B('file_index','gilt',(x,-4.002,zz+.044),(.143,.018,.052));B('file_index','pages',(x,-3.991,zz+.044),(.121,.009,.035))
   for xx in (x-.052,x+.052):B('file_index','gilt',(xx,-3.993,zz-.043),(.018,.056,.031))
   T('file_index','gilt',(x-.060,-3.966,zz-.048),(x+.060,-3.966,zz-.048),.010,8)
 B('file_index','walnut',(cx,-4.095,1.67),(3.16,.36,.076));B('file_index','walnut',(cx,-3.895,2.111),(1.54,.064,.276));
 # Seven individually cut brass letters spell the public word КАТАЛОГ. They
 # are fixed to the plaque, not a document image or a branch-specific clue.
 # Facing north, screen-right is local -X. UV/texture mirroring is impossible.
 glyph={'К':[[[0,0],[0,1]],[[.66,1],[0,.49],[.67,0]]],
        'А':[[[0,0],[.33,1],[.66,0]],[[.13,.37],[.54,.37]]],
        'Т':[[[0,1],[.67,1]],[[.335,1],[.335,0]]],
        'Л':[[[0,0],[.32,1],[.64,1],[.64,0]]],
        'О':[[[.16,0],[.51,0],[.66,.14],[.66,.84],[.51,1],[.16,1],[0,.84],[0,.14],[.16,0]]],
        'Г':[[[0,0],[0,1],[.65,1]]]}
 letters='КАТАЛОГ';height=.145;advance=.164;wid=(len(letters)-1)*advance+.67*height
 for i,letter in enumerate(letters):
  for line in glyph[letter]:
   for (u,z),(v,q) in zip(line,line[1:]):T('header_letters','gilt',(cx+wid/2-i*advance-u*height,-3.853,2.035+z*height),(cx+wid/2-i*advance-v*height,-3.853,2.035+q*height),.008,6)
 # The high oblique east-window views used to see under / around outside_depth.
 # Original sunward shrubs and their seven visible building silhouettes stay intact.
 # A planted library forecourt occupies the actual ground level at their trunk bases;
 # narrow side wings return beyond each end rather than a solid sky cap.
 B('court_ground','stone',(10.2,-.20,-1.34),(11.64,42,.27));
 for a,b in [(-21,-10.9),(-7.3,7.3),(10.9,21)]:B('court_ground','leaffog',(7.2,(a+b)/2,-1.185),(2.48,b-a,.068))
 B('court_ground','stone',(9.04,-.2,-1.165),(1.02,40,.11))
 for y0 in (-10.2,-6.8,-3.4,0,3.4,6.8,10.2):B('court_ground','slate',(9.05,y0,-1.102),(.98,.017,.007))
 def wing(cy,south,h):
  side=1 if south else -1;x0,x1=4.30,17.90;depth=5.20;front=cy+side*depth/2;w=x1-x0;xc=(x0+x1)/2;bottom=-1.52
  B('court_wings','distance',(xc,cy,(bottom+h)/2),(w,depth,h-bottom));B('court_wings','stone',(xc,front+side*.039,-.96),(w+.065,.104,1.09));B('court_wings','slate',(xc,cy,h+.067),(w+.39,depth+.34,.15))
  for i in range(6):
   x=x0+1.23+2.18*i
   for j in range(3):
    zz=.21+2.55*j;B('court_wings','stone',(x,front+side*.049,zz),(1.27,.13,1.60));B('court_wings','glass',(x,front+side*.119,zz+.035),(1.082,.041,1.37));B('court_wings','patina',(x,front+side*.146,zz+.14),(1.11,.037,.055));B('court_wings','stone',(x,front+side*.182,zz-.80),(1.41,.335,.072));
  # Return facade around the adjacent courtyard corner, not floating above the void.
  for x in (x0+.38,x1-.38):T('court_wings','patina',(x,front+side*.18,-1.15),(x,front+side*.18,h-.04),.064,8)
 wing(-15.87,True,7.98);wing(16.37,False,8.48)
 return m

def make(data):
 base,stem=clean(*pages(data));origmat={v['name']:i for i,v in enumerate(base['materials'])}
 class Memory:
  def write_bytes(self,data):self.value=data
 buf=Memory();mesh().emit(buf);other,tail=pages(buf.value)
 meta={'version':1,'sizes':{k:len(base.get(k,[]))for k in VECTORS},'roots':len(base['scenes'][base.get('scene',0)]['nodes']),'bytes':len(stem),'buffer':base['buffers'][0]['byteLength'],'hadExtras':'extras'in base['asset']};ofs=meta['sizes'];base['asset'].setdefault('extras',{})[TAG]=meta
 for v in other['bufferViews']:v['byteOffset']=len(stem)+v.get('byteOffset',0)
 for v in other['accessors']:v['bufferView']+=ofs['bufferViews']
 for v in other.get('images',[]):v['bufferView']+=ofs['bufferViews']
 for v in other.get('textures',[]):v['source']+=ofs['images']
 mapping={};newm=[]
 for i,v in enumerate(other['materials']):
  if v['name'].startswith('use_'):mapping[i]=origmat[v['name'][4:]]
  else:
   m=v.get('pbrMetallicRoughness',{}).get('baseColorTexture');
   if m:m['index']+=ofs['textures']
   mapping[i]=ofs['materials']+len(newm);newm.append(v)
 other['materials']=newm
 for v in other['nodes']:v['mesh']+=ofs['meshes']
 for v in other['meshes']:
  for q in v['primitives']:q['material']=mapping[q['material']];q['indices']+=ofs['accessors'];q['attributes']={k:x+ofs['accessors']for k,x in q['attributes'].items()}
 for k in VECTORS:base.setdefault(k,[]).extend(other.get(k,[]))
 base['scenes'][base.get('scene',0)]['nodes'].extend(i+ofs['nodes'] for i in other['scenes'][0]['nodes']);base['buffers'][0]['byteLength']=len(stem)+len(tail)
 return pack(base,stem+tail)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=ROOT);p.add_argument('--output',type=Path);args=p.parse_args();source=args.root/ASSET;dest=args.output or source;fixed=make(source.read_bytes());dest.write_bytes(fixed)
