"""Original metres-based set, with one GLB per physical location. Dynamic node origins are pivots."""
import bpy, math, os, sys, random
from pathlib import Path
from mathutils import Vector
from math import pi, sin, cos
rng=random.Random(52)
which=sys.argv[sys.argv.index('--')+1];output=Path(os.environ['PATROL_ART_OUTPUT']);output.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete()
M={};static=[];live={}
def lin(x): x=int(x,16)/255;return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
def mat(name,rgb,rough=.72,met=0,emit=0):
 c=tuple(lin(rgb[i:i+2]) for i in (0,2,4));m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*c,1);p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=met
 if emit:p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=emit
 M[name]=m
for n,s,r,mt,e in [
 ('plaster','d1ccaf',.94,0,0),('lower','577975',.83,0,0),('tile','697b75',.68,0,0),('tilelight','808b78',.71,0,0),('floor','4c5b57',.8,0,0),
 ('trim','bec6b6',.68,.22,0),('cream','d2cbb8',.66,0,0),('white','ece7cb',.72,0,0),('steel','8a9799',.48,.5,0),('darkmetal','354544',.55,.5,0),
 ('oak','957551',.6,0,0),('veneer','766047',.65,0,0),('blue','315778',.8,0,0),('ink','1b2b2e',.67,.08,0),('seat','416665',.76,0,0),
 ('black','253232',.64,.04,0),('screen','133231',.3,.28,0),('mint','b9e8d2',.4,0,.8),('amber','ffb96a',.45,0,1.1),
 ('cold','d6eee7',.38,0,1.3),('pane','bcd5cc',.47,.05,.22),('horizon','94afa9',.9,0,.06),('foil','aab7ac',.62,.35,0),
 ('paper','f3e8c9',.87,0,0),('russet','a45239',.83,.04,0),('mail','b2ad8f',.82,0,0),('ochre','c9a15c',.66,.08,0),
 ('tarmac','68685d',.94,0,0),('mark','d3ca99',.89,0,0),('wall','b3ad97',.9,0,0),('terra','9d6754',.88,0,0),
 ('yellow','e6b153',.52,.17,0),('rubber','2c3332',.94,0,0),('glass','49666a',.26,.42,0),('pool','368b9f',.50,.08,0),('pool2','63aab1',.46,.06,0),
 ('leaf','5e7251',.97,0,0),('leafhi','72855d',.92,0,0),('bark','655440',.92,0,0),('danger','c36142',.75,.05,0),('asphalt2','66685f',.94,0,0)]:
 mat(n,s,r,mt,e)
def tuck(o,name,material,group=None):
 o.name=name;o.data.materials.append(M[material])
 if group:live.setdefault(group,[]).append(o)
 else:static.append(o)
 return o
def cube(n,p,d,m,bevel=0,rot=None,g=None):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=bpy.context.object;o.dimensions=d
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if bevel:
  b=o.modifiers.new('Chamfer','BEVEL');b.width=min(bevel,min(d)*.48);b.segments=2
  bpy.ops.object.modifier_apply(modifier=b.name)
 # split normals keep broad faces flat, not melted
 if rot:o.rotation_euler=rot
 return tuck(o,n,m,g)
def cylinder(n,p,r,depth,m,axis='z',g=None,v=16):
 rot={'z':(0,0,0),'y':(pi/2,0,0),'x':(0,pi/2,0)}[axis]
 bpy.ops.mesh.primitive_cylinder_add(vertices=v,radius=r,depth=depth,location=p,rotation=rot);return tuck(bpy.context.object,n,m,g)
def bar(n,a,b,r,m,g=None):
 a,b=Vector(a),Vector(b);o=cylinder(n,(a+b)*.5,r,(b-a).length,m,g=g,v=10);o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();return o
def sphr(n,p,scale,m,g=None,seg=16):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=8,radius=1,location=p);o=bpy.context.object;o.scale=scale
 for poly in o.data.polygons:poly.use_smooth=True
 return tuck(o,n,m,g)
font=None
for candidate in (os.environ.get('PATROL_ART_FONT',''),'/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'):
 if candidate and Path(candidate).is_file():font=bpy.data.fonts.load(candidate);break
def letter(n,txt,p,sz,m,axis='back',g=None,align='CENTER'):
 curve=bpy.data.curves.new(n,'FONT');curve.body=txt;curve.size=sz;curve.align_x=align;curve.align_y='CENTER';curve.resolution_u=2
 if font:curve.font=font
 if not font and any(ord(c)>127 for c in txt):raise SystemExit('Set PATROL_ART_FONT to DejaVu Sans Condensed Bold TTF.')
 o=bpy.data.objects.new(n,curve);bpy.context.collection.objects.link(o);o.location=p
 o.rotation_euler={'back':(pi/2,0,0),'flat':(0,0,0),'left':(pi/2,0,-pi/2),'right':(pi/2,0,pi/2)}[axis]
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH');return tuck(bpy.context.object,n,m,g)
def floor_line(x,y,w,d,m,rz=0):
 return cube('paint',(x,y,.011),(w,d,.008),m,0,(0,0,rz))
def office():
 # Rear opening genuinely open beyond wall. Corridor geometry goes past the visible threshold.
 cube('Floor',(0,.8,-.08),(9,9.3,.16),'floor')
 for i in range(-5,6):
  for j in range(-5,7):
   cube('Terrazzo',(i*.76,j*.76,-.003),(.754,.754,.015),('tilelight' if (i+j*3)%11==0 else 'tile'))
 def wall(x,y,w,d):
  cube('Plaster',(x,y,1.52),(w,d,3.04),'plaster');cube('Enamel',(x,y-.024 if d<.3 else y,.62),(w+.012,d+.012,1.26),'lower')
  cube('Baseboard',(x,y-.03 if d<.3 else y,.077),(w+.028,d+.035,.144),'darkmetal')
  cube('Chair rail',(x,y-.039 if d<.3 else y,1.27),(w+.024,d+.024,.035),'trim')
 # Real aperture. Near jamb, glazing, blind and distant facades now occupy
 # different depths; the parallax must also survive the last chapter return.
 wall(-3.85,3.75,.70,.14);wall(.88,3.75,1.76,.14)
 cube('Window breast wall',(-1.75,3.75,.66),(3.50,.14,1.36),'lower')
 cube('Window left return',(-3.49,3.66,2.1),(.055,.20,1.47),'cream',.011)
 cube('Window right return',(-.01,3.66,2.1),(.055,.20,1.47),'cream',.011)
 cube('Window header',(-1.75,3.75,2.925),(3.5,.14,.245),'plaster')
 wall(3.63,3.75,1.12,.14);wall(-4.18,-.21,.14,7.88);wall(4.18,-.21,.14,7.88)
 cube('Door header',(2.41,3.75,2.65),(1.35,.16,.79),'plaster')
 for x in (1.76,3.06):cube('Door jamb',(x,3.68,1.11),(.07,.2,2.22),'trim',.009)
 cube('Lintel',(2.41,3.68,2.21),(1.39,.2,.08),'trim',.008)
 cube('Hall floor',(2.4,5.1,-.005),(2.6,2.8,.025),'tilelight')
 cube('Hall terminus',(2.4,6.45,1.5),(2.6,.15,3),'lower');cube('Hall ceiling',(2.4,5.05,2.45),(2.5,2.6,.11),'cream')
 cube('Hall light',(2.3,6.31,1.93),(.8,.08,.23),'cold',.018)
 # The rear room is not a blank card: parallel floor joints, a return wall,
 # large illuminated number, side jamb and two pools of light provide parallax.
 for j in range(5):
  for i in range(4):
   cube('Hall nosing',(1.54+i*.56,3.97+j*.53,.015),(.549,.52,.014),'tilelight' if (i+j)%3==0 else 'tile')
 for xx in (1.14,3.75):
  cube('Corridor side',(xx,5.10,1.27),(.13,2.77,2.54),'plaster')
  cube('Corridor skirting',(xx,5.10,.10),(.16,2.78,.18),'darkmetal')
  cube('Corridor band',(xx,5.10,.75),(.151,2.78,.12),'lower')
 cube('Rear inner door',(2.43,6.32,1.00),(.82,.13,1.96),'veneer',.016)
 cube('Inner door wired glass',(2.43,6.245,1.42),(.55,.018,.53),'glass',.009)
 cube('Inner door hinge edge',(2.0,6.23,1.0),(.055,.078,2.02),'cream',.005)
 cube('Lit rear number',(2.08,6.230,1.94),(.53,.052,.25),'blue',.011)
 letter('Hall department','02',(2.08,6.196,1.94),.204,'white')
 for yy in (4.39,5.56):
  cube('Corridor overhead',(2.38,yy,2.412),(.68,.24,.048),'cream',.010)
  cube('Hall diffuser',(2.38,yy,2.38),(.60,.17,.025),'cold',.004)
  cube('Wall guide stripe',(3.653,yy,1.40),(.024,.55,.033),'ochre')
 cube('Wall side sign',(3.65,4.62,1.61),(.038,.42,.25),'blue',.009)
 letter('Stair number','02',(3.625,4.62,1.61),.155,'white','left')
 # Door model in closed pose; origin anchored on right-hand hinge.
 cube('Door leaf',(2.41,3.67,1.075),(1.22,.068,2.15),'veneer',.016,g='door')
 cube('Kick plate',(2.41,3.624,.20),(1.12,.022,.28),'steel',.009,g='door')
 cube('Wired glass',(2.41,3.625,1.55),(.78,.026,.64),'glass',.016,g='door')
 for i in range(-3,4):cube('Wire',(2.41+i*.106,3.605,1.55),(.006,.008,.62),'steel',g='door')
 cube('Door lever',(1.95,3.592,.96),(.15,.06,.02),'steel',.009,g='door')
 # Window, attenuating blind slats, mullions and radiator.
 cube('Window sill',(-1.75,3.49,1.38),(3.55,.43,.075),'cream',.011)
 for xx in (-3.48,-2.31,-1.19,-.02):cube('Real frame post',(xx,3.58,2.09),(.062,.12,1.35),'trim',.012)
 for zz in (1.43,2.75):cube('Frame head',(-1.75,3.58,zz),(3.52,.13,.065),'trim',.01)
 for i in range(3):
  x=-2.87+1.12*i
  for yy in (3.40,3.56):cube('Casement side gasket',(x-.546,yy,2.09),(.018,.021,1.23),'rubber',.003)
  cube('Casement release',(x+.489,3.382,1.63),(.025,.034,.105),'steel',.008)
  for k in range(12):cube('Venetian',(x,3.38,2.65-k*.064),(1.04,.045,.025),'trim',.002,(-.30,0,0))
 # Residential blocks beyond the station. Grouped windows rather than flat
 # rectangles on the indoor glass; repeated units are an actual facade.
 cube('Distant sky',(-2.2,29.,6.0),(46,.12,19.),'pane')
 for block,(bx,by,width,h,m) in enumerate([(-6.3,17.1,6.45,4.76,'wall'),(1.05,19.5,6.15,6.48,'horizon'),(7.7,21.7,6.15,5.51,'wall')]):
  cube('Exterior wing',(bx,by,h/2),(width,3.6,h),m,.055);fy=by-1.82
  cube('Concrete parapet',(bx,fy,h-.032),(width+.08,.22,.17),'trim',.019)
  for row in range(3):
   zz=.86+row*1.52
   for col in range(5):
    xx=bx+(col-2)*1.12
    cube('Outside window recess',(xx,fy-.015,zz),(.75,.11,.86),'darkmetal',.016)
    cube('Reflected window',(xx,fy-.08,zz),(.65,.028,.75),('glass' if (row+col+block)%4 else 'horizon'),.006)
    cube('Revealed exterior sill',(xx,fy-.105,zz-.445),(.84,.24,.055),'cream',.005)
    cube('Window transom',(xx-.082,fy-.112,zz),(.033,.016,.751),'trim')
 for x0,y0,z0 in [(-3.9,8.35,3.15),(-4.46,9.3,2.7)]:
  bar('Courtyard tree trunk',(x0+.2,y0,.0),(x0,y0,z0),.060,'bark')
  for kk in range(6):
   dx=(-1 if kk%2 else 1)*(.35+kk*.095);zz=z0-.86+.235*kk
   bar('Leafless branch',(x0,y0,zz-.60),(x0+dx,y0+.11,zz+.16),.017,'bark');bar('Slender raised twig',(x0+dx*.74,y0+.08,zz-.04),(x0+dx*1.19,y0-.04,zz+.43),.008,'bark')
 for j in range(19):cube('Cast iron fin',(-3.04+j*.127,3.37,.64),(.088,.17,.86),'cream',.027)
 for z in (.36,.94):bar('Heat pipe',(-3.8,3.45,z),(-.49,3.45,z),.02,'steel')
 # Actual desk and equipment silhouette; not billboards. Timber strata visible in closeups.
 cube('Writing surface',(-1.23,.40,.775),(2.62,1.08,.07),'oak',.032)
 cube('Edge binding',(-1.23,.40,.744),(2.58,1.052,.027),'veneer',.012)
 for x in (-2.43,-.042):
  for y in (-.03,.82):cube('Desk tube',(x,y,.38),(.049,.049,.74),'darkmetal',.007)
 cube('Drawer',(-2.12,.54,.52),(.54,.65,.40),'lower',.016)
 for z in (.48,.64):cube('Pull',(-2.12,.20,z),(.20,.03,.021),'steel',.006)
 # Left foreground, distinct run of trays; moving paper is separate.
 printerStart=len(static);x,y,z=-1.85,.34,.81
 cube('Printer chassis',(x,y,z+.124),(.62,.44,.248),'ink',.044)
 cube('Printer face',(x,y-.204,z+.13),(.57,.050,.185),'trim',.026)
 cube('Printer saddle',(x,y+.018,z+.259),(.58,.42,.078),'cream',.023)
 cube('ADF',(x-.024,y+.06,z+.317),(.46,.29,.047),'black',.015)
 # The back is the side visible in the repeated 40 mm shot. Real service-panel
 # breaks, plastic lips, rubber feet and shallow ventilation provide scale.
 cube('Rear service skin',(x,y+.225,z+.128),(.507,.011,.147),'darkmetal',.012)
 for a in range(13):
  cube('Shallow rear louvre',(x-.160+.027*a,y+.234,z+.149),(.015,.006,.047),'black',.002)
 for xx in (-.208,.208):
  for zz in (.098,.181):cylinder('Recess screw',(x+xx,y+.237,z+zz),.007,.004,'steel','y',v=10)
 for xx in (-.21,.21):
  for yy in (-.152,.152):cylinder('Rubber foot',(x+xx,y+yy,z+.008),.028,.016,'rubber',v=12)
 cube('Scanner lip',(x-.022,y+.056,z+.341),(.438,.278,.009),'darkmetal',.004)
 cube('Registration mark',(x+.176,y+.133,z+.346),(.052,.009,.0015),'foil')
 cube('Control',(x+.225,y-.155,z+.313),(.096,.085,.029),'screen',.005)
 cube('OLED',(x+.225,y-.166,z+.331),(.062,.035,.005),'mint')
 for i in range(4):cube('Sheet guides',(x-.23+i*.15,y-.24,z+.11),(.037,.042,.005),'steel')
 cube('Output slot',(x,y-.238,z+.13),(.47,.02,.034),'black',.007)
 cube('Output tray',(x,y-.33,z+.102),(.48,.25,.015),'darkmetal',.005)
 cube('Form',(x,y-.213,z+.128),(.225,.285,.0018),'paper',g='sheet')
 letter('Form small','ФОРМА   /   052',(x,y-.213,z+.130),.018,'ink','flat',g='sheet')
 # Set the real output within the reader's arm span. The camera can see paper
 # come out in profile; the reader is no longer reaching through the casing.
 ang=math.radians(138);ca,sa=cos(ang),sin(ang)
 for ob in static[printerStart:]+live['sheet']:
  xx,yy=ob.location.x-x,ob.location.y-y;ob.location.x=x+xx*ca-yy*sa;ob.location.y=y+xx*sa+yy*ca;ob.rotation_euler.z+=ang
 extra_pivots['sheet']=(x+.213*sa,y-.213*ca,.938)

 # Desk glass and paperwork; spare stationery is original incidental set dressing.
 cube('Desk glass',(-.77,.32,.82),(.69,.51,.014),'glass',.009)
 for j in range(4):
  cube('Document pile',(-.35,.64,.823+j*.005),(.26,.32,.006),'paper',.001,(0,0,-.045*j))
 cylinder('Pencil cup',(-.38,.74,.90),.047,.17,'steel')
 for j in range(5):bar('Pencil',(-.40+j*.010,.74,.92),(-.419+j*.018,.745,1.045+j*.005),.003,'ochre')
 # Two visibly identical visitor seats. All four floor contacts and back tension rails modelled.
 def chair(x,y):
  cube('Vinyl chair seat',(x,y,.46),(.49,.47,.088),'seat',.039)
  cube('Vinyl back',(x,y+.221,.76),(.485,.064,.30),'seat',.026,(-.12,0,0))
  for side in (-1,1):
   bar('Chrome support',(x+side*.21,y-.18,.42),(x+side*.244,y-.226,.025),.015,'steel')
   bar('Chrome support',(x+side*.205,y+.185,.93),(x+side*.243,y+.24,.025),.014,'steel')
   for k in (-1,1):cylinder('Chair foot',(x+side*.244,y+k*.231,.016),.021,.025,'black')
  bar('Cross member',(x-.21,y+.18,.39),(x+.21,y+.18,.39),.015,'darkmetal')
 chair(-1.28,1.50);chair(-.47,1.50)
 # Lockers, binders differentiated by ribs and worn label slots.
 for i in range(2):
  x=-3.68+i*.61
  cube('Locker',(x,2.36,.95),(.59,.51,1.9),'steel',.022)
  cube('Locker front',(x,2.09,.95),(.51,.033,1.79),'lower',.010)
  for j in range(5):cube('Louvers',(x,2.063,1.70-j*.047),(.33,.010,.008),'ink')
  cube('Locker pull',(x+.17,2.045,.98),(.026,.039,.12),'steel',.007)
 cube('Files cabinet',(3.7,1.28,1.07),(.58,2.65,2.14),'veneer',.012)
 for k in range(3):
  z=.22+k*.66
  cube('Shelf',(3.37,1.28,z),(.24,2.5,.04),'oak')
  for j in range(12):
   y=.19+j*.194
   cube('Binder',(3.40,y,z+.275),(.17,.142,.5),('ink','blue','russet','mail','seat')[(j+k)%5],.007)
   cube('Spine ticket',(3.309,y,z+.316),(.007,.09,.16),'paper')
 # Rear clock and municipal signage, no actual registered insignia.
 cylinder('Clock surround',(.64,3.60,2.31),.225,.05,'darkmetal','y',v=56)
 cylinder('Clock enamel',(.64,3.562,2.31),.201,.018,'paper','y',v=56)
 for k in range(12):
  a=k*pi/6
  bar('Hour mark',(.64+.168*sin(a),3.549,2.31+.168*cos(a)),(.64+.187*sin(a),3.549,2.31+.187*cos(a)),.004,'ink')
 for a,ln in ((pi*1.033,.095),(pi*.40,.151)):
  bar('Hand',(.64,3.54,2.31),(.64+ln*sin(a),3.54,2.31+ln*cos(a)),.007,'ink')
 cube('Wall sign',(.66,3.56,1.65),(1.40,.065,.54),'blue',.018)
 letter('Wall ID','ПАТРУЛЬ  52',(.66,3.515,1.72),.18,'paper')
 letter('Wall dept','ДЕЖУРНАЯ ЧАСТЬ',(.66,3.515,1.50),.100,'paper')
 for x in (-2.47,.34,2.75):
  cube('Lamp housing',(x,-.55,2.91),(1.43,.30,.080),'ink',.013)
  cube('Diffuser',(x,-.55,2.865),(1.29,.236,.032),'cold',.008)
def square(animated_van=False):
 cube('Dry asphalt',(0,1,-.155),(45,38,.3),'tarmac')
 # Mixed concrete kerbs, painted traffic marks, catch basin and structure.
 for k in range(11):
  floor_line((k-5)*2.65,1.4,.065,5.25,'mark')
 for j in range(-8,9):
  cube('Kerb',(j*.99,7.5,.095),(.97,.29,.19),'wall',.027)
 for k in range(12):
  x=rng.uniform(-8,8);y=rng.uniform(-3,6);a=rng.uniform(-.75,.75);floor_line(x,y,rng.uniform(.25,.68),.022,'asphalt2',a)
 cube('Storm grid',(3.05,.82,.016),(.57,.47,.013),'darkmetal')
 for k in range(8):cube('Grid bars',(2.814+k*.068,.82,.028),(.023,.44,.021),'steel')
 # High flat-roof TM and service doors provide reverse-shot landmarks.
 cube('Mall',(0,10.15,2.9),(32,4.25,5.8),'wall',.04)
 cube('Mall plinth',(0,7.97,.45),(32,.16,.9),'terra')
 cube('Canopy',(0,7.56,3.31),(31,.98,.17),'blue',.038)
 for k in range(15):
  x=-14+k*2
  cube('Tall window',(x,7.94,2.25),(1.63,.045,2.22),'glass',.014)
  cube('Lintel',(x,7.88,2.89),(1.6,.067,.048),'trim')
 cube('Mall band',(-4.3,7.94,4.26),(7.7,.095,.99),'blue',.03)
 letter('Mall lettering','ТОРГОВЫЙ  ДВОР',(-4.3,7.871,4.35),.52,'white')
 letter('Mall under','ГОРОДСКИЕ  РЯДЫ     /     ВХОД  02',(-4.3,7.866,3.99),.12,'trim')
 cube('Service door',(6.2,7.85,1.28),(2.59,.18,2.56),'darkmetal')
 for k in range(14):cube('Door seam',(6.2,7.745,.15+k*.165),(2.48,.025,.02),'steel')
 # Simplified recognisable delivery van with bevelled body, windscreen, panels and tread.
 vehicle_start=len(static);vx,vy=3.72,3.35
 cube('Frame',(vx,vy,.64),(1.73,3.91,.54),'yellow',.18)
 cube('Cargo',(vx,vy+.55,1.31),(1.72,2.55,1.17),'yellow',.14)
 cube('Cab',(vx,vy-1.11,1.20),(1.63,1.03,.98),'yellow',.14)
 cube('Windshield',(vx,vy-1.66,1.42),(1.39,.065,.48),'glass',.058,(-.19,0,0))
 for side in (-1,1):
  cube('Cab glass',(vx+side*.819,vy-1.09,1.42),(.040,.77,.42),'glass',.045)
  cube('Sill',(vx+side*.874,vy+.29,.87),(.034,2.81,.06),'ink',.012)
  for yo in (-1.2,1.20):
   cylinder('Tyre',(vx+side*.849,vy+yo,.39),.39,.205,'rubber','x',v=24)
   cylinder('Wheel hub',(vx+side*.963,vy+yo,.39),.207,.034,'steel','x',v=20)
  cube('Headlamp',(vx+side*.59,vy-1.966,.82),(.32,.048,.125),'white',.018)
 cube('Bumper',(vx,vy-2.0,.53),(1.73,.11,.14),'black',.025)
 if which=='set02':
  for dx in (-.39,.29):
   bar('Wiper lever',(vx+dx-.20,vy-1.715,1.265),(vx+dx+.10,vy-1.724,1.413),.010,'darkmetal')
   bar('Wiper blade',(vx+dx-.01,vy-1.731,1.345),(vx+dx+.25,vy-1.732,1.486),.010,'rubber')
  # Its original carbon copy, not a screen overlay or a generic held sheet.
  px,py,pz=3.40,1.601,1.409
  cube('Blue carbon form',(px,py,pz),(.196,.0028,.132),'pool2',.001,g='bluecopy')
  for j in range(4):cube('Carbon fields',(px-.010,py-.002,pz+.042-j*.019),(.148 if j%2==0 else .109,.001,.002),'blue',g='bluecopy')
  letter('Carbon label','031',(px+.043,py-.003,pz-.045),.024,'ink',g='bluecopy')
  extra_pivots['bluecopy']=(px,py,pz)

 if animated_van:
  live['delivery']=static[vehicle_start:];del static[vehicle_start:];extra_pivots['delivery']=(vx,vy,0)
 # Segmented tarp grid with two named shape states, no random rigid body simulation.
 nx,ny=19,11;verts=[];faces=[]
 for j in range(ny):
  for i in range(nx):
   u=i/(nx-1);v=j/(ny-1);verts.append((-1.15+u*3.1,-.10+v*1.8,.045+.13*(1-u)*sin(v*pi*6)**2+.03*sin(u*pi*5+v)))
 for j in range(ny-1):
  for i in range(nx-1):a=j*nx+i;faces.append((a,a+1,a+1+nx,a+nx))
 me=bpy.data.meshes.new('Stitched sheet');me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new('pool_cover',me);bpy.context.collection.objects.link(o);o.data.materials.append(M['pool']);o.data.materials.append(M['pool2'])
 for k,p in enumerate(me.polygons):p.material_index=int((k%(nx-1)) in (1,9,16));p.use_smooth=True
 o.shape_key_add(name='Basis')
 for name,power in (('lift',1.),('loose',-.52)):
  sk=o.shape_key_add(name=name)
  for n,b in enumerate(verts):
   u=n%nx/(nx-1);v=(n//nx)/(ny-1);w=sin(pi*u)**.65
   sk.data[n].co=(b[0]+.13*w*power,b[1]+.17*sin(pi*v)*w*power,b[2]+max(0,w*(.48+.34*sin(2.4*pi*v))*abs(power)))
 # Safety structure, fresh bolts, roll and reel clearly separate in depth.
 for x in (-2.86,1.88): 
  cube('Rubber base',(x,.11,.09),(.60,.43,.18),'rubber',.032)
  bar('Temporary post',(x,.11,.16),(x,.11,1.85),.043,'steel')
  for z in (.46,1.26):cube('Paint stripe',(x,.11,z),(.089,.087,.15),'danger')
 bar('Cross rail',(-2.86,.11,1.81),(1.88,.11,1.81),.037,'steel','rail')
 cylinder('Cover roll',(-1.36,1.95,.22),.19,1.24,'pool','x',v=24)
 if which=='set02':
  cx,cy=-2.885,2.60
  for yy in (cy-.219,cy+.219):
   cylinder('Reel disc',(cx,yy,.40),.405,.074,'veneer','y',g='reel',v=32)
   cylinder('Axle cup',(cx,yy+(.039 if yy>cy else -.039),.40),.079,.016,'steel','y',g='reel',v=16)
  for q in range(7):
   ang=q*2*pi/7;bar('Empty wooden spindle',(cx+.122*cos(ang),cy-.216,.40+.122*sin(ang)),(cx+.122*cos(ang),cy+.216,.40+.122*sin(ang)),.024,'oak','reel')
  bar('Independent carrier arm',(cx,cy-.269,.40),(cx+.31,cy-.313,.718),.023,'steel','reelhandle')
  bar('Pull handle',(cx+.30,cy-.313,.718),(cx+.43,cy-.313,.718),.025,'darkmetal','reelhandle')
  cylinder('Hose coil',(cx,cy,.40),.314,.426,'ink','y',g='reelfill',v=24)
  extra_pivots['reel']=(cx,cy,.40);extra_pivots['reelfill']=(cx,cy,.40);extra_pivots['reelhandle']=(cx,cy,.40)
 else:
  for x in (-3.15,-2.62):cylinder('Reel sides',(x,2.6,.40),.405,.08,'veneer','x',v=24)
  cylinder('Hose coil',(-2.885,2.6,.40),.314,.50,'ink','x',v=24)
 # Far banks, green silhouettes and clouds as visible geography in reverse angles.
 for k in range(14):
  x=-17+k*2.7;y=11.4+rng.random()*3;s=1+rng.random()*.4
  bar('Trunk',(x,y,0),(x+.1,y,2.2*s),.16,'bark')
  for q in range(3):sphr('Tree crown',(x+(q-1)*.52,y,2.6*s+.15*(q%2)),(.97,.86,1.23*s),'leafhi' if q==1 else 'leaf',seg=10)
 for x,y in ((-6,5),(6,2),(-7,-3)):
  cylinder('Light pole',(x,y,2.7),.064,5.4,'darkmetal');bar('Arm',(x,y,5.32),(x+.64,y,5.32),.036,'darkmetal');cube('Head',(x+.65,y,5.27),(.51,.24,.1),'steel',.033)
def serviceRig():
 # Stand positions are the surveyed authored metres used in numerically baked tracks.
 # Darker pads/stitching make the release readable without captions or audio.
 for x in (-.77,.68):
  cube('Wet chalk patch',(x,.13,.017),(.75,.49,.014),'asphalt2',.004)
  for yy in (-.18,.40):floor_line(x,yy,.65,.025,'mark')
 # Portable triangular stabilizer. Lateral travel is authored; all parts share its pivot.
 x,y=-1.24,.13
 for xx,yy in ((-.23,-.16),(.23,-.16),(0,.22)):
  bar('Folding steel tube',(x+xx,y+yy,.04),(x,y,1.58),.028,'steel','brace')
  cube('Folding foot',(x+xx,y+yy,.034),(.16,.095,.055),'rubber',.012,g='brace')
 for z in (.64,1.06):cube('Hazard sleeve',(x,y,z),(.066,.065,.13),'danger',.014,g='brace')
 cube('Brace shelf',(x,y,1.62),(.22,.15,.07),'ochre',.017,g='brace')
 # Bevelled wooden stop with an actual inclined top and a pale wear surface.
 x,y=-.76,-.07
 vv=[(-.19,-.09,.0),(.19,-.09,.0),(.19,.09,.0),(-.19,.09,.0),(-.19,-.09,.025),(.19,-.09,.139),(.19,.09,.139),(-.19,.09,.025)]
 mm=bpy.data.meshes.new('Wedge section');mm.from_pydata([(x+a,y+b,c+.016) for a,b,c in vv],[],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]);mm.update();oo=bpy.data.objects.new('Wedge',mm);bpy.context.collection.objects.link(oo);tuck(oo,'Wedge','oak','wedge')
 # Movable inspected bracket and the separate striped receiver box.
 cube('Rail coupler',(.26,.11,1.79),(.22,.095,.13),'darkmetal',.019,g='coupler')
 cube('Chalk line',(.27,.055,1.79),(.085,.012,.024),'pool2',.002,g='coupler')
 cylinder('Coupler pin',(.30,.044,1.82),.018,.021,'ochre','y','coupler')
 bx,by=.81,-.29
 cube('Storage case floor',(bx,by,.28),(.61,.36,.065),'blue',.018)
 for sy in (-1,1):cube('Storage case wall',(bx,by+sy*.165,.355),(.61,.028,.16),'blue',.008)
 for sx in (-1,1):cube('Storage case wall',(bx+sx*.29,by,.355),(.028,.33,.16),'blue',.008)
 for sx in (-1,1):
  for sy in (-1,1):cube('Case riser',(bx+sx*.22,by+sy*.12,.13),(.04,.04,.26),'steel',.004)
 for j in range(3):cube('Folded towel',(.60+j*.004,.55,.72+j*.016),(.20,.17,.025),'cream',.012,g='rag')
 # Number-free phone for the optical reaction; no prose, archive or hidden mission.
 cube('Phone body',(-.48,.43,1.02),(.066,.016,.132),'ink',.009,g='phone')
 cube('Phone screen',(-.48,.419,1.02),(.057,.003,.108),'mint',.003,g='phone')
 if which=='set03':
  # A separate replacement collar has TWO legible blue marks. The old one in
  # the receiver case and the single marked temporary remedy are not the same.
  cube('Replacement collar',(.26,.11,1.79),(.258,.116,.147),'darkmetal',.019,g='replacement')
  for xx in (.222,.290):cube('Double mark',(xx,.042,1.795),(.022,.014,.078),'pool2',.002,g='replacement')
  extra_pivots['replacement']=(.26,.11,1.79)
  # Blank field form, without any confidential text. Neutral scored grid for the
  # actor's real covering and supporting fingertips. Unissued props default off.
  fx,fy,fz=-.67,1.08,1.02
  cube('Fold-back card',(fx,fy,fz-.007),(.237,.319,.009),'veneer',.003,g='actform')
  cube('Form sheet',(fx,fy,fz),(.227,.309,.003),'paper',.001,g='actform')
  for idx in range(7):cube('Ruled fields',(fx,fy-.102+idx*.029,fz+.0025),(.185,.0018,.001),'blue',g='actform')
  for xx in (-.093,-.012,.094):cube('Printed column',(fx+xx,fy-.017,fz+.0025),(.0018,.176,.001),'blue',g='actform')
  cube('Form top clip',(fx,fy+.133,fz+.005),(.072,.014,.006),'darkmetal',.002,g='actform');extra_pivots['actform']=(fx,fy,fz)
  for i in range(3):sphr('Loosened chalk',(.33+i*.019,.057+i*.006,1.75-i*.008),(.008+.002*i,.006,.009),'cream','chalk',seg=9)
  extra_pivots['chalk']=(.35,.067,1.741)
  cube('White witness ribbon',(.16,.109,1.861),(.115,.031,.003),'paper',.001,g='ribbon_tip');extra_pivots['ribbon_tip']=(.21,.109,1.861)

  cx,cy=-.91,2.25
  cube('Folding cart bed',(cx,cy,.31),(.98,.51,.084),'ochre',.026,g='cart')
  for xx in (-.44,.44):
   for yy in (-.21,.21):bar('Folding frame',(cx+xx,cy+yy,.222),(cx+xx*.78,cy+yy,.314),.019,'steel','cart')
  for yy in (-.21,.21):bar('Folded handle upright',(cx-.42,cy+yy,.33),(cx-.55,cy+yy,.92),.025,'darkmetal','cart')
  bar('Horizontal push handle',(cx-.55,cy-.21,.92),(cx-.55,cy+.21,.92),.026,'steel','cart')
  for i,(xx,yy) in enumerate([(-.35,-.223),(.35,-.223),(-.35,.223),(.35,.223)]):
   name='cartwheel_'+str(i);pa=(cx+xx,cy+yy,.125);cylinder('Rubber wheel',pa,.125,.076,'rubber','y',name,v=22)
   off=.044*(-1 if yy<0 else 1);cylinder('Spoked hub',(pa[0],pa[1]+off,pa[2]),.072,.013,'steel','y',name,v=16)
   bar('Wheel spoke',(pa[0]-.058,pa[1]+off*1.22,pa[2]),(pa[0]+.058,pa[1]+off*1.22,pa[2]),.010,'ochre',name);extra_pivots[name]=pa
  extra_pivots['cart']=(cx,cy,.31)

 for i in range(4):cube('Phone strip',(-.485,.417,1.055-i*.018),(.033,.002,.003),'blue',g='phone')
def join(parts,name,pivot=None):
 if not parts:return
 bpy.ops.object.select_all(action='DESELECT');a=parts[0]
 for o in parts:o.select_set(True)
 bpy.context.view_layer.objects.active=a
 if len(parts)>1:bpy.ops.object.join()
 a.name=name
 if pivot is not None:
  bpy.context.scene.cursor.location=pivot;bpy.ops.object.origin_set(type='ORIGIN_CURSOR',center='MEDIAN')
 return a
extra_pivots={}
if which=='set01':
 office();bpy.context.view_layer.update();sys.path.insert(0,str(Path(__file__).resolve().parent));from finish_office import prepare
 prepare(M,static+sum(live.values(),[]))
elif which=='set02':square()
elif which=='set03':square();serviceRig()
elif which=='set06':
 sys.path.insert(0,str(Path(__file__).resolve().parent))
 from wet_yard import build
 build(globals())
elif which in ('set04','set05'):
 sys.path.insert(0,str(Path(__file__).resolve().parent))
 from locations import build
 build(which,globals())
else:raise SystemExit('unknown set '+which)
by={}
for o in static:by.setdefault(o.data.materials[0].name,[]).append(o)
for m,parts in by.items():join(parts,'set_'+m,(0,0,0))
for name,parts in live.items():join(parts,name,{'door':(3.02,3.67,0),'sheet':(-1.85,.127,.938),'rail':(-2.86,.11,1.81),'brace':(-1.24,.13,0),'wedge':(-.76,-.07,.016),'coupler':(.26,.11,1.79),'rag':(.60,.55,.72),'phone':(-.48,.43,1.02),**extra_pivots}[name])
bpy.ops.export_scene.gltf(filepath=str(output/(which+'.glb')),export_format='GLB',export_animations=False,export_morph=True,export_morph_normal=False,export_extras=False,export_lights=False,export_cameras=False)
print('OUTPUT SET',which,(output/(which+'.glb')).stat().st_size)
