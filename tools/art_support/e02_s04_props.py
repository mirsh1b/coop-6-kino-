"""Role-local receiving-room dressing. blender -b -t 2 -P tools/art_support/e02_s04_props.py
Earlier staging geometry is reused in metres; the moving objects below have their own pivots.
"""
from pathlib import Path
import math
import bpy
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2];V=ROOT/'assets'/'visual'
def mat(n,c,rough=.7,metal=0):
 m=bpy.data.materials.new(n);rgb=tuple(int(c[j:j+2],16)/255 for j in (0,2,4));d=tuple(s/12.92 if s<.04045 else ((s+.055)/1.055)**2.4 for s in rgb)+(1,)
 m.diffuse_color=d;m.use_nodes=True;g=m.node_tree.nodes.get('Principled BSDF');g.inputs['Base Color'].default_value=d;g.inputs['Roughness'].default_value=rough;g.inputs['Metallic'].default_value=metal;return m
def mesh(name,v,f,m):
 d=bpy.data.meshes.new(name);d.from_pydata(v,[],f);d.materials.append(M[m]);d.update();o=bpy.data.objects.new(name+'_part',d);bpy.context.collection.objects.link(o);parts.setdefault(name,[]).append(o);return o
def box(k,x,y,z,w,d,h,m):
 a,b,c=w/2,d/2,h/2
 return mesh(k,[(x+dx,y+dy,z+dz) for dx,dy,dz in [(-a,-b,-c),(a,-b,-c),(a,b,-c),(-a,b,-c),(-a,-b,c),(a,-b,c),(a,b,c),(-a,b,c)]],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
def rod(k,a,b,r,m,n=10):
 x,y=Vector(a),Vector(b);axis=(y-x).normalized();v=axis.cross(Vector((0,0,1)) if abs(axis.z)<.82 else Vector((.1,1,0))).normalized();w=axis.cross(v)
 return mesh(k,[tuple(q+r*(math.cos(2*math.pi*i/n)*v+math.sin(2*math.pi*i/n)*w)) for q in (x,y) for i in range(n)], [list(reversed(range(n))),list(range(n,n*2))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m)
def letters(k,body,x,y,z,size,m,align='CENTER'):
 c=bpy.data.curves.new('print','FONT');c.body=body;c.size=size;c.align_x=align;c.font=font;c.resolution_u=3
 o=bpy.data.objects.new('ink',c);bpy.context.collection.objects.link(o);o.data.materials.append(M[m]);o.location=(x,y,z)
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH');parts.setdefault(k,[]).append(o)
def import_only(p,keep=None):
 old=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(p))
 if keep:
  for o in set(bpy.data.objects)-old:
   if o.name not in keep:bpy.data.objects.remove(o,do_unlink=True)
def dress(seat):
 global M,parts,font
 bpy.ops.wm.read_factory_settings(use_empty=True);parts={}
 font=bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
 for p in (V/('e02_s03_square_'+seat+'.glb'),):import_only(p)
 import_only(V/('e02_street_'+seat+'.glb'),{'street_bus'})
 M={n:mat('s04_'+n,c,r,mt) for n,c,r,mt in [('paper','d3c3a1',.84,0),('edge','91846a',.89,0),('ink','4e5455',.89,0),('dry','6c6555',.76,0),('oak','937c64',.71,0),('steel','8a9591',.41,.63),('paint','827a5b',.66,.08),('rubber','454647',.89,0),('teal','697c71',.72,0),('pencil','5d5552',.84,0)]}
 # Real low shutter-side shelf with steel brackets. It supports the prior plank
 # exactly where the two porters last held it in the previous view.
 k='room_fittings'
 box(k,.65,3.10,.944,1.12,.39,.052,'oak')
 for xx in (.16,1.12):
  box(k,xx,3.255,.764,.032,.041,.32,'steel');rod(k,(xx,2.965,.910),(xx,3.255,.643),.014,'steel')
 # The freestanding rear uprights end at the ground, not in thin air.
 for xx in (.16,1.12):box(k,xx,3.25,.466,.044,.052,.932,'steel')
 for j in range(5):box(k,.35+j*.115,2.903,.949,.042,.005,.009,'edge')
 # Ordinary municipal stop rail, in front of the bus but clear of the cargo lane.
 for xx in (5.66,6.86,8.06):box(k,xx,1.025,.48,.052,.064,.96,'steel');box(k,xx,1.025,.04,.16,.15,.08,'rubber')
 for zz in (.46,.92):rod(k,(5.66,1.025,zz),(8.06,1.025,zz),.027,'steel',16)
 # A dry threshold strip spans only the 10 cm reception rise. No teleportation between floor levels.
 mesh(k,[(1.24,2.98,.004),(2.20,2.98,.004),(2.20,3.55,.105),(1.24,3.55,.105),
         (1.24,3.55,.004),(2.20,3.55,.004)],[(0,1,2,3),(3,2,5,4),(4,0,3),(1,5,2)],'rubber')
 for j in range(5):
  yy=3.10+j*.08;zz=.004+(yy-2.98)*.101/.57;mesh(k,[(1.25,yy,zz+.001),(2.19,yy,zz+.001),(2.19,yy+.010,zz+.003),(1.25,yy+.010,zz+.003)],[(0,1,2,3)],'steel')
 # Real folded cover and a separate hand-stretched shape key: same topology, no
 # popping a second cloth into view. Vertex coordinates stay chair-local.
 k='room_cover'
 profile=[(-.40,.33),(-.32,.57),(-.15,.66),(.00,.698),(.14,.75),(.20,1.12),(.23,1.332),(.30,1.33),(.35,1.06),(.38,.62)]
 folded=[];spread=[];faces=[]
 for j,(yy,base) in enumerate(profile):
  v=j/(len(profile)-1)
  for i in range(19):
   u=(i-9)/9;folded.append((-.022+.34*u,-.034+(v-.5)*.112,.637+.067*abs(u)**1.4+.006*math.sin(13*u+3*v)+.003*math.cos(17*v)))
   edge=max(0,(abs(u)-.74)/.26);sidefall=(.19+.13*max(0,(base-.7)))
   spread.append((.423*u+.010*math.sin(5*v+u)*edge,yy+.005*math.sin(3*u+5*v),base-sidefall*edge+.010*math.sin(17*u+v)*math.sin(3*v)))
   if i<18 and j<len(profile)-1:
    a=j*19+i;faces.append((a,a+1,a+20,a+19))
 o=mesh(k,folded,faces,'teal');o.name=k;parts.pop(k)
 o.shape_key_add(name='Basis');sk=o.shape_key_add(name='spread')
 for i,pt in enumerate(spread):sk.data[i].co=pt
 for face in o.data.polygons:face.use_smooth=True
 # Stub (common silhouette; only Denis has the book stamp). No invented plot number.
 k='room_stub';x=y=z=0
 mesh(k,[(-.095,-.057,0),(.085,-.057,0),(.093,-.050,.002),(.095,.052,.004),(.082,.057,.006),(-.088,.057,.002)],[(0,1,2,3,4,5),(5,4,3,2,1,0)],'paper')
 for j in range(9):box(k,-.080+j*.019,-.044,.0018,.009,.0015,.0008,'edge')
 if seat=='d':
  letters(k,'РЕМОНТ',0,.014,.006,.026,'ink');letters(k,'КНИГА №',-.026,-.017,.005,.016,'ink')
  # Oblique worn twin bars. Identical seal on the public book cover below.
  for xx,hh in ((.025,.011),(.032,.014),(.044,.010),(.050,.012)):box(k,xx,-.012,.006,.0024,hh,.001,'pencil')
  box(k,.043,-.014,.007,.031,.003,.001,'edge')
 # Matching inventory seal: tells the two physical objects apart without a new story numeral.
 k='room_book';box(k,2.94,4.78,1.202,.185,.25,.034,'teal');box(k,2.94,4.78,1.218,.17,.231,.008,'paper');box(k,2.94,4.78,1.225,.185,.25,.007,'teal')
 if seat=='d':
  letters(k,'КНИГА',2.94,4.80,1.230,.020,'paper')
  for xx,hh in ((.025,.011),(.032,.014),(.044,.010),(.050,.012)):box(k,2.907+xx,4.748,1.230,.0024,hh,.001,'paper')
 # Delivery docket for next take. Denis has only a blank reverse.
 k='room_docket';box(k,0,0,0,.189,.255,.002,'paper');box(k,-.081,0,.0016,.003,.226,.001,'edge')
 if seat=='v':
  letters(k,'НАПРАВЛЕНИЕ',0,.080,.0022,.020,'ink');letters(k,'ДОСТАВЛЕН',-.006,.039,.0022,.015,'ink')
  letters(k,'ПРИЧИНА',-.032,-.029,.0022,.013,'ink')
  for yy in (.015,-.05,-.077):box(k,.009,yy,.0025,.140,.0015,.001,'ink')
 k='room_clipboard';box(k,0,0,-.007,.214,.279,.013,'oak');box(k,0,.119,.004,.079,.031,.009,'steel')
 for xx in (-.03,.03):box(k,xx,.119,.010,.007,.012,.003,'rubber')
 k='room_crate';box(k,0,0,.018,.42,.33,.036,'dry')
 for xx in (-.20,.20):box(k,xx,0,.141,.02,.33,.246,'oak')
 for yy in (-.156,.156):
  box(k,0,yy,.098,.40,.018,.164,'oak')
  for xx in (-.14,.14):box(k,xx,yy,.203,.12,.018,.042,'oak')
  box(k,0,yy,.247,.40,.018,.042,'oak')
 for k,os in parts.items():
  bpy.ops.object.select_all(action='DESELECT')
  for o in os:o.select_set(True)
  bpy.context.view_layer.objects.active=os[0];bpy.ops.object.join();o=bpy.context.object;o.name=k
  bpy.context.scene.cursor.location=(0,0,0);bpy.ops.object.origin_set(type='ORIGIN_CURSOR',center='MEDIAN')
 dest=V/('e02_s04_room_'+seat+'.glb');bpy.ops.export_scene.gltf(filepath=str(dest),export_format='GLB',export_animations=False,export_cameras=False,export_lights=False)
 print('built',dest.name,dest.stat().st_size)
for seat in 'dv':dress(seat)
