"""Public receiving square and role-local details, built on the prior actual street set. Blender Z-up metres.
Base export: blender -b -t 2 -P tools/art_support/e02_s03_props.py [-- SOURCE_ROOT]
Then, from the project directory with Python + Pillow:
PATROL_ASPHALT_SOURCE=/path/to/three/pinned/maps python tools/art_support/e02_street_depth.py
The second pass embeds the local offline district dressing. Exact CC0 sources: art/sources/e02-street-asphalt.json.
"""
from pathlib import Path
import math,sys,struct,json
import bpy
from mathutils import Vector
from math import sin,cos,pi
ROOT=Path(__file__).resolve().parents[2];SRC=Path(next((a for a in sys.argv[sys.argv.index('--')+1:] if not a.startswith('--')),str(ROOT))).resolve() if '--' in sys.argv else ROOT
def palette():
 out={}
 for name,col,rough,metal,e in [
 ('soot','363833',.78,0,0),('wetcanvas','56594e',.57,0,0),('undyed','a39579',.81,0,0),('tape','e6cb81',.59,0,0),('clasp','a99c71',.33,.71,0),
 ('post','586867',.42,.51,0),('zinc','87948b',.40,.61,0),('mark','d4bd73',.62,0,0),('lamp','e6d5aa',.33,.03,1.5),('table','85958c',.67,.08,0),('plank','887053',.86,0,0),('paper','bcb6a2',.84,0,0),('graphite','464951',.68,.1,0),
 ('phone','272b2c',.5,.15,0),('glass','60797c',.20,.28,0),('rag','81949a',.91,0,0),('green','627b70',.63,.19,0),('ink','6f7169',.85,0,0)]:
  rgb=[int(col[i:i+2],16)/255 for i in [0,2,4]];c=[x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4 for x in rgb]+[1];m=bpy.data.materials.new('S03_'+name);m.diffuse_color=c;m.use_nodes=True;bs=m.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=c;bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
  if e:bs.inputs['Emission Color'].default_value=c;bs.inputs['Emission Strength'].default_value=e
  out[name]=m
 return out
piv={'sq_wrap':(0,0,0),'sq_buckle':(0,0,0),'sq_arrow':(0,0,0),'sq_lift':(1.87,2.05,.728),'sq_post':(0,0,0),'sq_board':(1.21,2.92,.98),'sq_hatch':(2.45,2.03,1.18),
     'sq_far_window':(.86,3.407,1.66),'sq_map':(-.10,3.38,1.49),'sq_display':(.45,3.53,1.83),'sq_pen':(.98,1.41,1.0),'sq_phone_d':(.97,1.41,1.13),'sq_phone_v':(2.36,1.70,1.15),'sq_wipe':(2.39,1.72,1.12)}
def mesh(k,pts,faces,mat,smooth=False):
 data=bpy.data.meshes.new(k);base=piv[k];data.from_pydata([tuple(a-base[j] for j,a in enumerate(pt)) for pt in pts],[],faces);data.materials.append(mats[mat]);data.update();ob=bpy.data.objects.new(k+'_s03part',data);bpy.context.collection.objects.link(ob);ob.location=base
 if smooth:
  for f in data.polygons:f.use_smooth=True
 buckets.setdefault(k,[]).append(ob);return ob
def box(k,p,d,mat,yaw=0):
 x,y,z=p;a,b,c=[q*.5 for q in d];s,cs=sin(yaw),cos(yaw);v=[(x+cs*i-s*j,y+s*i+cs*j,z+h) for i,j,h in [(-a,-b,-c),(a,-b,-c),(a,b,-c),(-a,b,-c),(-a,-b,c),(a,-b,c),(a,b,c),(-a,b,c)]]
 return mesh(k,v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)
def rod(k,A,B,r,mat,n=10):
 t=(Vector(B)-Vector(A)).normalized();v=t.cross(Vector((0,0,1)) if abs(t.z)<.88 else Vector((.1,1,0))).normalized();w=t.cross(v).normalized();a,b=Vector(A),Vector(B);pts=[tuple(q+r*(cos(i*2*pi/n)*v+sin(i*2*pi/n)*w)) for q in (a,b) for i in range(n)]
 return mesh(k,pts,[tuple(reversed(range(n))),tuple(range(n,2*n)),*[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]],mat,True)
def make(seat,place):
 global mats,buckets
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete();mats=palette();buckets={}
 bpy.ops.import_scene.gltf(filepath=str(SRC/('assets/visual/e02_street_'+seat+'.glb')))
 whitelist={'street_driver','street_cover','street_hub_lf','street_hub_lr','street_hub_rf','street_hub_rr'}
 if place=='square':
  for o in list(bpy.context.scene.objects):
   if o.name not in whitelist:bpy.data.objects.remove(o,do_unlink=True)
 # An original wet cover over the NEAR arm, not an implausible sheet wrapped around the entire red chair.
 # Relative origin is the centre of its loose band, based on the chair's physically translated root.
 k='sq_wrap';vs=[];faces=[]
 for j in range(13):
  u=(j-6)/6
  for i in range(13):
   v=(i-6)/6;h=.009*(1-v*v)-.065*max(0,abs(v)-.68)/.32+.0025*sin(v*9+u*5)*(abs(v)+.2)
   vs.append((.087*v,.136*u,h))
 for j in range(12):
  for i in range(12):ix=j*13+i;faces.append((ix,ix+1,ix+14,ix+13))
 mesh(k,vs,faces,'wetcanvas',True)
 for s in (-1,1):
  for j in range(16):
   y=(j-7.5)*.016;rod(k,(s*.075,y,-.031),(s*.075,y+.006,-.030),.0014,'undyed',5)
 box(k,(0,-.013,.011),(.146,.030,.0035),'soot')
 k='sq_buckle';xx,yy,zz=0,0,0
 for i in range(16):
  a0=i*2*pi/16;b0=(i+1)*2*pi/16
  if i not in (2,3):rod(k,(.029*cos(a0),.005*sin(a0),.041*sin(a0)),(.029*cos(b0),.005*sin(b0),.041*sin(b0)),.0043,'clasp',9)
 rod(k,(.023,0,.027),(.002,.005,.041),.0032,'zinc',9);rod(k,(-.018,0,-.030),(-.012,0,-.047),.005,'soot')
 if seat=='d' and place=='square':
  rod('sq_arrow',(-.036,0,0),(.030,0,0),.004,'tape',6);rod('sq_arrow',(.032,0,0),(.013,-.012,0),.0035,'tape',6);rod('sq_arrow',(.032,0,0),(.014,.012,0),.0035,'tape',6)
 if place=='square':
  # A separate public weather canopy for collection, with rain gutter and visible downpipe. No tactical geometry.
  k='sq_post'
  for x in (.12,3.02):
   for y in (2.76,3.38):box(k,(x,y,1.35),(.042,.051,2.70),'post');box(k,(x,y,.045),(.138,.134,.09),'zinc')
   rod(k,(x,2.04,2.68),(x,3.40,2.76),.030,'post');rod(k,(x,2.75,2.31),(x,2.13,2.68),.022,'post')
  for i in range(29):
   x=.03+i*.108;mesh(k,[(x,2.0,2.69),(x+.055,2.0,2.709),(x+.108,2.0,2.692),(x,3.45,2.77),(x+.055,3.45,2.794),(x+.108,3.45,2.774)],[(0,1,4,3),(1,2,5,4)],'zinc')
  rod(k,(-.02,2.015,2.667),(3.17,2.015,2.661),.033,'post',12);rod(k,(3.13,2.0,2.66),(3.13,2.1,2.45),.031,'post')
  for x in (.66,2.48):box(k,(x,2.60,2.67),(.46,.13,.048),'post');box(k,(x,2.59,2.638),(.425,.093,.017),'lamp')
  # Working level tail platform stays beside rear bed; no cargo is lowered through the chassis or the pavement.
  k='sq_lift';x,y,z=piv[k];box(k,(x,y,z-.036),(1.24,1.38,.072),'zinc')
  for i in range(12):box(k,(x+(i-5.5)*.099,y,z+.004),(.014,1.30,.008),'post')
  for sg in (-1,1):
   box(k,(x,y+sg*.663,z+.010),(1.22,.037,.020),'mark');rod(k,(x-.54,y+sg*.57,z-.065),(x+.52,y+sg*.57,z-.065),.035,'post')
  # The filled sheet and theatre cart remain distinct from the loose plank being carried to a dry shelf.
  k='sq_board';x,y,z=piv[k];box(k,(x,y,z),(.88,.16,.054),'plank');box(k,(x+.03,y-.08,z),(.47,.005,.013),'undyed')
  k='sq_hatch';x,y,z=piv[k];box(k,(x,y,z),(.055,1.25,.49),'green');rod(k,(x-.041,y-.42,z+.05),(x-.041,y-.20,z+.05),.012,'clasp')
  k='sq_pen';x,y,z=piv[k];rod(k,(x-.067,y,z),(x+.059,y,z),.006,'graphite');rod(k,(x+.059,y,z),(x+.072,y,z),.0025,'zinc')
  if seat=='v':
   k='sq_map';x,y,z=piv[k];box(k,(x,y,z),(1.07,.043,.62),'post');box(k,(x,y-.024,z),(1.01,.012,.565),'paper')
   for j in (-1,1):
    for i in (-1,1):box(k,(x+.26*j+.074*i,y-.039,z),(.011,.005,.225),'green')
    box(k,(x+.26*j,y-.039,z+.105),(.155,.006,.014),'green');box(k,(x+.26*j+.047,y-.040,z-.013),(.019,.006,.018),'clasp')
    for n in range(4):box(k,(x+.22*j,y-.039,z-.166-n*.010),(.19-.015*n,.005,.004),'ink')
   k='sq_display';x,y,z=piv[k];box(k,(x,y,z),(.41,.036,.16),'phone');box(k,(x,y-.021,z),(.37,.005,.12),'glass')
   for j in range(4):box(k,(x-.11+j*.068,y-.03,z+.018*cos(j)),(.044,.005,.006),'mark')
   # An actual recessed window on the opaque masonry return, beside rather than
   # over the map. Layered sill, inner dark recess, coloured panes and beads
   # create optical depth from the other end of the square.
   k='sq_far_window';cx,cy,cz=.86,3.407,1.66
   box(k,(cx,cy,cz),(.59,.072,.46),'post')
   box(k,(cx,cy-.039,cz),(.518,.010,.379),'soot')
   for j in (-1,1):
    for h in (-1,1):
     xx=cx+.127*j;zz=cz+.091*h;box(k,(xx,cy-.046,zz),(.237,.008,.163),'glass')
     # Dim interior reveal at the upper edge and a wet pane reflection.
     box(k,(xx,cy-.051,zz+.066),(.202,.003,.012),'green')
     rod(k,(xx-.061,cy-.053,zz-.025),(xx-.018,cy-.053,zz+.034),.0025,'zinc',6)
   for xx in (cx-.268,cx,cx+.268):box(k,(xx,cy-.064,cz),(.021,.040,.413),'green')
   for zz in (cz-.207,cz,cz+.207):box(k,(cx,cy-.063,zz),(.55,.039,.020),'green')
   box(k,(cx,cy-.068,cz-.229),(.665,.153,.033),'zinc');box(k,(cx,cy-.080,cz+.238),(.63,.149,.034),'post')
   k='sq_wipe';x,y,z=piv[k];mesh(k,[(x-.068,y-.043,z),(x+.074,y-.049,z+.008),(x+.066,y+.043,z+.012),(x-.076,y+.051,z+.002)],[(0,1,2,3)],'rag')
  k='sq_phone_'+seat;x,y,z=piv[k];box(k,(x,y,z),(.074,.015,.142),'phone');box(k,(x,y-.009,z),(.064,.002,.121),'glass')
  rod(k,(x-.012,y-.012,z-.059),(x+.008,y-.012,z-.059),.0017,'zinc',6)
 for k,objs in buckets.items():
  bpy.ops.object.select_all(action='DESELECT')
  for obj in objs:obj.select_set(True)
  bpy.context.view_layer.objects.active=objs[0];bpy.ops.object.join();o=bpy.context.object;o.name=k
  bpy.context.scene.cursor.location=piv[k];bpy.ops.object.origin_set(type='ORIGIN_CURSOR',center='MEDIAN')
 dest=ROOT/('assets/visual/e02_s03_'+place+'_'+seat+'.glb')
 bpy.ops.export_scene.gltf(filepath=str(dest),export_format='GLB',export_animations=False,export_cameras=False,export_lights=False,export_yup=True,export_extras=False)
 if place=='street':
  sys.path.insert(0,str(ROOT/'tools/art_support'))
  from e02_street_surround import append_street
  append_street(dest,ROOT/'assets/visual/e02_s01_city_context.glb')
 print(place,seat,dest.stat().st_size)
if '--v-square-only' in sys.argv:make('v','square')
else:
 for pl in ('street','square'):
  for seat in ('d','v'):make(seat,pl)
(ROOT/'art/support/e02_s03_pivots.json').write_text(json.dumps(piv,indent=2)+'\n')
