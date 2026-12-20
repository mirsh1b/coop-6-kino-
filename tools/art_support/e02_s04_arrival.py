"""Final E02.S04 pair: civic curb, grounded sign carriage and the previously shipped unbranded car.
Real wheel triangles are moved (never duplicated) into four measured rotating hubs. No new downloads.
"""
from pathlib import Path
import math,bpy,bmesh
from mathutils import Vector,Matrix
ROOT=Path(__file__).resolve().parents[2];V=ROOT/'assets/visual'
def mat(n,c):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*c,1);m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.74;return m
def mesh(name,vs,fs,m):
 d=bpy.data.meshes.new(name);d.from_pydata(vs,[],fs);d.materials.append(m);d.update();o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);return o
def box(k,x,y,z,w,d,h,m):
 v=[(x+i*w/2,y+j*d/2,z+l*h/2) for l in (-1,1) for j in (-1,1) for i in (-1,1)]
 return mesh(k,v,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],m)
def rod(k,a,b,r,m,n=12):
 a,b=Vector(a),Vector(b);t=(b-a).normalized();v=t.cross(Vector((0,0,1)) if abs(t.z)<.86 else Vector((.1,1,0))).normalized();w=t.cross(v)
 return mesh(k,[tuple(p+r*(math.cos(i*2*math.pi/n)*v+math.sin(i*2*math.pi/n)*w)) for p in (a,b) for i in range(n)], [list(reversed(range(n))),list(range(n,n*2))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m)
def join(k,ls):
 bpy.ops.object.select_all(action='DESELECT')
 for o in ls:o.select_set(True)
 bpy.context.view_layer.objects.active=ls[0];bpy.ops.object.join();o=bpy.context.object;o.name=k;return o
def build(seat):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(V/f'e02_s04_desk_{seat}.glb'))
 before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(V/'e04_road.glb'));par=next(o for o in set(bpy.data.objects)-before if o.name=='e04_car');keep={par,*par.children_recursive}
 # The approaching lane has real, UV-mapped shops and an apartment block beyond,
 # not an empty ground/sky boundary or repeated flat cards.
 for o in set(bpy.data.objects)-before:
  if o.name.startswith('backdrop_ext_market_'):
   keep.add(o);o.rotation_mode='XYZ';o.rotation_euler=(0,0,math.pi)
   o.location=((-5.55,0,-.025) if 'west_' in o.name else (-22.15,0,-.045))
   o.name='arrival_'+o.name
   if 'far_' in o.name and o.type=='MESH' and len(o.data.polygons)>9000:
    # Distant-only geometry. Keep the actual UV/materials, reduce tiny trims
    # before export instead of spending close-up skin budget on a roof 25m away.
    bpy.context.view_layer.objects.active=o;mod=o.modifiers.new('distance silhouette','DECIMATE');mod.ratio=.075
    bpy.ops.object.modifier_apply(modifier=mod.name)
 for o in set(bpy.data.objects)-before-keep:bpy.data.objects.remove(o,do_unlink=True)
 par.name='arrival_car';par.location=(0,0,0);par.rotation_mode='XYZ';par.rotation_euler=(0,0,-math.pi/2)
 # Importer's local car plane is x across seats, y front to rear. Preserve its
 # original materials and tire profile; relocate matching original faces.
 # The E04 parked export intentionally clipped ground-level wheel faces. A
 # rolling wheel exposes those faces, so restore its COMPLETE original ring
 # from the earlier shipped civic car, not a floating or duplicated overlay.
 before_tire=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(V/'set04.glb'));tire_import=set(bpy.data.objects)-before_tire
 full_rubber=next(o for o in tire_import if o.type=='MESH' and o.name.split('.')[0]=='set_rubber')
 for key,x,y in [('lf',-.87,-1.10),('lr',-.87,1.13),('rf',.87,-1.10),('rr',.87,1.13)]:
  pivot=Vector((x,y,.33));bits=[]
  for o in list(par.children):
   if o.type!='MESH' or not o.name.startswith('cab_part_'):continue
   bm=bmesh.new();bm.from_mesh(o.data);bm.faces.ensure_lookup_table();indices=[]
   for f in bm.faces:
    name=o.data.materials[f.material_index].name.lower()
    if not any(n in name for n in ('rubber','steel','darkmetal')):continue
    if all(abs((p.co-pivot).x)<.145 and math.hypot((p.co-pivot).y,(p.co-pivot).z)<.341 for p in f.verts):indices.append(f.index)
   if not indices:bm.free();continue
   ids=set(indices);other=bm.copy();other.faces.ensure_lookup_table();bmesh.ops.delete(other,geom=[f for f in other.faces if f.index not in ids],context='FACES');other.transform(Matrix.Translation(-pivot))
   d=bpy.data.meshes.new('hubgeometry');other.to_mesh(d);other.free()
   for m in o.data.materials:d.materials.append(m)
   if not all('rubber' in o.data.materials[f.material_index].name.lower() for f in bm.faces if f.index in ids):
    child=bpy.data.objects.new('hubbit',d);bpy.context.collection.objects.link(child);bits.append(child)
   bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.index in ids],context='FACES');bm.to_mesh(o.data);bm.free()
  source=bmesh.new();source.from_mesh(full_rubber.data);source.transform(full_rubber.matrix_world)
  bmesh.ops.delete(source,geom=[f for f in source.faces if not all(abs((p.co-pivot).x)<.145 and math.hypot((p.co-pivot).y,(p.co-pivot).z)<.341 for p in f.verts)],context='FACES')
  if not source.faces:raise RuntimeError('Complete original tire missing '+key)
  source.transform(Matrix.Translation(-pivot));d=bpy.data.meshes.new('full_tire');source.to_mesh(d);source.free()
  for m in full_rubber.data.materials:d.materials.append(m)
  item=bpy.data.objects.new('realrubber',d);bpy.context.collection.objects.link(item);bits.append(item)
  if not bits:raise RuntimeError('No real wheel triangles: '+key)
  wheel=join('arrival_hub_'+key,bits);wheel.parent=par;wheel.matrix_parent_inverse=Matrix.Identity(4);wheel.location=pivot
 for o in tire_import:bpy.data.objects.remove(o,do_unlink=True)
 steel=mat('s04_kerb_steel',(.17,.21,.20));rubber=mat('s04_castor_rubber',(.039,.042,.044));band=mat('s04_worn_white',(.63,.61,.54));road=mat('s04_salt_grit',(.18,.17,.16));wood=mat('s04_carriage',(.22,.19,.14))
 k='arrival_line';bits=[]
 for j in range(13):
  y=-3.05+j*.172;bits.append(box(k,-1.65+.005*math.sin(1.7*j),y,.006,.136-.006*(j%3),.172,.006,band))
  if j%2==0:bits.append(box(k,-1.68,y+.022,.010,.023,.025,.002,road))
 join(k,bits)
 k='arrival_stand';bits=[box(k,0,0,.159,.59,.32,.052,wood)]
 for x in (-.232,.232):
  for y in (-.123,.123):
   bits.extend([rod(k,(x-.026,y,.071),(x+.026,y,.071),.068,rubber,20),rod(k,(x-.044,y,.072),(x+.044,y,.072),.017,steel,12),box(k,x,y,.113,.082,.026,.057,steel)])
  bits.extend([rod(k,(x,.03,.175),(x,.03,.80),.016,steel),rod(k,(x,.112,.166),(x,.03,.40),.013,steel)])
 bits.extend([rod(k,(-.232,.03,.799),(.232,.03,.799),.017,steel),rod(k,(-.15,.053,.808),(.15,.053,.808),.019,rubber)])
 join(k,bits)
 bpy.ops.export_scene.gltf(filepath=str(V/f'e02_s04_arrival_{seat}.glb'),export_format='GLB',export_animations=False,export_cameras=False,export_lights=False)
for seat in 'dv':build(seat)
