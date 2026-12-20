"""E02.S05 physical set and fresh stock. A real open rear door, marker slot and folded note;
no passenger identity in either branch. Private carbon evidence has distinct, separately exported geometry."""
from pathlib import Path
import math,bpy,bmesh
from mathutils import Vector,Matrix
import sys
ROOT=Path(__file__).resolve().parents[2];V=ROOT/'assets/visual'
sys.path.insert(0,str(Path(__file__).resolve().parent))
import e02_s04_decision as H
from e02_s04_decision import mat,mesh,box,rod,join,letters
def build(seat):
 bpy.ops.wm.read_factory_settings(use_empty=True);H.font=bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
 bpy.ops.import_scene.gltf(filepath=str(V/f'e02_s04_decision_{seat}.glb'));car=bpy.data.objects['arrival_car']
 base=bpy.data.objects['decision_leftdoor'];slot=lambda term:next(m for m in base.data.materials if m.name.lower().split('.')[0]==term)
 body,liner,steel,trim,glass=[slot(s) if s!='clear_glass' else next(m for m in bpy.data.objects['decision_pane'].data.materials if s in m.name) for s in ('body','upholstery','steel','trim','clear_glass')]
 rubber=mat('racklin',(.040,.045,.045));board=mat('fieldboard',(.273,.241,.172));brass=mat('rivets',(.38,.337,.19),.38,.49);pulp=mat('pulp',(.69,.66,.55));carbon=mat('carbon',(.076,.124,.208));ink=mat('blackink',(.039,.042,.054));stamp=mat('print',(.173,.202,.169));blue=mat('pen',(.045,.109,.232));patch=mat('cupmark',(.26,.26,.24));foil=mat('wetliner',(.20,.24,.25),.34);rag=mat('sackcloth',(.25,.275,.232))
 # The original rear fender was one closed box. Remove its exact faces, on
 # both sides, before replacing it with a genuinely openable door + fixed arch.
 removed=0
 for o in list(car.children):
  if not o.name.startswith('cab_part_') or o.type!='MESH':continue
  bm=bmesh.new();bm.from_mesh(o.data);target=[]
  for f in bm.faces:
   if o.data.materials[f.material_index].name.lower().split('.')[0]!='body':continue
   if all(.767<abs(v.co.x)<.909 and .713<=v.co.y<=1.608 and .444<=v.co.z<=.856 for v in f.verts):target.append(f)
  if target:removed+=len(target);bmesh.ops.delete(bm,geom=target,context='FACES');bm.to_mesh(o.data)
  bm.free()
 assert removed>20,removed
 def panel(k,x,outline,th,m):
  # x thickness; ordinary convex sections and the wheel-cut profile.
  n=len(outline);v=[(x+q,y,z) for q in (-th/2,th/2) for y,z in outline]
  return mesh(k,v,[tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m)
 for side,sg in [('left',-1),('right',1)]:
  k='s05_rear_'+side;x=sg*.835;hy=.287;hz=.65
  # The left audience-facing practical leaf has an up-swept sill over the
  # genuine tyre, a rim, a glass pane inclined under the existing roof, and two handles.
  shell=[(.299,.449),(.691,.449),(.780,.474),(.858,.558),(.956,.652),(1.052,.699),(1.116,.711),(1.14,.837),(.927,.885),(.298,.885)]
  obj=[panel(k,x,shell,.069,body),panel(k,x-sg*.042,[(.330,.476),(.648,.476),(.845,.627),(1.079,.75),(1.092,.798),(.329,.833)],.017,liner)]
  obj.append(mesh(k,[(x,.318,.915),(x,1.111,.893),(sg*.705,.893,1.312),(sg*.705,.306,1.331)],[(0,1,2,3),(3,2,1,0)],glass))
  for a,b in [((x,.298,.886),(x,1.125,.866)),((x,1.123,.867),(sg*.705,.91,1.332)),((sg*.705,.91,1.332),(sg*.705,.296,1.347)),((sg*.705,.296,1.347),(x,.298,.886))]:obj.append(rod(k,a,b,.012,trim))
  obj+=[box(k,x+sg*.047,.996,.819,.022,.103,.022,steel),box(k,x-sg*.068,.645,.738,.049,.223,.037,liner)]
  door=join(k,obj);bpy.context.scene.cursor.location=(x,hy,hz);bpy.ops.object.origin_set(type='ORIGIN_CURSOR',center='MEDIAN');door.parent=car;door.matrix_parent_inverse=Matrix.Identity(4)
  rim=panel('s05_arch_'+side,x,[(1.123,.710),(1.161,.708),(1.300,.650),(1.438,.517),(1.495,.454),(1.600,.454),(1.600,.846),(1.14,.846)],.116,body);rim.parent=car;rim.matrix_parent_inverse=Matrix.Identity(4)
 # A field clipboard from the car, with a recognisable groove and real marker.
 k='s05_fieldboard';bits=[box(k,0,0,-.004,.223,.302,.015,board),box(k,0,.129,.006,.094,.035,.012,steel)]
 for xx in (-.034,.034):bits.append(box(k,xx,.128,.015,.006,.011,.003,brass))
 for yy in (-.061,.050):bits.append(rod(k,(.109,yy,.006),(.109,yy,.026),.0037,steel))
 bits.append(rod(k,(.109,-.081,.006),(.109,.080,.006),.008,rubber));join(k,bits)
 k='s05_marker';join(k,[rod(k,(0,-.062,0),(0,.047,0),.0062,ink),rod(k,(0,.043,0),(0,.064,0),.0077,blue),rod(k,(.005,.046,0),(.006,.011,0),.0014,steel)])
 # Make the original handled note fold along its actual centre, including
 # its existing role-local print triangles, rather than substituting a new flat card.
 note=bpy.data.objects['decision_note'];note.shape_key_add(name='Basis');raise_flap=note.shape_key_add(name='raise');fold=note.shape_key_add(name='fold')
 for i,v in enumerate(note.data.vertices):
  x,y,z=v.co
  if x>0:
   raise_flap.data[i].co=(.0012,y,z+x);fold.data[i].co=(-x+.0008,y,z+.0043+.004*math.sin(math.pi*min(1,x/.095)))
 # Common reset point for either preceding outcome; cart remains outside traffic.
 # Neutral unsigned form remains on the reception counter, not in Vera's hands.
 # An original physical sheet (raised print + an actually blank signature rule).
 k='s05_form';bits=[box(k,0,0,0,.186,.235,.002,pulp),letters(k,'НАПРАВЛЕНИЕ',0,.073,.0014,.014,ink),letters(k,'ПОДПИСЬ',-.043,-.043,.0014,.009,ink)]
 for yy,ll in ((.049,.137),(.034,.124),(.019,.140),(-.009,.070),(-.060,.147)):bits.append(box(k,0,yy,.0013,ll,.0012,.0007,ink))
 obj=join(k,bits);obj.location=(2.65,4.59,1.197);obj.rotation_euler.z=math.radians(-8)
 k='s05_table';x,y,z=-1.60,.55,.941;bits=[box(k,x,y,z,.83,.50,.045,board)]
 for xx in (-.32,.32):
  for yy in (-.16,.16):bits.extend([rod(k,(x+xx,y+yy,.038),(x+xx,y+yy,z-.022),.019,steel),box(k,x+xx,y+yy,.024,.062,.060,.036,rubber)])
 join(k,bits)
 k='s05_folder';bits=[box(k,0,0,-.005,.32,.222,.019,carbon),box(k,0,0,.005,.299,.20,.009,pulp),box(k,-.147,0,.010,.020,.222,.009,carbon),rod(k,(-.129,.085,.011),(.126,.085,.011),.0055,board),rod(k,(.124,.085,.011),(.141,.085,.011),.003,ink)]
 for xx in (-.112,.105):bits.append(rod(k,(xx,.081,.013),(xx,.090,.016),.0025,brass))
 join(k,bits)
 k='s05_sleeve';bits=[mesh(k,[(-.123,-.090,0),(.123,-.090,0),(.130,.088,.005),(-.120,.094,.008)],[(0,1,2,3),(3,2,1,0)],rag)]
 for xx in (-.120,.120):bits.append(rod(k,(xx,-.09,.003),(xx,.089,.009),.004,foil))
 bits.append(mesh(k,[(-.117,-.092,.009),(.12,-.092,.009),(.123,.038,.011),(-.115,.063,.017)],[(0,1,2,3),(3,2,1,0)],foil));join(k,bits)
 k='s05_carbon';bits=[box(k,0,0,0,.196,.134,.002,carbon),box(k,0,.009,.0016,.179,.104,.001,pulp),letters(k,'031',-.002,.022,.003,.026,blue)]
 if seat=='d':
  for j in range(23):
   a=math.pi*(.06+j*.075);b=a+.18;bits.append(rod(k,(.013+.033*math.cos(a),-.004+.030*math.sin(a),.0028),(.013+.033*math.cos(b),-.004+.030*math.sin(b),.0028),.0013,patch,6))
 else:
  bits.append(letters(k,'ДОСТАВЛЕН',0,-.006,.003,.015,stamp))
  for a,b in [((-.06,-.035),(-.04,-.026)),((-.04,-.026),(-.047,-.040)),((-.047,-.040),(-.024,-.032)),((-.024,-.032),(.018,-.033))]:bits.append(rod(k,(*a,.003),(*b,.003),.0011,blue,6))
 sheet=join(k,bits);sheet.shape_key_add(name='Basis');bend=sheet.shape_key_add(name='curl')
 for i,v in enumerate(sheet.data.vertices):
  x,y,z=v.co;u=max(0,(x+.035)/.135);bend.data[i].co=(x-.010*u*u,y+.002*u*math.sin(36*y),z+.033*u*u)
 # The early variants never receive the future image, even hidden. The closing
 # insert needs only the close table and the actual handled props, not a 3 MB street.
 all_objs=list(bpy.context.scene.objects);bpy.ops.object.select_all(action='DESELECT')
 for o in all_objs:
  if o.name!='s05_carbon':o.select_set(True)
 bpy.ops.export_scene.gltf(filepath=str(V/f'e02_s05_yard_{seat}.glb'),use_selection=True,export_format='GLB',export_animations=False,export_cameras=False,export_lights=False)
 bpy.ops.object.select_all(action='DESELECT')
 for o in all_objs:
  if o.name in {'s05_table','s05_fieldboard','s05_marker','s05_folder','s05_sleeve','s05_carbon','decision_note','room_docket'}:o.select_set(True)
 bpy.ops.export_scene.gltf(filepath=str(V/f'e02_s05_copy_{seat}.glb'),use_selection=True,export_format='GLB',export_animations=False,export_cameras=False,export_lights=False)
for s in 'dv':build(s)
