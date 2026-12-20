"""Original E04 physical set in true Blender metres. Rebuild with Blender 4.3.
All close scenery and movable props are authored here; the distant CC0 modules
and local original car surfaces are drawn from existing released project GLBs.
Run: blender -b --factory-startup --threads 2 --python-exit-code 1 --python tools/art/e04_world.py -- full
Change the final argument to 'lite' for the private compatibility fixture.
"""
import bpy,bmesh,math,sys,random
from pathlib import Path
from mathutils import Vector,Matrix,Euler
from collections import defaultdict
R=Path(__file__).resolve().parents[2]; AS=R/'assets/visual'
lite=sys.argv[-1]=='lite'; dest=AS/('lod' if lite else '')/'e04_road.glb'
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
rng=random.Random(437);P={};bins=defaultdict(lambda:{'v':[],'f':[],'m':[]});pi=math.pi
def linear(x):
 x=int(x,16)/255;return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
def mat(n,hex,r=.64,m=0,e=0,a=1):
 t=bpy.data.materials.new(n);t.use_nodes=True;c=tuple(linear(hex[i:i+2]) for i in [0,2,4]);b=t.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m;b.inputs['Alpha'].default_value=a
 if e:b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=e
 P[n]=t
for t in [('wet','38434a',.42,.09),('puddle','4a5967',.14,.28),('kerb','707a79',.83),('sect','888173',.92),('mark','d4cda9',.61),('wall','b0a798',.86),('darkmetal','344752',.35,.72),('steel','95a4a6',.33,.68),('oak','967044',.50),('rubber','26333a',.94),('rust','935b42',.87),('tile','697b75',.61),('glaze','5f8c88',.29,.12),('clear_glass','9cc8cf',.18,.06,0,.13),('amberlit','ffcc8f',.36,.1,1.9),('porcelain','efe9df',.39),('label','d2c9b0',.85),('ink','26383e',.77),('brass','ac925b',.37,.64),('seat','547375',.89),('weave','4c545f',.96),('wax','566864',.6),('frost','92b6b2',.51,.22),('leaf','5e6664',.9),('clay','97745e',.88),('paper','eee4cd',.82),('stop','c3a14f',.58),('led','bee9d0',.45,.04,1.8),('asphalt2','484d4e',.74,.06)]:mat(*t)
pivot={};only=set()
def prop(k,pos,granted=True):
 pivot[k]=Vector(pos)
 if granted:only.add(k)
 return k
def put(g,m,verts,faces):
 b=bins[g or 'set_'+m];i=len(b['v']);b['v']+=list(map(tuple,verts));b['f']+=[tuple(i+j for j in v) for v in faces];b['m'] += [m]*len(faces)
corners=[(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]
cubeF=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def box(p,d,m,g=None,rot=(0,0,0)):
 q=Euler(rot).to_matrix();a=Vector(p);put(g,m,[a+q@Vector((x*d[0]/2,y*d[1]/2,z*d[2]/2)) for x,y,z in corners],cubeF)
def rod(a,b,r,m,g=None,n=None):
 n=n or (7 if lite else 14);a,b=Vector(a),Vector(b);z=b-a
 if z.length<.0005:return
 h=z.normalized();v=h.cross(Vector((0,0,1)) if abs(h.z)<.87 else Vector((1,0,0))).normalized();w=h.cross(v)
 vv=[p+r*(v*math.cos(2*pi*i/n)+w*math.sin(2*pi*i/n)) for p in (a,b) for i in range(n)]
 ff=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)];put(g,m,vv,ff)
def panel(x,y,w,bottom,h,m,depth=.055,g=None):box((x,y,bottom+h/2),(w,depth,h),m,g)
def chair(x,y,z,g=None):
 # Seat at 45 cm; separate seam, four splayed legs and tubular back frame.
 for xx in (-.18,.18):
  for yy in (-.17,.17):rod((x+xx*1.12,y+yy*1.18,z),(x+xx,y+yy,z+.43),.014,'steel',g)
  rod((x+xx,y+.16,z+.40),(x+xx,y+.20,z+.88),.016,'darkmetal',g)
 box((x,y,z+.43),(.44,.40,.048),'oak',g);box((x,y-.012,z+.461),(.417,.369,.033),'seat',g);box((x,y+.195,z+.755),(.408,.041,.19),'oak',g,(.064,0,0))
def curb(sy):
 for i in range(-19,20):
  x=i*.82;box((x,sy,-.032),(.807,.126,.112),'kerb')
  if i%7==0:
   for j in range(7):box((x-.08+j*.026,sy-.08,.009),(.012,.153,.009),'darkmetal')
def street():
 box((0,0,-.099),(49,34,.18),'wet');curb(-1.64);curb(1.46)
 for side in (-1,1):
  for i in range(-12,13):
   for j in range(3):box((i*.91+(j%2)*.455,side*(1.9+j*.63),-.012),(.903,.62,.036),'sect' if (i+j)%5 else 'kerb')
 for i in range(7):box((-1.12, -1.12+i*.376,.002),(1.54,.195,.005),'mark')
 for i in range(-7,8):
  if abs(i)>1:box((i*1.94,.04,.004),(.65,.048,.006),'mark')
 for i in range(19):
  x=rng.uniform(-10,10);y=rng.choice((-1,1))*rng.uniform(.24,1.38);rx=rng.uniform(.31,1.06);ry=rng.uniform(.055,.15)
  pts=[(x+rx*math.cos(2*pi*j/19)*(1+.12*math.sin(j*3.1)),y+ry*math.sin(2*pi*j/19)*(1+.13*math.cos(j*2.7)),.010) for j in range(19)];put(None,'puddle',pts,[tuple(range(19))])
 # Human scale street furniture around, never across, the actors' foot rails.
 for x,y in [(-8.1,-2.14),(5.5,2.24),(9.8,-2.15)]:
  rod((x,y,0),(x+.10,y,4.0),.052,'darkmetal');rod((x+.10,y,3.98),(x+.52,y,4.17),.036,'steel');box((x+.54,y,4.13),(.44,.17,.10),'darkmetal');box((x+.54,y,4.073),(.38,.115,.014),'amberlit')
 def bin_body(x,y):
  rod((x,y,.04),(x,y,.63),.175,'darkmetal',n=24);rod((x,y,.62),(x,y,.67),.182,'stop',n=24);rod((x,y,.664),(x,y,.673),.115,'ink',n=22)
  for j in range(14):
   a=2*pi*j/14;rod((x+.174*math.cos(a),y+.174*math.sin(a),.12),(x+.174*math.cos(a),y+.174*math.sin(a),.53),.005,'steel',n=5)
 bin_body(3.96,-2.82);bin_body(-7.12,2.8)
 # Empty relocated shelter; real air between steel posts and clear glass.
 for x in (4.72,7.44):rod((x,2.83,.03),(x,2.83,2.47),.038,'steel')
 box((6.08,2.68,2.49),(3.10,1.17,.105),'darkmetal');panel(6.08,2.86,2.64,.18,2.04,'clear_glass',.027)
 for y in (2.31,2.39,2.47):box((6.08,y,.46),(2.12,.071,.043),'oak')
 for x in (5.25,6.85):rod((x,2.42,.03),(x,2.42,.45),.026,'steel')
 # Street-side old bench. One side remains empty and accessible.
 for j in range(5):box((-3.10,2.26+j*.088,.433),(1.89,.079,.047),'oak')
 for x in (-3.81,-2.39):
  for y in (2.25,2.63):rod((x,y,.01),(x,y,.415),.023,'darkmetal')
  rod((x,2.62,.39),(x,2.74,.89),.019,'darkmetal')
 for j in range(3):box((-3.10,2.706+j*.014,.67+j*.082),(1.89,.046,.071),'oak')
def pharmacy():
 # A genuine opening in the facade; no solid wall or pane intersects its swing.
 H=3.22;doorx=-4.64; width=.99
 for x,w in [(-6.48,3.63),(-.98,5.25)]:panel(x,3.57,w,0,H,'wall',.15)
 panel(-4.14,3.57,1.04,2.17,H-2.17,'wall',.15)
 for x in (-4.69,-3.58):panel(x,3.53,.066,0,2.22,'glaze',.19)
 panel(-4.135,3.53,1.15,2.16,.065,'glaze',.19)
 # Recessed interior with ceramic dados, cabinets and glazed medicine drawers.
 box((-4.23,5.20,-.010),(5.42,3.36,.063),'tile');box((-4.23,6.87,1.54),(5.42,.13,3.15),'wall');box((-6.88,5.2,1.48),(.14,3.42,2.99),'wall');box((-1.57,5.20,1.50),(.14,3.42,3.02),'wall');box((-4.22,5.29,3.08),(5.43,3.58,.086),'label')
 for x in (-6.2,-4.76,-3.32,-1.96):
  box((x,6.64,1.30),(1.34,.32,1.9),'glaze')
  for j in range(4):
   box((x,6.44,.52+j*.43),(1.29,.042,.38),'frost');rod((x-.16,6.412,.52+j*.43),(x+.16,6.412,.52+j*.43),.009,'steel')
 for xx in (-5.85,-3.06):
  box((xx,5.63,2.98),(1.26,.19,.075),'darkmetal');box((xx,5.63,2.932),(1.17,.148,.019),'amberlit')
 for j in range(7):box((-4.21+j*.012,6.32,.040),(4.97,.012,.008),'kerb')
 box((-3.28,5.00,.64),(.49,.37,1.21),'glaze');box((-3.28,5,.127),(.54,.42,.09),'steel');box((-3.28,5,1.266),(.56,.44,.037),'oak')
 # Two distinct chair targets, reachable without crossing the sill or tabletop.
 c=prop('e04_indoor_chair',(-4.53,4.68,.02),False);chair(-4.53,4.68,.02,c)
 c=prop('e04_empty_chair',(-5.18,4.69,.02),False);chair(-5.18,4.69,.02,c)
 # A narrow, dimensional shop sign and practical immediately over the entrance.
 panel(-5.83,3.455,1.91,2.39,.42,'glaze',.08)
 panel(-5.83,3.402,1.82,2.44,.29,'frost',.033)
 for x in (-6.43,-5.24):rod((x,3.43,2.80),(x,3.13,2.95),.024,'darkmetal');box((x,3.08,2.89),(.26,.17,.073),'amberlit')
 for x in (-7.35,-2.12,.92):
  panel(x,3.47,1.28,.39,1.50,'darkmetal',.12);panel(x,3.394,1.16,.46,1.34,'glass' if 'glass' in P else 'frost',.020);panel(x,3.373,.042,.43,1.45,'steel',.024);box((x,3.35,.376),(1.47,.25,.073),'kerb')
 # Real door frame/glass around its actual hinge in the motion score.
 g=prop('e04_pharmacy_door',(-4.64,3.54,.0),False)
 for xx in (-4.615,-3.695):box((xx,3.54,1.07),(.050,.067,2.14),'glaze',g)
 for z in (.055,.44,2.095):box((-4.155,3.54,z),(.953,.065,.066),'glaze',g)
 panel(-4.155,3.54,.875,.45,1.59,'clear_glass',.018,g);panel(-4.155,3.54,.87,.09,.27,'steel',.047,g)
 # Tip of outside handle, by contract: (-4.64 + .87, 3.54 - .06, 1.00).
 for sx in (-3.84,-3.77):rod((sx,3.535,1.),(sx,3.48,1.),.015,'steel',g)
 rod((-3.84,3.48,1.),(-3.77,3.48,1.),.015,'steel',g)
def handhelds():
 def cell(k,xyz,rx=.079,ry=.045,rz=.135):
  n=prop(k,xyz);x,y,z=xyz
  box((x,y,z),(rx,ry,rz),'rubber',n);box((x,y-ry*.55,z+.014),(rx*.82,.006,rz*.62),'ink',n)
  for j in range(3):box((x-.016+j*.016,y-ry*.58,z-.046),(.010,.003,.008),'steel',n)
 cell('e04_receiver',(-4.45,-3.22,.96),.060,.047,.165);cell('e04_older_phone',(-3.24,2.37,1.24));cell('e04_vest_radio',(-3.44,4.7,1.15),.066,.045,.112)
 def note(k,xyz,w,h,mark=0):
  n=prop(k,xyz);x,y,z=xyz;box((x,y,z),(w,h,.002),'paper',n)
  if mark:
   for row in range(3):
    for line in range(5):box((x,y-h*.28+row*.069+line*.004,z+.0017),(w*.84,.0009,.00045),'ink',n)
    for j in range(6):
     px=x-w*.33+j*w*.125;py=y-h*.28+row*.069+(j%3)*.005
     rod((px,py,z+.002),(px,py+.011,z+.002),.0008,'ink',n,5)
 note('e04_sheetmusic',(-3.16,2.33,.54),.19,.25,1);note('e04_ticket',(-3.015,2.405,.553),.093,.052)
 # Canvas music bag with handles, a separate hinged case/lid, cloth and pencil.
 n=prop('e04_musicbag',(-3.42,2.45,.49));box((-3.42,2.45,.485),(.285,.18,.11),'weave',n)
 for side in (-1,1):
  x=-3.42+side*.074;rod((x,2.38,.535),(x,2.41,.63),.008,'wax',n);rod((x,2.41,.63),(x,2.47,.62),.008,'wax',n);rod((x,2.47,.62),(x,2.5,.534),.008,'wax',n)
 n=prop('e04_case',(-2.98,2.49,.71));box((-3.0,2.47,.46),(.40,.27,.12),'wax',n)
 for xx in (-3.04,-2.92):rod((xx,2.47,.516),(xx,2.48,.65),.012,'oak',n)
 rod((-3.04,2.48,.65),(-2.92,2.48,.65),.014,'oak',n)
 n=prop('e04_case_lid',(-3.0,2.59,.523));box((-3,2.47,.533),(.404,.26,.025),'wax',n)
 for xx in (-3.13,-2.88):box((xx,2.334,.522),(.029,.012,.034),'brass',n)
 n=prop('e04_cloth',(-2.83,2.44,.50));box((-2.83,2.44,.502),(.166,.094,.012),'weave',n,(.04,.02,-.25));box((-2.83,2.46,.514),(.136,.04,.010),'wax',n,(.08,0,-.25))
 n=prop('e04_pencil',(-2.93,2.40,.56));rod((-3.,2.4,.56),(-2.854,2.4,.56),.0037,'stop',n,6);rod((-2.855,2.4,.56),(-2.844,2.4,.56),.0014,'ink',n,6)
 # Physical metal letter and independent sleeve, not a clickable UI document.
 n=prop('e04_letter',(-2.45,2.58,1.34));x,y,z=-2.45,2.58,1.34
 for ax in (-.028,.028):box((x+ax,y,z),(.009,.004,.087),'brass',n)
 box((x,y,z),(.055,.004,.009),'brass',n)
 n=prop('e04_letter_sleeve',(-2.43,2.64,1.07));box((-2.43,2.64,1.07),(.115,.012,.115),'label',n)
 n=prop('e04_volume',(-3.397,4.632,1.238));rod((-3.397,4.647,1.238),(-3.397,4.628,1.238),.010,'darkmetal',n,16)
 n=prop('e04_drip',(.03,-1.92,2.17));rod((.03,-1.92,2.162),(.03,-1.92,2.182),.006,'clear_glass',n,8)
 n=prop('e04_bell_clapper',(.035,-1.923,1.376));rod((.035,-1.923,1.376),(.035,-1.923,1.282),.0035,'brass',n);rod((.035,-1.923,1.264),(.035,-1.923,1.281),.012,'brass',n)
 def sign(k,x,y,h):
  n=prop(k,(x,y,0));box((x,y,h*.51),(.46,.036,h*.82),'glaze',n,(.12,0,0));box((x,y-.037,h*.6),(.40,.009,h*.51),'label',n,(.12,0,0))
  for xx in (-.235,.235):
   rod((x+xx,y-.115,.025),(x+xx,y+.019,h),.014,'darkmetal',n);rod((x+xx,y+.21,.022),(x+xx,y+.019,h),.014,'darkmetal',n)
 sign('e04_folding_sign',3.55,-2.24,1.31);sign('e04_sign',-2.44,2.615,1.48)
 # A full open canopy, folded with a genuine mesh morph rather than scale-to-zero.
 x,y,z=-3.04,2.50,1.25;n=prop('e04_umbrella',(x,y,z));rod((x,y,z-.063),(x,y,z+.45),.006,'steel',n,10);rod((x-.026,y,z-.088),(x,y,z-.064),.011,'oak',n,10)
 for j in range(12):
  a=j*2*pi/12;b=(j+1)*2*pi/12;h=.47
  def v(rad,az,zh):return (x+rad*math.cos(az),y+rad*math.sin(az),z+zh)
  q=[v(0,a,h),v(.27,a,h-.042),v(.27,b,h-.042),v(.47,a,h-.155),v(.47,b,h-.155),v(.47,(a+b)/2,h-.185)]
  put(n,'wax' if j%2 else 'weave',q,[(0,1,2),(1,3,5,2),(2,5,4)])
 # The van is a distant silhouette parked, not a duplicate car in a bench shot.
 n=prop('e04_van',(6.7,-.64,0));x,y=6.7,-.64
 box((x,y,.78),(3.1,1.38,.77),'glaze',n);box((x+.08,y,1.42),(2.62,1.34,.54),'label',n);box((x-.70,y-.68,1.42),(.76,.028,.37),'frost',n)
 for dx in (-.99,.99):
  for dy in (-.69,.69):rod((x+dx,y+dy-.06,.34),(x+dx,y+dy+.06,.34),.28,'rubber',n,24)
def finish():
 for name,b in bins.items():
  g=prop_at=pivot.get(name,Vector((0,0,0)));v=[Vector(a)-g for a in b['v']];me=bpy.data.meshes.new(name);me.from_pydata(v,[],b['f']);me.update()
  used=list(dict.fromkeys(b['m']))
  for m in used:me.materials.append(P[m])
  for f,m in zip(me.polygons,b['m']):f.material_index=used.index(m)
  o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);o.location=g
  if name in only:o['stageGrantOnly']=True
  if name=='e04_umbrella':
   o.shape_key_add(name='Basis');fold=o.shape_key_add(name='fold')
   for k,vtx in enumerate(me.vertices):
    cx,cy,cz=vtx.co;rr=math.hypot(cx,cy)
    if rr>.075:fold.data[k].co=(cx*.085,cy*.085,cz-rr*.82)
def source_sets():
 # Windshield/cockpit is selected by metre bounds, not by shape approximation.
 # Protect UVs/materials/normals: cut non-car faces off the original local mesh.
 def append(path):
  before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(path),import_pack_images=True);return list(set(bpy.data.objects)-before)
 full=append(AS/'set04.glb');par=bpy.data.objects.new('e04_car',None);bpy.context.collection.objects.link(par);par.location=(-4.425,-3.03,0);par.rotation_euler.z=pi/2
 for i,o in enumerate(full):
  if o.type!='MESH':continue
  # The source contains a street as well as a car. Cut by *entire* face bounds,
  # otherwise a road plate's floor or a house triangle may get carried along.
  mw=o.matrix_world.copy();o.data=o.data.copy();bm=bmesh.new();bm.from_mesh(o.data);keep=[]
  if o.name not in {'flask','foilcloth','logbook','waterdrop'}:
   for f in bm.faces:
    vs=[mw@v.co for v in f.verts]
    if all(abs(q.x)<=1.18 and abs(q.y)<=2.02 and .018<q.z<1.63 for q in vs):keep.append(f)
  if not keep:
   bm.free();bpy.data.objects.remove(o,do_unlink=True);continue
  k=set(keep);bmesh.ops.delete(bm,geom=[f for f in bm.faces if f not in k],context='FACES');bm.transform(mw);bm.to_mesh(o.data);bm.free();o.parent=par;o.matrix_parent_inverse=Matrix.Identity(4);o.matrix_basis=Matrix.Identity(4);o.name='cab_part_'+str(i)
 # No empty imported parents survive. Keep only the two pre-authorised far
 # architecture modules, with their original separate materials and UVs intact.
 for o in full:
  try:
   if o.type!='MESH':bpy.data.objects.remove(o,do_unlink=True)
  except ReferenceError:pass
 far=append(AS/'set02.glb')
 for o in far:
  if o.type=='MESH' and (o.name.startswith('ext_market_far_') or o.name.startswith('ext_market_west_')):
   if o.name.startswith('ext_market_west_'):o.location+=Vector((16.1,4.2,-.01))
   else:o.location+=Vector((15.8,-1.2,0))
   o.name='backdrop_'+o.name
  else:bpy.data.objects.remove(o,do_unlink=True)
def apply_material_aliases():
 # Blender creates numbered material aliases on import. The live renderer gives
 # actual windows special transmission/depth treatment by the original name.
 for ob in bpy.context.scene.objects:
  if ob.type=='MESH':
   for slot in ob.material_slots:
    if slot.material and slot.material.name.split('.')[0]=='clear_glass':slot.material=P['clear_glass']
if __name__=='__main__':
 street();pharmacy();handhelds();finish();source_sets();apply_material_aliases();bpy.context.view_layer.update()
 bpy.ops.export_scene.gltf(filepath=str(dest),export_format='GLB',export_animations=False,export_morph=True,export_morph_normal=False,export_extras=True,export_lights=False,export_cameras=False)
 print('E04 stage built:',dest,dest.stat().st_size)
