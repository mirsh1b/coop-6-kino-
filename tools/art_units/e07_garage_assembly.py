"""Blender: put the neutral car in E07 and separate the physical wheel hubs.
Then run python tools/art_units/e07_garage_surfaces.py for the final room.
"""
from pathlib import Path
import math,bpy,bmesh
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2];V=ROOT/'assets/visual'
def load(p):
 b=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(V/p),import_pack_images=True)
 return sorted(set(bpy.data.objects)-b,key=lambda o:o.name)
def crop(o,law):
 mw=o.matrix_world.copy();bm=bmesh.new();bm.from_mesh(o.data);keep={f for f in bm.faces if all(law(mw@v.co) for v in f.verts)}
 if not keep:bm.free();return False
 bmesh.ops.delete(bm,geom=[f for f in bm.faces if f not in keep],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update();return True
bpy.ops.wm.read_factory_settings(use_empty=True)
bay=load('e07_garage_bay.glb')
base=load('set04.glb');origin=bpy.data.objects.new('garage_car',None);bpy.context.collection.objects.link(origin)
def wheel(x,y,z):
 for j,cx in enumerate((-.87,.87)):
  for k,cy in enumerate((-1.10,1.13)):
   if abs(x-cx)<.145 and (y-cy)**2+(z-.33)**2<.34**2:return 2*j+k
 return None
wheel_nodes=[]
for j,cx in enumerate((-.87,.87)):
 for k,cy in enumerate((-1.10,1.13)):
  i=2*j+k;o=bpy.data.objects.new(f'garage_wheel{i}',None);bpy.context.collection.objects.link(o);o.parent=origin;o.location=(cx,cy,.33);wheel_nodes.append(o)
bpy.context.view_layer.update()
for o in base:
 if o.type!='MESH' or o.name in ('logbook','flask','foilcloth','waterdrop','set_markerblue') or not crop(o,lambda q:abs(q.x)<=1.18 and abs(q.y)<=2.02 and -.012<q.z<1.468):
  bpy.data.objects.remove(o,do_unlink=True);continue
 if o.name in ('set_rubber','set_steel','set_darkmetal'):
  for i,w in enumerate(wheel_nodes):
   ob=o.copy();ob.data=o.data.copy();bpy.context.collection.objects.link(ob)
   if not crop(ob,lambda p:wheel(*p)==i):
    bpy.data.objects.remove(ob,do_unlink=True);continue
   ob.name=f'garage_rotating_{i}_{o.name}';mat=ob.matrix_world.copy();ob.parent=w;ob.matrix_parent_inverse=w.matrix_world.inverted();ob.matrix_world=mat
  if not crop(o,lambda p:wheel(*p) is None):
   bpy.data.objects.remove(o,do_unlink=True);continue
 m=o.matrix_world.copy();o.parent=origin;o.matrix_world=m;o.name='garage_vehicle_'+o.name
bpy.context.view_layer.update()
for o in wheel_nodes:assert len(o.children)==3,(o.name,len(o.children))
bpy.ops.export_scene.gltf(filepath=str(V/'e07_garage.glb'),export_format='GLB',export_animations=False,export_cameras=False,export_lights=False,export_extras=False)
print('Garage clay + original, closed car and 4 independent rolling hubs.')
