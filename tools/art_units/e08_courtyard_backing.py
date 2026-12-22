"""Physical exterior geometry beyond the original E08 residential courtyard.

The original fence, threshold, lamps, floor, performer space, camera and swing
remain untouched. The set gets a believable rear service lane and adjoining
residential elevations, including worn facade/recess scale. The actual open
air remains open above the roofs and no near mesh or global light is modified.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse,json,struct
from e03_court_model import Model,ROOT
from e07_key_return import combine_static
from e09_return_envelope import material_tile,emit_jpeg

PREF='p52_e08_district_'
ASSET='assets/visual/e08_night_court.glb'


def district():
 m=Model();mats={
  'lane':('cement',(72,80,81),8046,.94),
  'wall':('plaster',(117,115,102),8048,.89),
  'masonry':('brick',(101,93,82),8051,.91),
 }
 for n,(tag,c,k,r) in mats.items():
  m.maps[n]=('image/jpeg',emit_jpeg(material_tile(tag,c,k,384)))
  m.mat(n,'ffffff',r,0,n)
 for n,col,r,me in (
  ('seal','454b46',.87,0),('lintel','87857b',.86,0),('roof','5d645e',.92,0),('wire','455451',.76,.18),
  ('green_glass','394b4a',.54,.08),('blue_glass','47535a',.58,.08),('faded_sill','8c897e',.88,0),
  ('door','626a58',.88,.04),('leaves','57624d',.96,0),('rust','716256',.92,.1),
 ):
  m.mat(n,col,r,me)
 def box(node,mat,p,d):return m.box(PREF+node,mat,p,d)
 def tube(node,mat,a,b,r,count=8):return m.tube(PREF+node,mat,a,b,r,count)
 # Replace the end of the ground, not the existing on-camera slab. The new
 # lane is subtly lower, with a coupled curb outside all character marks.
 box('ground','lane',(0,1.43,-.190),(43.,40.,.29))
 for y in (-7.92,-6.10):box('estate_drive','lane',(-.42,y,-.041),(28.7,1.69,.062))
 for s in (-1,1):
  x=s*8.01
  box('court_walk','lintel',(x,1.68,-.020),(.79,15.85,.064))
  box('court_walk','seal',(x+s*.399,1.68,.005),(.128,15.86,.091))
  for y in (-5.53,-3.22,-.91,1.40,3.71,6.02,8.33):
   box('court_walk','masonry',(x+s*.026,y,.024),(.737,.031,.023))
 # A stepped rear service lane has a kerb, worn apron and two independent
 # storage/maintenance bays. Y remains behind existing old shot ground edge.
 box('rear_walk','lintel',(0,-6.34,-.014),(26.55,.61,.077))
 box('rear_walk','seal',(0,-6.04,.024),(26.55,.121,.092))
 for x in (-9.8,-6.7,-3.7,-.84,2.1,5.02,8.0,11.0):
  box('rear_walk','masonry',(x,-6.355,.024),(.034,.533,.013))
 # Real volumes, repeated vertical facilities at metre scale; offset wings
 # form a street beyond the venue rather than a featureless perfect box.
 def wing(tag,span0,span1,coord,h,depth,facing,rows):
  node='wing_'+tag;center=(span0+span1)/2;wide=span1-span0
  along_y=tag[0] in ('w','e')
  def pos(x,y,z):return (y,x,z) if along_y else (x,y,z)
  def p(mat,x,y,z,dx,dy,dz):return box(node,mat,pos(x,y,z),(dy,dx,dz) if along_y else (dx,dy,dz))
  def panel(mat,x,y,z,w,h):
   # These panes are 10–26m away; model four physically spaced, real
   # recess surfaces without six invisible backs for every narrow bead.
   points=[pos(x-w/2,y,z-h/2),pos(x+w/2,y,z-h/2),pos(x+w/2,y,z+h/2),pos(x-w/2,y,z+h/2)]
   if (facing>0)!=along_y:points.reverse()
   m.quad(PREF+node,mat,*points)
  front=coord;core=front-facing*depth*.5
  p('wall',center,core,h*.5,wide,depth,h)
  p('masonry',center,front+facing*.036,.34,wide,.071,.68)
  p('lintel',center,front+facing*.049,.728,wide+.028,.098,.094)
  p('roof',center,core,h+.056,wide+.18,depth+.19,.144)
  p('faded_sill',center,front+facing*.04,h-.028,wide+.09,.15,.115)
  if h>4.65:p('lintel',center,front+facing*.044,3.125,wide+.018,.099,.072)
  count=max(3,round(wide/2.09));stride=wide/count
  for i in range(count):
   x=span0+stride*(i+.54)
   for j,z in enumerate(rows):
    winW=.87+.11*((i+j)%3);winH=1.04+.08*((i+2*j)%2)
    panel('seal',x,front+facing*.03,z,winW+.12,winH+.145)
    panel('green_glass' if (i+j)%3==0 else 'blue_glass',x,front+facing*.053,z,winW,winH)
    panel('wire',x-.115,front+facing*.084,z,.043,winH+.007)
    panel('wire',x,front+facing*.084,z+.15,winW+.018,.035)
    p('faded_sill',x,front+facing*.107,z-winH*.5-.043,winW+.21,.212,.071)
   if i in (0,count-1):
    x+=.75*stride*(1 if i==0 else -1)
    tube(node,'wire',pos(x,front+facing*.122,.19),pos(x,front+facing*.160,h-.10),.033,8)
  for side in (-1,1):
   p('lintel',center+side*(wide*.5-.034),front+facing*.066,h*.5,.089,.171,h-.06)
 # Physical directions selected from sampled real cameras. Keep the more
 # compact southwest elevations below the existing key's upper ray line.
 wing('s1',-13.84,-.64,-8.60,4.27,3.19,1,(1.72,3.32))
 wing('s2',-.94,13.69,-9.71,4.69,3.42,1,(1.73,3.51))
 wing('w1',-10.60,1.23,-10.90,5.16,3.33,1,(1.76,3.94))
 wing('w2',.97,13.50,-11.88,6.15,3.19,1,(1.77,3.68,5.14))
 wing('e1',-9.60,3.72,11.22,5.16,3.25,-1,(1.76,3.94))
 wing('e2',3.31,13.46,12.02,6.39,3.22,-1,(1.76,3.65,5.18))
 wing('n1',-13.24,-.58,10.43,6.77,3.21,-1,(1.87,3.71,5.34))
 wing('n2',-.82,13.36,11.45,7.23,3.55,-1,(1.82,3.72,5.49))
 for x,y,z in ((-6.64,-7.72,1.03),(4.48,-9.03,1.05)):
  # Far service facade: inset faces, rolled canopy edge, neutral facade
  # repairs. There is no narrative signage or near action clutter.
  box('utility_place','seal',(x,y,z),(2.47,.138,2.26))
  box('utility_place','door',(x,y+.074,z),(2.24,.088,2.10))
  for j in range(10):box('utility_place','wire',(x,y+.123,.225+j*.177),(2.17,.029,.021))
  box('utility_place','roof',(x,y+.163,2.19),(2.67,.66,.125))
  for xx in (x-1.11,x+1.11):
   box('utility_place','faded_sill',(xx,y+.168,1.08),(.092,.183,2.183))
  box('utility_place','lintel',(x,y+.451,.027),(2.65,.58,.119))
 for x,y,yaw in ((-8.46,-5.24,0),(-7.23,-5.37,0),(8.64,-4.88,0)):
  box('rear_bins','seal',(x,y,.38),(.65,.48,.76))
  box('rear_bins','door',(x,y,.771),(.718,.53,.092))
  box('rear_bins','wire',(x,y-.241,.42),(.626,.037,.113))
 for x,y,h in ((-8.28,7.85,3.02),(-9.18,7.01,2.92),(8.88,6.87,3.35),(8.67,-4.7,2.45)):
  tube('outer_trees','rust',(x,y,-.02),(x+.19,y+.08,h),.058,9)
  for j in range(2):
   sg=1 if j%2==0 else -1;z=h*(.52+.08*j);ex=x+sg*(.30+.13*j);ey=y+.12*(j-1)
   tube('outer_trees','rust',(x+.09,y,z),(ex,ey,z+.43),.022,7)
   m.quad(PREF+'outer_trees','leaves',(ex-.11,ey,z+.43),(ex+.10,ey,z+.43),(ex+sg*.21,ey-.13,z+.70),(ex+sg*.13,ey-.09,z+.64))
 return m


def info(raw):
 n=struct.unpack_from('<I',raw,12)[0];return json.loads(raw[20:20+n]),raw[28+n:]


def verify(source,done):
 a,x=info(source);b,y=info(done)
 assert x==y[:len(x)] and a['extensions']==b['extensions'] and a['extensionsUsed']==b['extensionsUsed']
 for key in ('nodes','meshes','materials','accessors','bufferViews','images','textures'):
  assert a[key]==b[key][:len(a[key])],key
 assert a['scenes'][0]['nodes']==b['scenes'][0]['nodes'][:len(a['scenes'][0]['nodes'])]
 new=b['nodes'][len(a['nodes']):];assert len(new)>=10 and all(n['name'].startswith(PREF) and 'mesh' in n for n in new)
 tri=sum(b['accessors'][p['indices']]['count']//3 for m in b['meshes'][len(a['meshes']):] for p in m['primitives'])
 assert len(done)-len(source)<650_000 and 1500<=tri<=6000,(tri,len(done)-len(source))
 assert len(b['images'])>=len(a['images'])+3
 return dict(newPrimitiveTriangles=tri,extraFileBytes=len(done)-len(source),existingGeometryPrefixBytes=len(x),lightingNodesByteExact=True)


def build(source,output,extra=None):
 with TemporaryDirectory(prefix='p52-e08-district-') as name:
  tmp=Path(name)/'extended.glb';district().emit(tmp)
  if extra:extra.write_bytes(tmp.read_bytes())
  base=source.read_bytes();combine_static(tmp,source)
  data=tmp.read_bytes();r=verify(base,data);output.write_bytes(data);return r


if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('output',type=Path);p.add_argument('--extra-preview',type=Path)
 u=p.parse_args();assert u.source.resolve()!=u.output.resolve(),'explicit isolated result required'
 print(json.dumps(build(u.source,u.output,u.extra_preview)))
