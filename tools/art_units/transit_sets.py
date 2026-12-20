"""Build the two original civic transport sets from pinned, decoded CC0 sources.
Usage: blender -b -t 2 -P tools/art_units/transit_sets.py -- boat INPUT.glb OUTPUT.glb
The input is the portable, extension-free result of unpack_cc0_glb.mjs, never a game download.
The real geometric vehicle hierarchy and its three maps are preserved; civilian furnishings
are authored here at actual local contact points. Coordinates are Blender metres (Z up).
"""
import sys,math,random,json,struct,tempfile,hashlib
from pathlib import Path
import bpy
from mathutils import Vector
from math import sin,cos,pi
ROOT=Path(__file__).resolve().parents[2];kind,inp,out=sys.argv[sys.argv.index('--')+1:]
if kind not in ('boat','plane'):raise ValueError('boat or plane required')
bpy.ops.wm.read_factory_settings(use_empty=True);rng=random.Random(27112 if kind=='boat' else 21770);temp=tempfile.TemporaryDirectory()
def lin(x):x=x/255;return x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4
def color(h):return (*[lin(int(h[i:i+2],16)) for i in (0,2,4)],1)
def blockdoc(p):
 b=Path(p).read_bytes();n=struct.unpack_from('<I',b,12)[0];return json.loads(b[20:20+n]),b[28+n:]
def maps():
 doc,raw=blockdoc(ROOT/'assets/visual/set01.glb');want={'oak-albedo','wood_table-normal','wood_table-rough','plaster-albedo','painted_plaster_wall-normal','painted_plaster_wall-rough'};d={}
 for im in doc['images']:
  if im['name'] not in want:continue
  v=doc['bufferViews'][im['bufferView']];off=v.get('byteOffset',0);p=Path(temp.name)/(im['name']+'.jpg');p.write_bytes(raw[off:off+v['byteLength']]);i=bpy.data.images.load(str(p));i.name='Civic '+im['name'];i.pack();d[im['name']]=i
  if 'albedo' not in im['name']:i.colorspace_settings.name='Non-Color'
 assert set(d)==want;return d
imgs=maps();mats={}
def mat(n,c,rough=.7,metal=0,surface=None,emit=0):
 m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=color(c);p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=color(c);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 if emit:p.inputs['Emission Color'].default_value=color(c);p.inputs['Emission Strength'].default_value=emit
 if surface:
  keys=('oak-albedo','wood_table-normal','wood_table-rough') if surface=='oak' else ('plaster-albedo','painted_plaster_wall-normal','painted_plaster_wall-rough');N=m.node_tree.nodes;L=m.node_tree.links
  tex=N.new('ShaderNodeTexImage');tex.image=imgs[keys[0]];mix=N.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=color(c);L.new(tex.outputs['Color'],mix.inputs[1]);L.new(mix.outputs[0],p.inputs['Base Color'])
  tex=N.new('ShaderNodeTexImage');tex.image=imgs[keys[1]];nor=N.new('ShaderNodeNormalMap');nor.inputs['Strength'].default_value=.21;L.new(tex.outputs['Color'],nor.inputs['Color']);L.new(nor.outputs[0],p.inputs['Normal'])
  tex=N.new('ShaderNodeTexImage');tex.image=imgs[keys[2]];sep=N.new('ShaderNodeSeparateColor');L.new(tex.outputs['Color'],sep.inputs['Color']);L.new(sep.outputs['Green'],p.inputs['Roughness'])
 mats[n]=m
for args in (('Wood','c7aca0',.72,0,'oak'),('Endgrain','a59876',.8,0,'oak'),('Concrete','c8c0ab',.82,0,'plaster'),('Old_paint','7f9b9e',.69,0,'plaster'),('Dark_steel','364348',.42,.64),('Aluminium','a6b0ae',.29,.79),('Rubber','252934',.84),('Edge_paint','b9b08a',.67),('Oiled_wood','968878',.5,0,'oak'),('Textile','915d43',.92),('Blanket_binding','ba9978',.88),('Canvas','537b74',.81),('Cover_seam','96a99a',.71),('Glass_seam','71969c',.28,.38),('Cool_light','cee4dd',.43,0,None,1.3),('Amber_light','f7cd8b',.37,0,None,2.1),('Ink','343d43',.8),('Offwhite','cabda4',.66),('Water','476a73',.23,.28),('Water_crest','749594',.20,.31),('Distant_brick','a3947a',.8,0,'plaster')):mat(*args)
buckets={};empty={}
def pivot(n,loc=(0,0,0),parent=None):
 o=bpy.data.objects.new(n,None);bpy.context.scene.collection.objects.link(o);o.parent=parent;o.location=loc;empty[n]=o;return o
def meshpart(key,v,faces):
 V,F=buckets.setdefault(key,([],[]));k=len(V);V.extend(v);F.extend(tuple(k+i for i in f) for f in faces)
def box(n,pt,dim,m,group=None,b=.005):
 x,y,z=pt;w,l,h=[i/2 for i in dim];v=[(x+u*w,y+q*l,z+d*h) for u,q,d in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
 meshpart((n,group,m,b),v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def tube(n,a,b,r,m,group=None,seg=10):
 a,b=Vector(a),Vector(b);d=(b-a).normalized();s=(d.cross(Vector((0,0,1))) if abs(d.z)<.95 else d.cross(Vector((0,1,0)))).normalized();v=d.cross(s);steps=[s*(r*cos(2*pi*i/seg))+v*(r*sin(2*pi*i/seg)) for i in range(seg)];verts=[tuple(p+q) for p in (a,b) for q in steps];faces=[tuple(reversed(range(seg))),tuple(range(seg,seg*2))]+[(i,(i+1)%seg,(i+1)%seg+seg,i+seg) for i in range(seg)];meshpart((n,group,m,0),verts,faces)
def fabric(n,grp,w,d,h,matname,layers=False):
 # Rounded rectangular folds, with a lowered drape at both edges.
 nx,ny=22,16;vs=[];faces=[]
 for j in range(ny+1):
  y=(j/ny-.5)*d
  for i in range(nx+1):
   x=(i/nx-.5)*w;u=x*2/w;v=y*2/d;zz=h*(1-.64*(abs(u)**3+abs(v)**4))+.010*sin(x*31+y*11)*(1-.5*abs(v))+.007*cos(y*39-u*4);vs.append((x,y,zz))
 for j in range(ny):
  for i in range(nx):k=j*(nx+1)+i;faces.append((k,k+1,k+nx+2,k+nx+1))
 meshpart((n,grp,matname,0),vs,faces)
 for sign in (-1,1):
  for j in range(ny):tube(n+'selvedge',vs[j*(nx+1)+(nx if sign>0 else 0)],vs[(j+1)*(nx+1)+(nx if sign>0 else 0)],.005,'Blanket_binding' if layers else 'Cover_seam',grp,6)
 if layers:
  for i in range(4):box(n+'fold',(0,0,-.045+i*.021),(w-.022*i,d,.031),matname,grp,.013)
def imported(n,pos,ang,scale):
 info=json.loads((ROOT/'art/sources/civil-transit.json').read_text());key='e06_launch' if kind=='boat' else 'e07_airview';expected=next(x['decodedSha256'] for x in info['assets'] if x['set']==key)
 if hashlib.sha256(Path(inp).read_bytes()).hexdigest()!=expected:raise ValueError('decoded source differs from pinned CC0 vehicle')
 doc,_=blockdoc(inp);assert not set(doc.get('extensionsRequired',())) & {'EXT_meshopt_compression','KHR_texture_basisu'} and all('bufferView' in i for i in doc['images'])
 bpy.ops.import_scene.gltf(filepath=str(Path(inp).resolve()));roots=[o for o in bpy.context.selected_objects if o.parent is None];assert roots
 group=pivot(n,pos);anchor=pivot(n+'_source',(0,0,0),group);anchor.rotation_euler.z=ang;anchor.scale=(scale,)*3
 for o in roots:o.parent=anchor
 return group
def finish():
 for (n,grp,m,bev),(v,f) in buckets.items():
  g=bpy.data.meshes.new(n);g.from_pydata(v,[],f);g.materials.append(mats[m]);g.update();o=bpy.data.objects.new(n+'__'+m,g);bpy.context.collection.objects.link(o);o.parent=empty.get(grp);uv=g.uv_layers.new(name='Surface_metres')
  for poly in g.polygons:
   axis=max(range(3),key=lambda j:abs(poly.normal[j]))
   for li in poly.loop_indices:
    p=g.vertices[g.loops[li].vertex_index].co;uv.data[li].uv=((p.y if axis==0 else p.x)*.70,(p.y if axis==2 else p.z)*.70)
  if bev:
   mod=o.modifiers.new('Caught_light','BEVEL');mod.width=bev;mod.segments=2;mod.affect='EDGES';mod.harden_normals=True
   norm=o.modifiers.new('Weighted_normals','WEIGHTED_NORMAL');norm.keep_sharp=True
 for c in bpy.data.cameras:c.user_clear()
 outp=Path(out).resolve();outp.parent.mkdir(parents=True,exist_ok=True);bpy.ops.export_scene.gltf(filepath=str(outp),export_format='GLB',export_apply=True,export_yup=True,export_texcoords=True,export_normals=True,export_materials='EXPORT',export_animations=False,export_cameras=False,export_lights=False)
 doc,_=blockdoc(outp);print('TRANSIT',kind,outp.stat().st_size,len(doc['meshes']),len(doc['nodes']),len(doc.get('images',[])))
def boat():
 launch=imported('municipal_launch',(1.43,.68,-.46),0,1);bl=pivot('folded_blanket',(-.13,1.61,1.1));fabric('folded_wool',bl.name,.41,.27,.030,'Textile',True)
 # Real municipal launch with plain canvas over possessions, trim and level boarding step.
 under=pivot('protected_luggage',(.24,2.60,.91),launch);fabric('tarpaulin',under.name,1.24,1.09,.12,'Canvas')
 for dx in (-.35,.20):box('luggage',(dx,0,-.11),(.56,.85,.23),'Dark_steel',under.name,.042)
 box('boarding_surface',(-.69,1.31,.665),(.73,1.12,.08),'Oiled_wood',launch.name,.015)
 for u in (-.98,-.84,-.70,-.56,-.42):box('tread',(u,1.31,.713),(.023,1.04,.012),'Rubber',launch.name,.004)
 for y in (-2.4,-1.7,-.9,.05,.8,2.5):
  tube('fender',(-1.11,y,.82),(-1.18,y,.34),.092,'Rubber',launch.name,18);tube('lanyards',(-.99,y,.96),(-1.13,y,.77),.011,'Cover_seam',launch.name)
 # Uneven board seams, distinct nail heads, broken paint near the quay lip.
 box('joist',(-1.65,.2,-.20),(3.3,14,.32),'Dark_steel',b=.017)
 for j in range(64):
  y=-6.66+j*.215;offs=rng.uniform(-.012,.012)
  for lo,hi in ((-3.20,-1.72+offs),(-1.61+offs,-.017)):
   box('deck',((lo+hi)*.5,y,-.041),(hi-lo,.207+rng.uniform(-.004,.003),.082),'Wood' if j%5 else 'Endgrain',b=.006)
   for xx in (lo+.085,hi-.11):tube('fixings',(xx,y,.0005),(xx,y,.005),.006,'Dark_steel',seg=7)
 for y in (-5.6,-2.9,.1,3.8,6.6):
  tube('pilings',(-.12,y,-1.38),(-.12,y,-.15),.13,'Oiled_wood',seg=14);box('lip_fender',(-.008,y,-.21),(.13,.74,.34),'Rubber',b=.047)
 for y in (-4.2,4.0):
  box('moorbase',(-.36,y,.020),(.25,.42,.04),'Dark_steel');tube('cleat',(-.36,y,.04),(-.36,y,.17),.042,'Dark_steel');tube('cleat',(-.36,y-.18,.16),(-.36,y+.18,.16),.032,'Dark_steel')
 for j in range(11):
  y=-5.4+j*1.08;box('weathered_lip',(-.071,y,.003),(.06,.68+rng.uniform(-.2,.32),.004),'Edge_paint',b=0)
 # Water is a shaded tessellated surface with variable crest & edges, not a blue plane.
 nx,ny=133,142;v=[];faces=[]
 for j in range(ny):
  y=-18+j*.36
  for i in range(nx):
   x=-8+i*.36;z=-.66+.043*sin(y*3.23+x*.72+.55*sin(.77*x))+.017*sin(6.7*x-2*y)+.011*cos(9.2*y+x*2.7);v.append((x,y,z))
 for j in range(ny-1):
  for i in range(nx-1):k=j*nx+i;faces.append((k,k+1,k+nx+1,k+nx))
 meshpart(('water_surface',None,'Water',0),v,faces)
 for j in range(105):
  x=rng.uniform(3.2,24);y=rng.uniform(-10,22);h=-.65+.043*sin(y*3.23+x*.72+.55*sin(.77*x))+.017*sin(6.7*x-2*y)+.011*cos(9.2*y+x*2.7);w=rng.uniform(.09,.55);tube('reflected_crests',(x-w,y,h+.01),(x+w,y-.06,h+.012),rng.uniform(.003,.011),'Water_crest',seg=5)
 for j in range(24):
  y=-9+j*1.1;box('far_quay',(18.7,y,.26),(2.3,1.087,1.90),'Concrete');tube('far_fence',(17.6,y,1.22),(17.6,y,2.05),.036,'Dark_steel')
 tube('far_rail',(17.6,-9,2.03),(17.6,16.3,2.03),.045,'Dark_steel')
 for x,y,w,l,h in [(25,9,6,8,4.7),(27.5,-4,8,12,4.1),(8,18,14,4.5,3.1),(-8,9,5,11,4.6)]:
  box('old_warehouses',(x,y,h*.5),(w,l,h),'Distant_brick',b=.06);box('roof_coping',(x,y,h+.09),(w+.35,l+.34,.19),'Dark_steel',b=.035)
def plane():
 imported('far_airliner',(-34.5,45.5,9.3),pi/2,.36)
 # A three-bay, unglazed high opening, shadowed reveals and deep stone mullions.
 for j in range(12):
  for i in range(11):
   x=-5+(i+.5)*.90;y=-5.9+(j+.5)*.85;box('floor',(x,y,-.038),(.893,.843,.076),'Concrete' if (i+j)%7 else 'Old_paint',b=.004)
 for x in (-5.14,5.14):box('side',(x,.06,2.33),(.27,12.4,4.68),'Concrete',b=.018)
 for x,dx in ((-4.77,.67),(-1.48,.24),(1.48,.24),(4.77,.67)):
  box('window_piers',(x,4.22,2.97),(dx,.48,2.83),'Old_paint',b=.018)
 box('lower_spandrel',(0,4.22,.81),(10.55,.47,1.62),'Old_paint',b=.018);box('sill',(0,4.18,1.64),(10.41,.63,.1),'Wood',b=.022);box('lintel',(0,4.22,4.26),(10.53,.55,.37),'Concrete',b=.022)
 for x in (-4.42,-1.62,-1.34,1.34,1.62,4.42):box('slip_jamb',(x,4.0,2.89),(.058,.068,2.39),'Dark_steel',b=.008)
 for z in (1.72,4.05):box('reveal_edge',(0,4.005,z),(8.87,.068,.058),'Dark_steel',b=.008)
 for j in range(6):
  y=-4+j*1.55;box('ceiling_rib',(0,y,4.64),(10.28,.13,.22),'Dark_steel');box('ceiling_rib',(0,y,4.76),(10.28,.39,.066),'Dark_steel')
 for side in (-1,1):
  for y in (-2,.18,2.4):
   box('side_batten',(side*4.86,y,2.45),(.08,1.15,.095),'Cool_light',b=.014)
 # Bench, a board made of real paper layers, pinned plan and folded-open wax seal.
 for x in (-2.6,2.9):box('bench',(x,2.81,.88),(2.1,.64,.085),'Wood',b=.026)
 for x in (-3.46,-1.76,2.0,3.8):
  for y in (2.57,3.11):box('bench_feet',(x,y,.42),(.062,.062,.84),'Dark_steel')
 box('plan_back',(.96,2.97,1.18),(1.26,.092,.64),'Wood');box('plan_paper',(.96,2.911,1.20),(1.12,.01,.49),'Offwhite',b=.003)
 for k in range(7):
  x=.50+k*.137;tube('map_rule',(x,2.902,1.0+rng.random()*.11),(x+.14,2.902,1.30+rng.random()*.10),.004,'Ink',seg=6)
 box('seal_desk',(.81,-.83,.68),(.84,.72,.066),'Wood');box('seal_desk',(.81,-.83,.32),(.69,.57,.60),'Old_paint');box('opened_seal',(.62,-1.01,.726),(.19,.085,.029),'Textile',b=.012)
 tube('seal_cord',(.53,-.99,.733),(.39,-.91,.735),.008,'Cover_seam')
 lamp=pivot('rolling_lamp',(-1.15,1.77,0));box('lamp_base',(0,0,.115),(.48,.37,.09),'Dark_steel',lamp.name,.026)
 for x in (-.17,.17):
  for y in (-.13,.13):tube('caster',(x-.026,y,.064),(x+.026,y,.064),.058,'Rubber',lamp.name,12)
 tube('lamp_upright',(0,0,.16),(0,0,1.51),.031,'Aluminium',lamp.name);tube('lamp_bracket',(0,0,1.51),(.34,0,1.62),.031,'Aluminium',lamp.name);box('lamp_casing',(.34,0,1.59),(.27,.29,.12),'Dark_steel',lamp.name,.023);box('lamp_diffuser',(.34,0,1.522),(.233,.25,.018),'Amber_light',lamp.name,.006)
 tube('push_handle',(-.06,-.085,.99),(.05,-.085,.99),.024,'Rubber',lamp.name)
 for j in range(9):x=-25+6*j;box('distant_sheds',(x,25,1.35+rng.random()),(5,3.5,2.6+rng.random()*1.8),'Distant_brick',b=.034)
if kind=='boat':boat()
else:plane()
finish()
