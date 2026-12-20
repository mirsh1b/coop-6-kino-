"""Role-local second view: retain the reception-room set and add a real deforming cable, reel and attachment.
blender -b -t 2 -P tools/art_support/e02_s04_desk.py
"""
from pathlib import Path
import math,bpy
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2];V=ROOT/'assets/visual'
def mat(n,c):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*c,1);m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.69;return m
def mesh(n,p,f,m):
 d=bpy.data.meshes.new(n);d.from_pydata(p,[],f);d.materials.append(m);d.update();o=bpy.data.objects.new(n,d);bpy.context.collection.objects.link(o);return o
def axle(k,r,ya,yb,m):
 n=32;v=[(r*math.cos(2*math.pi*i/n),y,r*math.sin(2*math.pi*i/n)) for y in [ya,yb] for i in range(n)]
 return mesh(k,v,[tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m)
def line(turns,end):
 r=.060
 helix=[Vector((r*math.cos(math.pi-2*math.pi*turns*(1-i/180)),.022-.045*(i/180),r*math.sin(math.pi-2*math.pi*turns*(1-i/180)))) for i in range(181)]
 s=helix[-1];e=Vector(end)
 # Cloth-insulated flex has a hanging bight rather than a rigid line between palms.
 sag=.025+.050*(2.15-turns)
 tail=[s.lerp(e,i/50)+Vector((0,-.013*math.sin(math.pi*i/50),-sag*math.sin(math.pi*i/50))) for i in range(1,51)]
 points=helix+tail;dist=[0.]
 for a,b in zip(points,points[1:]):dist.append(dist[-1]+(b-a).length)
 out=[];k=0
 for i in range(145):
  t=dist[-1]*i/144
  while k+1<len(dist)-1 and dist[k+1]<t:k+=1
  out.append(points[k].lerp(points[k+1],(t-dist[k])/(dist[k+1]-dist[k])))
 return out
def tube(points):
 v=[];faces=[];n=8;last=Vector((0,1,0))
 for j,p in enumerate(points):
  tangent=(points[min(len(points)-1,j+1)]-points[max(0,j-1)]).normalized();side=(last-tangent*last.dot(tangent)).normalized()
  if side.length<.01:side=tangent.cross(Vector((1,0,0))).normalized()
  last=side;up=tangent.cross(side).normalized()
  for i in range(n):
   th=2*math.pi*i/n;v.append(tuple(p+.0042*(side*math.cos(th)+up*math.sin(th))))
   if j and i<n:a=(j-1)*n+i;b=(j-1)*n+(i+1)%n;faces.append((a,b,b+n,a+n))
 return v,faces
ends=[(-.132,-.010,-.056),(-.272,-.058,-.118),(-.421,-.105,-.145)]
def dress(seat):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(V/('e02_s04_room_'+seat+'.glb')))
 ink=mat('s04_flex',(.038,.044,.042));rim=mat('s04_reel_steel',(.18,.22,.21));edge=mat('s04_reel_ring',(.21,.24,.20))
 a=axle('desk_reel',.052,-.030,.029,ink);others=[axle('flange',.070,y-.003,y+.003,rim) for y in (-.032,.030)]
 for j in range(8):
  th=j*math.pi/4;o=axle('hub',.0036,-.038,-.035,edge);o.location=(.047*math.cos(th),0,.047*math.sin(th));others.append(o)
 bpy.ops.object.select_all(action='DESELECT')
 for n in [a,*others]:n.select_set(True)
 bpy.context.view_layer.objects.active=a;bpy.ops.object.join();a.name='desk_reel'
 v,f=tube(line(2.15,ends[0]));c=mesh('desk_cable',v,f,ink);c.shape_key_add(name='Basis')
 for name,n,end in [('part',1.72,ends[1]),('open',1.34,ends[2]),('hang',1.34,(-.042,-.030,-.414))]:
  v,_=tube(line(n,end));sk=c.shape_key_add(name=name)
  for i,p in enumerate(v):sk.data[i].co=p
 for f in c.data.polygons:f.use_smooth=True
 k=axle('desk_plug',.0053,-.011,.012,rim)
 bpy.ops.export_scene.gltf(filepath=str(V/('e02_s04_desk_'+seat+'.glb')),export_format='GLB',export_animations=False,export_cameras=False,export_lights=False)
for seat in 'dv':dress(seat)
