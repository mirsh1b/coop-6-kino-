"""Rehouse the project's actual neutral car and hinged doors at the sports-ground
parking bay. Original car/set sources stay untouched. Run 'blender -b -t 2 -P
tools/art_units/e03_parking_car.py'. Output contains no episode-specific bag,
portraits, private papers, people, cameras or previous decision states.
"""
from pathlib import Path
import math,bpy,bmesh
from mathutils import Matrix,Vector
ROOT=Path(__file__).resolve().parents[2];V=ROOT/'assets/visual';P=(-3.15,-1.80,0)
def load(p):
 b=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(p),import_pack_images=True)
 return sorted(set(bpy.data.objects)-b,key=lambda o:o.name)
def select_faces(o,law):
 mw=o.matrix_world.copy();bm=bmesh.new();bm.from_mesh(o.data);seq=[f for f in bm.faces if all(law(mw@v.co) for v in f.verts)]
 if not seq:bm.free();return False
 keep=set(seq);bmesh.ops.delete(bm,geom=[f for f in bm.faces if f not in keep],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update();return True
bpy.ops.wm.read_factory_settings(use_empty=True)
src=load(V/'set04.glb');saved=[]
for o in src:
 if o.type!='MESH':continue
 nm=o.name
 if nm in ('logbook','flask','foilcloth','waterdrop') or not select_faces(o,lambda q:abs(q.x)<=1.18 and abs(q.y)<=2.02 and -.012<q.z<1.64):continue
 # Preserve local geometry and the true door/hatch pivot, not a combination of
 # author-world vertices with a second hinge translation.
 mw=o.matrix_world.copy();o.parent=None;o.matrix_world=Matrix.Translation(Vector(P))@mw
 o.name={'leftdoor':'court_park_leftdoor','rightdoor':'court_park_rightdoor','hatch':'court_park_hatch'}.get(nm,'park_car_'+str(len(saved)))
 saved.append(o)
assert any(o.name=='court_park_leftdoor' for o in saved) and any(o.name=='court_park_rightdoor' for o in saved)
for o in src:
 if o not in saved:bpy.data.objects.remove(o,do_unlink=True)
court=load(V/'e03_court.glb');body=next(o for o in court if o.name=='court_built')
for o in court:
 if o is not body:bpy.data.objects.remove(o,do_unlink=True)
# Real side elevations, derived only from the actual glazed facade meshes with
# their original painted plaster maps. No duplicated ground, furniture or people.
for side in ('east','west'):
 q=body.copy();q.data=body.data.copy();bpy.context.collection.objects.link(q);q.name='park_'+side+'_wing';q.update_tag()
 assert select_faces(q,lambda a:a.y>=8.52 and a.z>=0 and abs(a.x)<15.6)
 angle=(-math.pi/2 if side=='east' else math.pi/2);q.matrix_world=Matrix.Translation(Vector((1.45 if side=='east' else -1.65,-4.5 if side=='east' else 1.8,0)))@Matrix.Rotation(angle,4,'Z');saved.append(q)
body.name='park_grounds';saved.append(body)
bpy.ops.object.select_all(action='DESELECT')
for o in saved:o.select_set(True)
out=V/'e03_park_car.glb';bpy.ops.export_scene.gltf(filepath=str(out),use_selection=True,export_format='GLB',export_animations=False,export_cameras=False,export_lights=False,export_extras=False)
print('Neutral civil car, original working hinges and two real facades:',len(saved),'objects,',out.stat().st_size,'bytes')
