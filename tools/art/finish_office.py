"""Bind the four measured surfaces on actual metric UVs before pivot consolidation."""
from pathlib import Path
import bpy, os
def prepare(mats,objects):
 cache=Path(os.environ['PATROL_ART_CACHE'])/'tex'
 def tex(tree,path,linear):
  q=tree.nodes.new('ShaderNodeTexImage');q.image=bpy.data.images.load(str(path),check_existing=True)
  if linear:q.image.colorspace_settings.name='Non-Color'
  q.extension='REPEAT';q.interpolation='Linear';return q
 cfg={'plaster':('painted_plaster_wall',1.8,.22),'lower':('painted_plaster_wall',1.8,.16),'oak':('wood_table',1.27,.28),'veneer':('wood_table',1.35,.20)}
 for k,(source,span,strength) in cfg.items():
  m=mats[k];tree=m.node_tree;pbs=tree.nodes['Principled BSDF'];t=tex(tree,cache/(k+'-albedo.jpg'),False);tree.links.new(t.outputs['Color'],pbs.inputs['Base Color'])
  t=tex(tree,cache/(source+'-normal.jpg'),True);nm=tree.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=strength;tree.links.new(t.outputs['Color'],nm.inputs['Color']);tree.links.new(nm.outputs['Normal'],pbs.inputs['Normal'])
  t=tex(tree,cache/(source+'-rough.jpg'),True);tree.links.new(t.outputs['Color'],pbs.inputs['Roughness'])
 for o in objects:
  key=o.data.materials[0].name
  if key not in cfg:continue
  # Polygons keep a stable UV after joining and after a moving door rotates.
  # Local front/back need matching grain orientation rather than a stretched
  # generated UV on a four-metre wall. Write the metric projection once.
  uv=o.data.uv_layers.active or o.data.uv_layers.new(name='physical metres');mw=o.matrix_world;span=cfg[key][1]
  for p in o.data.polygons:
   n=mw.to_3x3().inverted().transposed()@p.normal;axis=max(range(3),key=lambda j:abs(n[j]))
   for i in p.loop_indices:
    w=mw@o.data.vertices[o.data.loops[i].vertex_index].co
    xy=(w.y,w.z) if axis==0 else (w.x,w.z) if axis==1 else (w.x,w.y)
    uv.data[i].uv=(xy[0]/span,xy[1]/span)
