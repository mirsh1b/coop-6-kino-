"""Assemble pinned, decoded CC0 sources in measured Blender Z-up coordinates.
Source mesh transforms, materials, UVs and vertex colours are kept. No network use.
"""
from pathlib import Path
import bpy,math,os
from mathutils import Matrix,Vector
def module(world,slug,xyz,angle=0,scale=1,*,origin=(0,0,0),group=None,tag=None):
 src=Path(os.environ['PATROL_ART_CACHE'])/'scene-cc0'/(slug+'-plain.glb');assert src.is_file(),f'Missing prepared CC0 source: {src.name}'
 before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(src),import_pack_images=True);created=list(set(bpy.data.objects)-before);meshes=sorted((o for o in created if o.type=='MESH'),key=lambda o:o.name);assert meshes
 label=tag or slug.replace('-','_');matrix=Matrix.Translation(Vector(xyz)) @ Matrix.Rotation(math.radians(angle),4,'Z') @ Matrix.Diagonal(Vector((scale,scale,scale,1))) @ Matrix.Translation(-Vector(origin))
 baked=[(o,matrix@o.matrix_world.copy()) for o in meshes]
 for i,(o,matrix_world) in enumerate(baked):
  # The old parent location may include quantization scale. Resolve this BEFORE
  # detaching; moving the child with its old local TRS would misplace UV geometry.
  o.parent=None;o.data=o.data.copy();o.data.transform(matrix_world);o.matrix_world=Matrix.Identity(4);o.name='ext_'+label+'_'+str(i)
  for mat in o.data.materials:
   if not mat or not mat.use_nodes:continue
   bs=next((x for x in mat.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None)
   if bs and ('lit' in mat.name or 'windows' in mat.name or 'fascia' in mat.name):
    strength=bs.inputs.get('Emission Strength')
    if strength and not strength.is_linked:strength.default_value=.07 if 'lit' in mat.name else .14
  if group:world['live'].setdefault(group,[]).append(o)
 for o in created:
  if o.type!='MESH':bpy.data.objects.remove(o,do_unlink=True)
 if group:world['extra_pivots'][group]=xyz
 return [o for o,_ in baked]

def market(k):
 # The outlet and retaining/red kerb stay OUTSIDE every previously rehearsed rail.
 # Two different modules reveal both bays and holes without repeating a tiled photo.
 module(k,'storefront-module',(-12.15,8.52,-.035),tag='market_west');module(k,'storefront-module',(.05,8.52,-.035),tag='market_east');
 module(k,'loading-dock',(14.05,9.97,-.035),0,.88,tag='market_service');module(k,'apartment-block',(-26,22.4,-.01),-12,.72,tag='market_far')

def yard(k):
 # Preserve both green doorway negatives and distinct floors. Street front is on
 # the far side of the working yard; never stand a prefab in the public door.
 module(k,'apartment-block',(1.9,17.1,-.05),180,.78,tag='courtyard_rear');module(k,'storefront-module',(-10.8,-8.7,-.02),165,.75,tag='courtyard_cross')
