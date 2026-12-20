"""E02.S04K/R: moving original car door, partial wind-down, real foreground watch and distant opening-hours sign.
Both role layers share neutral geometry; the private graphics exist only in the appropriate GLB.
"""
from pathlib import Path
import math,bpy
from mathutils import Vector,Matrix
ROOT=Path(__file__).resolve().parents[2];V=ROOT/'assets/visual'
def mat(n,c,rough=.7,metal=0):
 m=bpy.data.materials.new('decision_'+n);m.diffuse_color=(*c,1);m.use_nodes=True;s=m.node_tree.nodes['Principled BSDF'];s.inputs['Base Color'].default_value=(*c,1);s.inputs['Roughness'].default_value=rough;s.inputs['Metallic'].default_value=metal;return m
def mesh(name,vs,fs,m):
 d=bpy.data.meshes.new(name);d.from_pydata(vs,[],fs);d.materials.append(m);d.update();o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);return o
def box(k,x,y,z,w,d,h,m):
 v=[(x+i*w/2,y+j*d/2,z+l*h/2) for l in (-1,1) for j in (-1,1) for i in (-1,1)]
 return mesh(k,v,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],m)
def rod(k,a,b,r,m,n=10):
 a,b=Vector(a),Vector(b);t=(b-a).normalized();v=t.cross(Vector((0,0,1)) if abs(t.z)<.86 else Vector((.1,1,0))).normalized();w=t.cross(v)
 return mesh(k,[tuple(p+r*(math.cos(i*2*math.pi/n)*v+math.sin(i*2*math.pi/n)*w)) for p in (a,b) for i in range(n)], [list(reversed(range(n))),list(range(n,n*2))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m)
def join(k,ls):
 bpy.ops.object.select_all(action='DESELECT')
 for o in ls:o.select_set(True)
 bpy.context.view_layer.objects.active=ls[0];bpy.ops.object.join();o=bpy.context.object;o.name=k
 bpy.context.scene.cursor.location=(0,0,0);bpy.ops.object.origin_set(type='ORIGIN_CURSOR',center='MEDIAN');return o
def letters(k,s,x,y,z,size,m,face=False):
 f=bpy.data.curves.new('print','FONT');f.body=s;f.size=size;f.align_x='CENTER';f.font=font;f.resolution_u=3
 o=bpy.data.objects.new('ink',f);bpy.context.collection.objects.link(o);o.data.materials.append(m);o.location=(x,y,z)
 if face:o.rotation_euler.x=math.pi/2
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH');return o
def build(seat):
 global font
 import bmesh
 bpy.ops.wm.read_factory_settings(use_empty=True);font=bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
 bpy.ops.import_scene.gltf(filepath=str(V/f'e02_s04_arrival_{seat}.glb'));car=bpy.data.objects['arrival_car']
 # Old road shell baked its doors into two material groups. Delete BOTH cold pieces
 # before attaching the two complete original hinged leaves at their proper axle.
 for k in ('cab_part_3','cab_part_5'):bpy.data.objects.remove(bpy.data.objects[k],do_unlink=True)
 before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(V/'set04.glb'));fresh=set(bpy.data.objects)-before
 doors={}
 for o in fresh:
  if o.name.split('.')[0] in ('leftdoor','rightdoor') and o.type=='MESH':doors[o.name.split('.')[0]]=o
 assert set(doors)=={'leftdoor','rightdoor'}
 for o in fresh-set(doors.values()):bpy.data.objects.remove(o,do_unlink=True)
 for side,door in doors.items():
  hinge=door.matrix_world.copy();door.parent=car;door.matrix_parent_inverse=Matrix.Identity(4);door.matrix_basis=hinge;door.name='decision_'+side
  # The left-side glass is a real separate sliding surface; open aperture is not
  # a translucent fake with the closed original windshield still behind it.
  if side=='leftdoor':
   bm=bmesh.new();bm.from_mesh(door.data);idxs=set(f.index for f in bm.faces if 'clear_glass' in door.data.materials[f.material_index].name.lower());assert idxs
   wind=bm.copy();wind.faces.ensure_lookup_table();bmesh.ops.delete(wind,geom=[f for f in wind.faces if f.index not in idxs],context='FACES')
   d=bpy.data.meshes.new('winddown');wind.to_mesh(d);wind.free()
   for m in door.data.materials:d.materials.append(m)
   win=bpy.data.objects.new('decision_pane',d);bpy.context.collection.objects.link(win);win.parent=door;win.matrix_basis=Matrix.Identity(4)
   bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.index in idxs],context='FACES');bm.to_mesh(door.data);bm.free()
 ink=mat('ink',(.043,.047,.048));steel=mat('steel',(.28,.29,.26),.34,.66);band=mat('watchband',(.09,.065,.044));dial=mat('dial',(.61,.60,.48));rain=mat('rain',(.25,.36,.33),.31);paper=mat('paper',(.68,.62,.47));green=mat('green',(.13,.25,.19));bright=mat('signpaint',(.67,.68,.51))
 # Tube lies along the GLB bone +Y (Blender local +Z). Twenty-four sides,
 # an actual buckle and overlaid watch face; counter-shot gets no private dial.
 k='decision_watch';bits=[];r=.043
 for i in range(28):
  a=i*2*math.pi/28;b=(i+1)*2*math.pi/28
  bits.append(mesh(k,[(r*math.cos(th),r*.77*math.sin(th),z) for z in (-.011,.011) for th in (a,b)],[(0,1,3,2),(2,3,1,0)],band))
 for j in range(7):
  x=.016*math.cos(j*2.2);bits.append(box(k,x,.032,.006,.003,.002,.003,steel))
 bits.append(box(k,0,-.035,0,.052,.010,.047,steel))
 if seat=='d':
  bits.append(box(k,0,-.042,0,.046,.006,.042,dial))
  for i in range(12):
   th=2*math.pi*i/12;bits.append(rod(k,(.017*math.sin(th),-.046,.017*math.cos(th)),(.019*math.sin(th),-.046,.019*math.cos(th)),.001,ink,6))
  bits.append(rod(k,(0,-.047,0),(.009,-.047,.008),.0014,ink,6));bits.append(rod(k,(0,-.048,0),(-.012,-.048,.002),.001,ink,6))
 w=join(k,bits)
 if seat=='d':
  # Tick hand has a keyed physical shape; do not rotate the entire band on a forearm.
  k='decision_tick';l=.017;a=-.66;b=a+math.pi/30
  tip=lambda q:(math.sin(q)*l,-.049,math.cos(q)*l)
  hand=mesh(k,[(-.0008,-.049,0),(.0008,-.049,0),tip(a)],[(0,1,2),(2,1,0)],ink)
  hand.shape_key_add(name='Basis');sk=hand.shape_key_add(name='tick');sk.data[2].co=tip(b)
 # A backed note is handled on both sides; no new number or new branch assertion is introduced.
 k='decision_note';bits=[box(k,0,0,0,.192,.105,.002,paper),box(k,-.076,0,.0013,.003,.083,.001,steel)]
 if seat=='d':
  bits.extend([letters(k,'ВРЕМЯ',-.034,.009,.0018,.017,ink),box(k,.008,-.020,.0018,.140,.0015,.001,ink)])
  # Existing truck time and this note are not asserted to be the same.
  # Short, overlapping pen marks give the line handwriting without fabricating a timestamp.
  for a,b in [((.007,.010),(.018,.014)),((.018,.014),(.015,.006)),((.023,.008),(.032,.015)),((.032,.015),(.030,.010)),((.038,.009),(.047,.011)),((.047,.011),(.055,.014))]:
   bits.append(rod(k,(a[0],a[1],.0023),(b[0],b[1],.0023),.0008,ink,6))
 join(k,bits)
 if seat=='d':
  k='decision_drops';bits=[]
  for x,y,r in ((-.056,.031,.009),(-.042,.029,.006),(-.050,.019,.004),(.069,-.040,.003)):
   pts=[(x+math.cos(i*math.pi/6)*r,y+math.sin(i*math.pi/6)*r*.77,.0026) for i in range(12)]
   bits.append(mesh(k,pts,[tuple(range(12))],rain))
  join(k,bits)
 # The sign belongs to the physically opened receiving-room leaf, NOT the civic car.
 # A small blade bracket fixed at the door's hinge lets both sides read it from the pavement.
 k='decision_open_sign';bits=[box(k,0,0,0,.31,.025,.17,green)]
 for x in (-.126,.126):bits.append(rod(k,(x,0,.083),(x,0,.137),.0025,steel,8))
 bits.append(rod(k,(-.161,0,.136),(.162,0,.136),.005,steel,10))
 bits.extend([rod(k,(.131,0,.136),(.28,.044,.136),.008,steel,10),box(k,.280,.045,.138,.025,.048,.077,steel)])
 if seat=='v':
  bits.extend([letters(k,'ПРИЁМ',0,-.014,.016,.031,bright,True),letters(k,'ОТКРЫТ',0,-.014,-.044,.037,bright,True)])
 join(k,bits)
 bpy.ops.export_scene.gltf(filepath=str(V/f'e02_s04_decision_{seat}.glb'),export_format='GLB',export_animations=False,export_cameras=False,export_lights=False)
if __name__=='__main__':
 for s in 'dv':build(s)
