"""Generate the High-only, independently ticketed desk dressing. No downloads or text/face/flashing overlays.
blender -b -t 2 -P tools/art_support/e05_detail.py
"""
from pathlib import Path
from math import sin,cos,pi
import bpy,json,math,struct,tempfile,sys
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2];receipts='--receipts' in sys.argv
base='e05_hall_receipts' if receipts else 'e05_hall_desk';out=ROOT/('assets/visual/'+base+'.glb')
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete();materials={}
def col(s):return tuple((a/12.92 if a<=.04045 else ((a+.055)/1.055)**2.4) for a in (int(s[i:i+2],16)/255 for i in [0,2,4]))+(1,)
def material(n,c,r,m=0,e=0):
 q=bpy.data.materials.new('reading_'+n);q.diffuse_color=col(c);q.use_nodes=True;b=q.node_tree.nodes['Principled BSDF']
 b.inputs['Base Color'].default_value=col(c);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m
 if e:b.inputs['Emission Color'].default_value=col(c);b.inputs['Emission Strength'].default_value=e
 materials[n]=q
for row in [('paint','384141',.35,.32),('nickel','77776c',.32,.81),('ring','b7a481',.35,.69),('foam','252829',.85),('rubber','514d48',.88),('paper','b99a73',.78),('seam','997e5e',.86),('pencil','5d5b5b',.86),('red','d23021',.32,.12,1.8),('bagzip','7d755e',.49,.53),('tan','c6b491',.81),('shell','977864',.7)]:material(*row)
# Packed original fibres from this production, not a new internet asset.
raw=(ROOT/'assets/visual/e05_reading.glb').read_bytes();jlen=struct.unpack_from('<I',raw,12)[0];doc=json.loads(raw[20:20+jlen]);td=tempfile.TemporaryDirectory()
for im in doc['images']:
 k=im['name']
 if k not in ('kraft-normal','kraft-rough'):continue
 view=doc['bufferViews'][im['bufferView']];off=28+jlen+view.get('byteOffset',0);p=Path(td.name)/(k+'.png');p.write_bytes(raw[off:off+view['byteLength']]);img=bpy.data.images.load(str(p));img.name=k;img.colorspace_settings.name='Non-Color';img.pack()
 for mat in ('paper','tan','seam'):
  m=materials[mat];n=m.node_tree.nodes;l=m.node_tree.links;tex=n.new('ShaderNodeTexImage');tex.image=img
  if k=='kraft-normal':
   normal=n.new('ShaderNodeNormalMap');normal.inputs['Strength'].default_value=.24;l.new(tex.outputs['Color'],normal.inputs['Color']);l.new(normal.outputs['Normal'],n['Principled BSDF'].inputs['Normal'])
  else:
   sep=n.new('ShaderNodeSeparateColor');l.new(tex.outputs['Color'],sep.inputs['Color']);l.new(sep.outputs['Green'],n['Principled BSDF'].inputs['Roughness'])
piv={'table_mic':(.84,-.237,.803),'mic_on':(.864,-.274,.828),'empty_packet':(-1.18,-.07,.803),'column_stroke':(-.67,.43,.807),'crossed_stroke':(-.67,.43,.807),'mark_m':(-.095,-.23,.810),'mark_z':(.42,-.19,.810),'bag_zip':(1.16,-.08,1.021)}
if receipts:piv.update({'fresh_receipt':(-.175,-.051,.8046),'new_mark_m':(-.175,-.051,.807),'mark_lev':(-.67,.43,.808)})
groups={k:[] for k in piv}
def part(k,mat):
 o=bpy.context.object;o.data.materials.append(materials[mat]);groups[k].append(o);return o
def cube(k,mat,p,d,bevel=.004,yaw=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=part(k,mat);o.dimensions=d;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.rotation_euler.z=yaw
 if bevel:
  b=o.modifiers.new('Rounded maker edge','BEVEL');b.width=bevel;b.segments=3;b.harden_normals=True;bpy.ops.object.modifier_apply(modifier=b.name);n=o.modifiers.new('Weighted normals','WEIGHTED_NORMAL');bpy.ops.object.modifier_apply(modifier=n.name)
 return o
def ell(k,mat,p,sz,seg=20):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=12,radius=1,location=p);o=part(k,mat);o.scale=sz;bpy.ops.object.shade_smooth();return o
def rod(k,mat,a,b,r,n=10):
 v=Vector(b)-Vector(a);c=(Vector(b)+Vector(a))*.5;bpy.ops.mesh.primitive_cylinder_add(vertices=n,radius=r,depth=v.length,location=c);o=part(k,mat);o.rotation_euler=v.to_track_quat('Z','Y').to_euler()
 for f in o.data.polygons:f.use_smooth=len(f.vertices)==4
 return o
def ribbon(k,mat,coords,w):
 for a,b in zip(coords,coords[1:]):rod(k,mat,a,b,w,6)
def surface(k,mat,pts,faces):
 m=bpy.data.meshes.new(k);m.from_pydata(pts,[],faces);m.materials.append(materials[mat]);m.update();o=bpy.data.objects.new(k+'_mesh',m);bpy.context.collection.objects.link(o);groups[k].append(o)
 uv=m.uv_layers.new(name='paper')
 for q in m.polygons:
  for i in q.loop_indices:
   p=m.vertices[m.loops[i].vertex_index].co;uv.data[i].uv=(p.x*4,p.y*4)
 return o
x,y,z=piv['table_mic'];k='table_mic';cube(k,'rubber',(x,y,z+.004),(.135,.102,.008),.004);cube(k,'paint',(x,y,z+.015),(.143,.109,.024),.009);cube(k,'rubber',(x+.020,y-.026,z+.028),(.041,.025,.008),.003)
for xx in (-.052,.052):
 for yy in (-.034,.035):
  ell(k,'nickel',(x+xx,y+yy,z+.027),(.0032,.0032,.0014),12);rod(k,'foam',(x+xx-.0013,y+yy,z+.0284),(x+xx+.0013,y+yy,z+.0284),.0004,5)
A=Vector((x-.031,y+.014,z+.036));J=Vector((x-.049,y+.019,z+.127));C=Vector((x-.103,y+.007,z+.186));axis=(C-J).normalized();rod(k,'ring',A-Vector((0,0,.009)),A+Vector((0,0,.011)),.013,22)
for i in range(10):
 a=A.lerp(J,i/10);b=A.lerp(J,(i+1)/10);rod(k,'foam',a,b,.0053,12);rod(k,'nickel',a,a.lerp(b,.25),.0058,12)
for i in range(7):
 a=J.lerp(C,i/7);b=J.lerp(C,(i+1)/7);rod(k,'foam',a,b,.0058,12);rod(k,'nickel',a,a.lerp(b,.31),.0062,12)
H=C+axis*.02;rod(k,'paint',C-axis*.010,C+axis*.013,.010,24);rod(k,'ring',C+axis*.010,C+axis*.014,.0106,24)
cap=ell(k,'foam',H,(.012,.012,.026));cap.rotation_euler=axis.to_track_quat('Z','Y').to_euler();right=axis.cross(Vector((0,1,0))).normalized();up=axis.cross(right).normalized()
for j in range(16):
 t=j*2*pi/16;pts=[H+axis*(.025*cos(u*pi/12))+(right*cos(t)+up*sin(t))*(.0125*sin(u*pi/12)) for u in range(1,12)];ribbon(k,'nickel',pts,.00054)
for j in (3,6,9):
 t=j*pi/12;pts=[H+axis*(.025*cos(t))+(right*cos(i*2*pi/24)+up*sin(i*2*pi/24))*(.0127*sin(t)) for i in range(25)];ribbon(k,'paint',pts,.00054)
# A single independent LED: game turns it OFF once at the explicitly authored instant.
x,y,z=piv['mic_on'];ell('mic_on','red',(x,y,z+.0017),(.0045,.0031,.0024),16)
# Close-detail kraft envelope: real paper back, one folded flap, creases, no names.
x,y,z=piv['empty_packet'];k='empty_packet';pts=[(x-.121,y-.073,z),(x+.120,y-.070,z+.0009),(x+.123,y+.072,z+.0018),(x-.120,y+.073,z+.001),(x+.003,y+.011,z+.004)]
surface(k,'paper',pts,[(0,1,2,3)]);surface(k,'tan',pts,[(2,3,4)]);ribbon(k,'seam',[pts[3],pts[4],pts[2]],.00065)
# Unreadable pencil strokes, not names: each one can be independently revealed once on a physical paper.
for k,rawpts in {'column_stroke':[(.014,-.068),(.015,-.044),(.014,.007),(.015,.062)],
'crossed_stroke':[(-.068,.007),(-.040,.006),(.012,.008),(.076,.007)],
'mark_m':[(-.03,.004),(-.018,-.003),(-.012,.007),(.003,-.004),(.021,.005)],
'mark_z':[(-.025,.001),(-.016,.005),(-.007,-.004),(.011,.005),(.027,.001)]}.items():
 x,y,z=piv[k];ribbon(k,'pencil',[(x+dx,y+dy,z+.0007) for dx,dy in rawpts],.00065)
if receipts:
 # A truly blank sheet with one gently warped edge. Existing marked card remains next to, not underneath, its successor.
 k='fresh_receipt';x,y,z=piv[k]
 surface(k,'tan',[(x-.097,y-.060,z+.001),(x+.097,y-.06,z+.002),(x+.098,y+.061,z+.0008),(x-.094,y+.06,z+.0012)],[(0,1,2,3)])
 for sign in (-1,1):
  xx=x+sign*.095;rod(k,'paper',(xx,y-.058,z+.001),(xx,y+.059,z+.0008),.00062,6)
 for k,rawpts in {'new_mark_m':[(-.044,-.003),(-.035,.001),(-.028,-.008),(-.018,.006),(-.008,-.007),(.013,-.009),(.029,-.006)],
                  'mark_lev':[(-.040,-.011),(-.03,.004),(-.022,-.007),(-.013,-.005),(.001,.002),(.012,-.006),(.029,-.002)]}.items():
  x,y,z=piv[k];ribbon(k,'pencil',[(x+dx,y+dy,z+.0006) for dx,dy in rawpts],.00068)
# Two brass-toned sewn clips and a pull running along the mouth of the canvas bag.
k='bag_zip';x,y,z=piv[k]
for s in (-1,1):
 for i in range(25):cube(k,'bagzip',(x-.108+i*.0087,y+s*.006,z+.003+.0012*sin(i*.5)),(.0044,.0039,.003),.0005)
pullstart=len(groups[k]);cube(k,'ring',(x+.08,y,z+.009),(.019,.011,.006),.002);ribbon(k,'nickel',[(x+.076,y,z+.009),(x+.068,y+.002,z+.021),(x+.050,y+.002,z+.018),(x+.052,y,z+.010)],.0017)
if receipts:
 def tag(o,name):
  vg=o.vertex_groups.new(name=name);vg.add(list(range(len(o.data.vertices))),1.0,'REPLACE')
 for obj in groups[k][pullstart:]:tag(obj,'travelling_pull')
 for sg in (-1,1):
  # Two real fabric tapes over the open mouth. Only the inner lip closes as the slider crosses.
  pts=[];faces=[]
  for j in range(25):
   u=j/24;dx=(u-.5)*.298;arc=sin(u*pi)**.66
   for v in (0.,.5,1.):
    inn=.004+.040*arc;outer=.007+.073*arc
    pts.append((x+dx,y+sg*(inn*(1-v)+outer*v),z+.0016+.0025*sin(v*pi)*arc))
  for j in range(24):
   for jv in range(2):
    ix=j*3+jv;faces.append((ix,ix+3,ix+4,ix+1))
  obj=surface(k,'shell',pts,faces);tag(obj,'zip_welt')
for k,parts in groups.items():
 bpy.ops.object.select_all(action='DESELECT')
 for ob in parts:ob.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();o=bpy.context.object;o.name=k;bpy.context.scene.cursor.location=piv[k];bpy.ops.object.origin_set(type='ORIGIN_CURSOR',center='MEDIAN')
 if receipts and k=='bag_zip':
  o.shape_key_add(name='Basis',from_mix=False);m=o.shape_key_add(name='closed',from_mix=False)
  vg={h.index:h.name for h in o.vertex_groups}
  for vtx in o.data.vertices:
   names={vg[gr.group] for gr in vtx.groups};co=vtx.co.copy()
   if 'travelling_pull' in names:co.x-=.167
   if 'zip_welt' in names:
    ax=max(0,min(1,co.x/.298+.5));arc=sin(ax*pi)**.66;inn=.004+.040*arc;outer=.007+.073*arc;amount=max(0,min(1,(outer-abs(co.y))/max(.001,outer-inn)))
    co.y-= math.copysign(amount*(inn-.0007),co.y);co.z-=.0015*amount
   m.data[vtx.index].co=co
bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',export_cameras=False,export_lights=False,export_animations=False,export_extras=False)
(ROOT/('art/support/e05_receipts.json' if receipts else 'art/support/e05_detail.json')).write_text(json.dumps({'schema':1,'asset':'assets/visual/'+base+'.glb','pivots':piv,'source':'Original Blender geometry, details, materials; two packed procedural fibre maps from the authored reading room. No commercial fonts or copyrighted recording used.'},indent=2)+'\n')
print(out,out.stat().st_size)
