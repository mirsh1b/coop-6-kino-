"""E04 cabin: the same physically parked saloon from the street cut, seen from inside.
Build with blender -b --factory-startup --threads 2 --python-exit-code 1 --python tools/art/e04_cabin.py -- full
Full and lite are separate offline exports; the public client always selects High.
"""
import sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import e04_world as w
from e04_world import bpy,Vector,AS,pi,rng,P,prop,put,box,rod,panel,mat
import numpy as np
from mathutils import Matrix

def image_material(name):
 # Fully original metre-scaled warp/weft with nonuniform threads; no source photo,
 # isolated UV for soft cotton. Separately sanded dark high-contrast border.
 m=P[name];tree=m.node_tree;bs=tree.nodes.get('Principled BSDF');N=192;Y,X=np.mgrid[0:N,0:N]
 rr=np.random.default_rng(7461);variation=rr.uniform(-1,1,(N,N));small=np.sin(X*2*pi/3.2)*.027+np.cos(Y*2*pi/4.0+.6*np.sin(X*.2))*.041
 col=np.empty((N,N,4),dtype=np.float32);base=np.array([.56,.63,.61]);col[:,:,:3]=base+small[:,:,None]+variation[:,:,None]*.026;col[:,:,3]=1
 tex=bpy.data.images.new('E04_original_woven_cotton',width=N,height=N,alpha=False);tex.pixels.foreach_set(col.ravel());tex.pack()
 uv=tree.nodes.new('ShaderNodeTexCoord');mapping=tree.nodes.new('ShaderNodeMapping');mapping.inputs['Scale'].default_value=(2,2,2)
 im=tree.nodes.new('ShaderNodeTexImage');im.image=tex;im.extension='REPEAT';tree.links.new(uv.outputs['UV'],mapping.inputs['Vector']);tree.links.new(mapping.outputs[0],im.inputs[0]);tree.links.new(im.outputs['Color'],bs.inputs['Base Color'])
 return m

def cloth():
 p=(-4.29,-3.33,.74);n=prop('e04_cab_towel',p);x,y,z=p;nx=28 if not w.lite else 15;ny=14 if not w.lite else 9
 mat('cab_towel','a0a9a0',.98);mat('cab_edge','465b5b',.94);image_material('cab_towel')
 points=[]
 for j in range(ny+1):
  v=j/ny
  for i in range(nx+1):
   u=i/nx;cx=(u-.5)*.229;cy=(v-.5)*.150
   cz=.009*math.cos(3*pi*u+.56*math.sin(5.2*v))+.005*math.sin(5*pi*v+u*2)-.015*abs(2*v-1)**3+.004
   points.append((x+cx,y+cy,z+cz))
 # Separate irregular weave strips follow the same later wrap deformation.
 for j in range(ny):
  for i in range(nx):
   h=j*(nx+1)+i;a,b,c,d=points[h],points[h+1],points[h+nx+2],points[h+nx+1];m='cab_edge' if i in (0,2,nx-2) else 'cab_towel'
   put(n,m,[a,b,c,d],[(0,1,2,3)])
 for j in range(19):
  yy=y-.069+j*.00745;xx=x-.113;zz=z-.003+.003*math.sin(j)
  rod((xx,yy,zz),(xx-.006-.002*(j%3),yy+.0009*math.sin(j),zz-.002),.0008,'cab_edge',n,n=5)
def radio():
 x,y,z=(-4.37,-2.78,1.119);n=prop('e04_cab_radio',(x,y,z))
 # Width faces front, raised rubber guards and inset speaker slats are distinct.
 box((x,y,z),(.054,.034,.101),'rubber',n);box((x,y-.018,z+.013),(.044,.004,.046),'ink',n)
 for i in range(6):box((x,y-.021,z-.003+i*.0042),(.031,.002,.0012),'steel',n)
 box((x,y-.019,z-.027),(.031,.003,.012),'glaze',n);box((x-.027,y,z+.016),(.004,.016,.027),'darkmetal',n)
 for xx in (-.023,.024):box((x+xx,y-.016,z),(.004,.012,.09),'rubber',n)
 rod((x-.015,y,z+.045),(x-.016,y,z+.115),.0037,'rubber',n,10)
 rod((x+.015,y,z+.045),(x+.015,y,z+.054),.007,'darkmetal',n,n=12)
def papers():
 # Continuous strip of paper. Side A is public patterning only: no route,
 # dialogue, telephone number or branch information is encoded in the base.
 for n0,p in [('e04_cab_ticket',(-4.45,-3.01,.60)),('e04_cab_folder',(-4.34,-3.39,.733))]:
  n=prop(n0,p);x,y,z=p
  if n0=='e04_cab_ticket':
   l=.095;h=.058
   for i in range(6):
    for j in range(2):
     x1=-l/2+i*l/6;x2=x1+l/6;y1=-h/2+j*h/2;y2=y1+h/2
     v=[(x+x1,y+y1,z),(x+x2,y+y1,z),(x+x2,y+y2,z),(x+x1,y+y2,z)];put(n,'paper',v,[(0,1,2,3),(3,2,1,0)])
   for i in range(15):box((x-.041+i*.0057,y+.020,z+.0002),(.0028,.0024,.00032),'ink',n)
   for i in range(4):box((x-.021,y-.017+i*.006,z+.0003),(.032-i*.0015,.0007,.0002),'glaze',n)
  else:
   box((x,y,z),(.198,.270,.009),'wax',n);box((x+.001,y,z+.005),(.19,.254,.005),'paper',n);box((x-.003,y,z+.010),(.195,.265,.0018),'weave',n)
   box((x-.082,y,z+.013),(.006,.254,.004),'wax',n);box((x+.023,y+.052,z+.013),(.078,.030,.0014),'label',n)
   for i in range(3):box((x+.018,y+.057-i*.004,z+.0141),(.054-i*.003,.001,.0005),'ink',n)
def cabin_geometry():
 # No cutaway floorpan/pillars/headliner; a diagnostic lens must obey real clearance.
 src=AS/('lod' if w.lite else '')/'e04_road.glb'
 bpy.ops.import_scene.gltf(filepath=str(src),import_pack_images=True)
 car=bpy.data.objects['e04_car'];keep=set([car,*car.children_recursive])
 for o in list(bpy.data.objects):
  if o not in keep:bpy.data.objects.remove(o,do_unlink=True)
 mat('cabin_trim','a49980',.63);mat('dome','fff1cd',.51,.01,2.1)
 box((-4.42,-3.03,1.332),(.104,.136,.013),'cabin_trim');box((-4.42,-3.03,1.321),(.083,.103,.009),'dome')
 for j in range(7):box((-4.449+j*.0095,-3.031,1.3157),(.0023,.097,.0012),'cabin_trim')
 # Door stitching, passenger map pocket, buckle, removable central radio tray.
 for yy in (-3.81,-2.25):
  for i in range(17):box((-4.59+i*.029,yy,.772),(.013,.003,.002),'label')
  box((-4.52,yy,.61),(.329,.035,.114),'weave')
 for x,y in [(-4.54,-3.18),(-4.54,-2.88)]:
  rod((x,y,.45),(x+.031,y,.588),.014,'rubber');box((x+.031,y,.60),(.044,.032,.050),'darkmetal');box((x+.047,y,.605),(.010,.026,.027),'rust')
 box((-4.468,-3.03,.600),(.165,.14,.012),'rubber')
 for j in range(9):box((-4.53+j*.015,-3.03,.609),(.004,.112,.004),'darkmetal')
 # The film windows reveal the same kerb/shop depth as the street, not a flat poster.
 w.street();w.pharmacy();cloth();radio();papers();w.finish()
 for name,key in [('e04_cab_towel','wrap'),('e04_cab_ticket','open')]:
  o=bpy.data.objects[name];me=o.data;basis=o.shape_key_add(name='Basis');target=o.shape_key_add(name=key);uv=me.uv_layers.new(name='thread_metre') if name=='e04_cab_towel' else None
  for k,v in enumerate(me.vertices):
   x,y,z=v.co
   if key=='wrap':
    angle=(x/.229)*pi*1.72;radius=.0425
    target.data[k].co=(math.sin(angle)*radius,y*.85,z*.46+radius*(1-math.cos(angle)))
   else:
    # Basis folded back from its central crease. Target is legible opened paper.
    target.data[k].co=v.co.copy()
    if x>0: basis.data[k].co=(-x*.88,y,z+.0015+x*.34);v.co=basis.data[k].co
  if uv:
   for f in me.polygons:
    for li in f.loop_indices:
     v=basis.data[me.loops[li].vertex_index].co;uv.data[li].uv=(v.x/.229+.5,v.y/.150+.5)
 bpy.data.objects['e04_cab_radio']['stageReplaces']='vera:radio'
 # Keep only intentional glass and material alias.
 w.apply_material_aliases()
if __name__=='__main__':
 cabin_geometry();dest=AS/('lod' if w.lite else '')/'e04_cabin.glb';bpy.context.view_layer.update()
 bpy.ops.export_scene.gltf(filepath=str(dest),export_format='GLB',export_animations=False,export_morph=True,export_morph_normal=False,export_extras=True,export_lights=False,export_cameras=False)
 print('E04 cabin',dest,dest.stat().st_size)
