"""Original campaign locations in the common metre space. The helper kit comes from build_set.py."""
from math import pi,sin,cos
import math
import bpy
from mathutils import Vector
def add_faces(name,verts,faces,material,group,k):
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);return k['tuck'](o,name,material,group)
def surf(name,v,m,g,k):
 return add_faces(name,v,[tuple(range(len(v)))],m,g,k)
def pivot(k,name,xyz):
 k['extra_pivots'][name]=xyz
def photo_plane(k,node,c,w,h):
 x,y,z=c
 vv=[(x-w/2,y,z-h/2),(x+w/2,y,z-h/2),(x+w/2,y,z+h/2),(x-w/2,y,z+h/2)]
 o=surf(node,vv,'screen',node,k);uv=o.data.uv_layers.new(name='local screen 0-1')
 for p in o.data.polygons:
  for i,q in zip(p.loop_indices,[(0,0),(1,0),(1,1),(0,1)]):uv.data[i].uv=q
 pivot(k,node,c)
def surface_mats(k):
 extra=[('dash','28353b',.59,.08,0),('upholstery','4c6267',.90,0,0),('stitch','788884',.83,0,0),('midnight','1c2a38',.8,.05,0),('body','375d67',.31,.48,0),
 ('signal','f0a563',.50,.10,.55),('markerblue','78b7ca',.40,.16,.50),('wet','494e53',.26,.15,0),('puddle','576c73',.14,.28,0),('purplebrick','8a7679',.84,0,0),
 ('custard','c3b790',.82,0,0),('sage','8ba18e',.70,.04,0),('greycloth','929b92',.93,0,0),('grip','314547',.82,0,0),
 ('glossBlue','4c98b2',.35,.13,0),('poster','bdc7ab',.87,0,0),('cord','ccb986',.88,0,0),('tealmail','509f9c',.68,0,0),('buff','b09b78',.73,0,0)]
 for n,c,r,m,e in extra:
  if n not in k['M']:k['mat'](n,c,r,m,e)
 if 'clear_glass' not in k['M']:
  k['mat']('clear_glass','9cc8cf',.19,.06,0);mat=k['M']['clear_glass'];bs=mat.node_tree.nodes.get('Principled BSDF');bs.inputs['Alpha'].default_value=.15
def street_shell(k,wet=False,dusk=False):
 cu,ba,sp,cy=k['cube'],k['bar'],k['sphr'],k['cylinder']
 cu('Street slab',(0,0,-.17),(42,41,.32),'wet' if wet else 'tarmac')
 for i in range(-6,7):
  for yy in (-3.26,3.8):
   cu('Kerb block',(i*.98,yy,.078),(.965,.24,.155),'wall',.017)
 for i in range(7):
  cu('Road paint',(-8.1+i*2.7,-1.92,.005),(1.0,.068,.013),'mark')
 for idx,(x,y,ww,hh,cm) in enumerate([(-7,9,6.1,5.7,'wall'),(.1,10.4,6.8,7.2,'purplebrick'),(7.5,10,6.4,5.9,'sage'),(-10,-8,8,6,'terra'),(3,-11,11,8,'wall')]):
  cu('Residential facade',(x,y,hh*.5),(ww,2.95,hh),cm,.044)
  edge=y-1.49 if y>0 else y+1.49
  for a in range(4):
   for j in range(3):
    xx=x+(a-1.5)*ww*.22;zz=.88+j*hh*.28
    cu('Casement',(xx,edge,zz),(ww*.135,.074,.72),'trim',.013);cu('Pane',(xx,edge+(-.042 if y>0 else .042),zz),(ww*.12,.028,.60),('pane' if (a+2*j+idx)%4==0 else 'glass'))
  cu('Parapet',(x,y,hh),(ww+.19,3.12,.15),'darkmetal',.019)
 for x,y in [(-5,3.70),(5,-3.15),(7,4.35)]:
  cy('Lamp standard',(x,y,2.6),.055,5.2,'darkmetal');ba('Swan neck',(x,y,5.1),(x+.54,y,5.3),.038,'steel');cu('Lamp head',(x+.62,y,5.28),(.44,.19,.09),'cream',.024)
  if dusk:cu('Lamp light',(x+.62,y,5.22),(.40,.16,.024),'signal')
 for ix,(x,y) in enumerate([(-5.4,6.4),(4.5,6.1),(8.4,4.9),(-7.5,-4.6)]):
  ba('Young tree',(x,y,.0),(x+.04,y,2.06),.082,'bark')
  for j in range(3):sp('Crown',(x+(j-1)*.52,y+.12*(j%2),2.40+.44*(j%2)),(.82,.71,.86),'leafhi' if ix%2 else 'leaf',seg=12)
 if wet:
  for i,(x,y,s) in enumerate([(-2.2,-1.65,1.3),(2.32,1.4,.74),(.70,-2.14,.80),(-3.58,2.01,.92),(3.1,-.44,1.0)]):
   verts=[(x+cos(j*2*pi/19)*s*(1+.1*sin(j*4)),y+sin(j*2*pi/19)*s*.36*(1+.08*cos(j*2)),.010) for j in range(19)]
   surf('Standing rain',verts,'puddle',None,k)
   for j in range(3):cu('Pavement reflected window',(x+.26*s*j-.29,y+.061*j,.018),(.064,.12+j*.027,.006),'horizon',.002)
def car(k):
 surface_mats(k);street_shell(k,True,True)
 cu,cy,ba,le,sp=k['cube'],k['cylinder'],k['bar'],k['letter'],k['sphr']
 # A complete, intentionally unbranded four-door patrol car. The open part is a
 # genuine hinge and the cockpit is visible; useful props remain attached to it.
 cu('Floor pan',(0,.05,.30),(1.66,3.59,.26),'midnight',.075)
 for x in (-.87,.87):
  for y in (-1.10,1.13):
   cy('Tyre',(x,y,.33),.33,.174,'rubber','x',v=32);cy('Wheel',(x+(.09 if x>0 else -.09),y,.33),.196,.024,'steel','x',v=24)
   for i in range(5):
    aa=i*2*pi/5;cy('Lug',(x+(.109 if x>0 else -.109),y+.113*sin(aa),.33+.113*cos(aa)),.018,.012,'darkmetal','x',v=8)
 for x in (-.838,.838):
  cu('Sill',(x,.12,.43),(.105,2.91,.13),'body',.037)
  cu('Rear flank',(x,1.16,.65),(.130,.88,.40),'body',.046)
 cu('Hood',(0,-1.30,.72),(1.65,1.04,.21),'body',.080)
 cu('Nose',(0,-1.80,.55),(1.68,.22,.38),'body',.070);cu('Front skirt',(0,-1.91,.37),(1.69,.13,.11),'midnight',.037)
 cu('Grille',(0,-1.923,.58),(.73,.025,.146),'dash',.017)
 for q in range(8):cu('Grille slot',(-.302+.086*q,-1.944,.58),(.045,.009,.094),'darkmetal',.003)
 for x in (-.59,.59):cu('Headlight',(x,-1.912,.67),(.35,.030,.112),'cold',.025)
 cu('Tail',(0,1.63,.65),(1.67,.53,.42),'body',.078)
 for x in (-.59,.59):cu('Tail light',(x,1.906,.73),(.37,.026,.13),'danger',.018)
 cu('Rear bumper',(0,1.92,.41),(1.72,.14,.12),'midnight',.049)
 for x in (-.75,.75):
  ba('A pillar',(x,-.80,.84),(x*.89,-.40,1.39),.045,'body');ba('C pillar',(x*1.04,1.30,.82),(x*.90,.91,1.37),.064,'body')
  ba('Roof gutter',(x*.90,-.40,1.405),(x*.90,.92,1.39),.032,'trim')
  cu('B pillar',(x*1.03,.22,1.10),(.081,.10,.59),'body',.015)
 cu('Roof shell',(0,.25,1.417),(1.43,1.36,.093),'body',.043);cu('Headliner',(0,.25,1.362),(1.36,1.28,.032),'cream',.017)
 surf('Windshield',[(-.76,-.77,.85),(.76,-.77,.85),(.65,-.41,1.371),(-.65,-.41,1.371)],'clear_glass',None,k)
 surf('Rear screen',[(-.76,1.28,.88),(-.65,.91,1.36),(.65,.91,1.36),(.76,1.28,.88)],'clear_glass',None,k)
 for x in (-.40,.37):ba('Wiper',(x-.22,-.77,.858),(x+.18,-.71,.922),.008,'rubber')
 # Left and right doors have separate unambiguous pivots; every component
 # belongs to its door, including the mirror and the inside release lever.
 for side,name in ((-1,'leftdoor'),(1,'rightdoor')):
  x=side*.835;y=-.13
  cu('Door skin',(x,y,.666),(.073,.86,.480),'body',.036,g=name)
  cu('Door liner',(x-side*.050,y,.67),(.045,.796,.38),'upholstery',.019,g=name)
  cu('Armrest',(x-side*.074,y,.707),(.056,.41,.054),'dash',.013,g=name)
  cu('Door handle',(x+side*.046,y+.23,.803),(.027,.106,.024),'steel',.008,g=name)
  cu('Door belt trim',(x,y,.910),(.084,.84,.025),'trim',.007,g=name)
  ba('Window guide',(x,y+.39,.925),(x-side*.100,y+.39,1.36),.022,'body',name)
  ba('Window front',(x,y-.40,.92),(x-side*.104,y-.20,1.35),.021,'body',name)
  surf('Side window',[(x,y-.39,.92),(x,y+.37,.92),(x-side*.10,y+.37,1.34),(x-side*.10,y-.18,1.34)],'clear_glass',name,k)
  ba('Mirror stalk',(x,y-.35,.934),(x+side*.14,y-.37,1.00),.025,'dash',name)
  cu('Mirror casing',(x+side*.19,y-.38,1.025),(.145,.118,.098),'body',.026,g=name)
  cu('Mirror face',(x+side*.19,y-.30,1.025),(.128,.009,.077),'pane',.009,g=name);pivot(k,name,(x,-.55,.65))
 # Rear hatch pivots up, instead of hiding a solid trunk lid with a fade.
 cu('Boot lid',(0,1.51,.902),(1.56,.64,.082),'body',.039,g='hatch');cu('Trunk well',(0,1.45,.60),(1.43,.58,.10),'dash',.022)
 pivot(k,'hatch',(0,1.19,.89))
 for x in (-.40,.40):
  cu('Front cushion',(x,-.025,.433),(.54,.55,.137),'upholstery',.062)
  cu('Back cushion',(x,.225,.755),(.54,.128,.64),'upholstery',.050,(-.13,0,0))
  cu('Head restraint',(x,.287,1.13),(.308,.113,.191),'upholstery',.036)
  for xx in (-.095,.095):ba('Head post',(x+xx,.258,.983),(x+xx,.283,1.115),.009,'steel')
  for xx in (-.197,.197):ba('Seat seam',(x+xx,-.227,.499),(x+xx,.161,.500),.003,'stitch')
 cu('Rear bench',(0,.755,.45),(1.35,.46,.126),'upholstery',.05);cu('Rear back',(0,.962,.73),(1.38,.118,.53),'upholstery',.044)
 cu('Dashboard',(0,-.629,.808),(1.46,.315,.177),'dash',.049);cu('Velvet cap',(0,-.628,.912),(1.47,.34,.050),'midnight',.025)
 cu('Instrument binnacle',(-.405,-.549,.933),(.437,.19,.159),'midnight',.042)
 for xx in (-.497,-.326):
  cy('Cluster bezel',(xx,-.449,.940),.068,.022,'steel','y',v=32);cy('Gauge face',(xx,-.431,.940),.058,.012,'dash','y',v=32)
  for j in range(10):
   a=-pi*.69+j*pi*.15
   ba('Gauge mark',(xx+.044*sin(a),-.417,.94+.044*cos(a)),(xx+.052*sin(a),-.416,.94+.052*cos(a)),.0018,'signal')
  ba('Speed needle',(xx,-.411,.94),(xx-.027,-.412,.973),.0025,'signal')
 # Steering wheel in driver reach, with actual circular opening.
 bpy.ops.mesh.primitive_torus_add(location=(-.405,-.355,.896),rotation=(pi/2-.24,0,0),major_radius=.143,minor_radius=.017,major_segments=38,minor_segments=8)
 k['tuck'](bpy.context.object,'Steering wheel','grip')
 for a in (pi/2,pi*1.5,pi):ba('Wheel spoke',(-.405,-.353,.895),(-.405+.124*sin(a),-.353,.896+.124*cos(a)),.013,'dash')
 cu('Instrument display',(.045,-.453,.85),(.212,.029,.094),'screen',.009)
 le('Radio frequency','52   /   01',(.045,-.432,.85),.033,'mint','back')
 cu('Mirror stem',(0,-.378,1.312),(.022,.055,.083),'dash',.006)
 cu('Inside mirror',(0,-.373,1.257),(.22,.038,.061),'dash',.010)
 cu('Mirror optical face',(0,-.346,1.258),(.204,.009,.047),'pane',.006)
 cu('Console',(0,.024,.52),(.18,.46,.13),'dash',.022)
 ba('Shifter',(0,-.15,.53),(0,-.164,.664),.014,'steel');sp('Shifter knob',(0,-.164,.666),(.024,.024,.028),'grip')
 cu('Lightbar base',(0,.13,1.491),(.932,.185,.054),'midnight',.020)
 for i in range(8):cu('Beacon lens',(-.394+i*.113,.13,1.528),(.104,.159,.059),'markerblue' if i<4 else 'danger',.012)
 # Incident items: reader-friendly silhouettes, not floating billboards.
 cy('Vacuum flask',(-.41,1.45,.985),.043,.164,'steel',g='flask',v=22)
 cy('Flask lid',(-.41,1.45,1.09),.043,.051,'darkmetal',g='flask',v=22);pivot(k,'flask',(-.41,1.45,.98))
 cu('Thermal foil',(.90,-.47,1.04),(.22,.18,.018),'foil',.006,(.12,-.36,.24),g='foilcloth');pivot(k,'foilcloth',(.90,-.47,1.04))
 cu('Ruled log',(.34,.02,.512),(.23,.31,.013),'paper',.005,g='logbook')
 for j in range(8):cu('Log line',(.34,-.099+j*.025,.521),(.19,.0015,.001),'blue',g='logbook')
 pivot(k,'logbook',(.34,.02,.512))
 sp('Drop on ruled paper',(.32,.107,.527),(.0061,.0097,.0038),'clear_glass','waterdrop',seg=12);pivot(k,'waterdrop',(.32,.107,.527))
def booth(k):
 surface_mats(k);k['square'](animated_van=True)
 cu,cy,ba,sp,le=k['cube'],k['cylinder'],k['bar'],k['sphr'],k['letter']
 # Foldable booth with readable front/back, a chair and counter that have
 # separate roots for putting the stool in the cage versus in front of camera.
 for x in (-3.17,-1.37):
  for y in (3.40,4.75):ba('Square tube',(x,y,.03),(x,y,2.10),.026,'steel')
 cu('Awning',(-2.26,4.05,2.15),(2.23,1.71,.13),'cream',.024)
 for j in range(6):cu('Awning stripe',(-3.16+.355*j,4.05,2.222),(.167,1.69,.014),'tealmail')
 cu('Booth counter',(-2.85,4.1,.86),(.51,1.09,.064),'oak',.026)
 for y in (3.69,4.55):ba('Counter leg',(-2.83,y,.02),(-2.83,y,.845),.025,'darkmetal')
 cu('Monitor case',(-2.84,4.32,1.19),(.475,.066,.320),'midnight',.018)
 cu('Monitor aperture',(-2.84,4.279,1.19),(.434,.016,.276),'screen',.007)
 # Isolated mapped front panel. The same physical screen stays dark if the
 # current seat is not actually entitled to a portrait; no public image baked.
 photo_plane(k,'monitor_face',(-2.84,4.267,1.19),.403,.253)
 ba('Monitor riser',(-2.84,4.32,.89),(-2.84,4.32,1.06),.023,'steel')
 for x in (-1.78,-.60):
  cu('Panel shoe',(x,3.41,.048),(.26,.26,.092),'rubber',.014)
 for x in (-1.78,-.6):ba('Gate upright',(x,3.42,.09),(x,3.42,1.51),.031,'darkmetal','gate')
 for z in (.18,1.42):ba('Gate edge',(-1.78,3.42,z),(-.61,3.42,z),.027,'darkmetal','gate')
 for j in range(8):ba('Safe mesh wire',(-1.71+j*.146,3.42,.21),(-1.71+j*.146,3.42,1.41),.005,'steel','gate')
 for j in range(5):ba('Safe cross wire',(-1.71,3.42,.28+j*.23),(-.65,3.42,.28+j*.23),.005,'steel','gate')
 pivot(k,'gate',(-1.78,3.42,0))
 x,y=-1.52,2.88
 cu('Folded seat',(x,y,.456),(.44,.38,.064),'seat',.030,g='chair')
 cu('Chair back',(x,y+.154,.715),(.43,.066,.19),'seat',.028,g='chair')
 for xx in (-.168,.168):
  ba('Chair strut',(x+xx,y-.22,.024),(x+xx,y+.16,.75),.012,'steel','chair')
  ba('Chair strut',(x+xx,y+.205,.025),(x+xx,y-.16,.48),.012,'steel','chair')
 pivot(k,'chair',(x,y,0))
 cu('Swivel sign',(-1.83,3.88,1.09),(.51,.037,.20),'paper',.012,g='board')
 le('Front lettering','УЧЕБНЫЙ',(-1.83,3.85,1.09),.071,'ink',g='board')
 backside=le('Reverse lettering','ДЛЯ СЪЁМКИ',(-1.83,3.908,1.09),.063,'ink',g='board');backside.rotation_euler.z=pi
 ba('Signpost',(-1.83,3.88,.04),(-1.83,3.88,1.075),.024,'steel','board');pivot(k,'board',(-1.83,3.88,0))
 for dx in (-.25,.25):
  for dy in (-.32,.28):sp('Soft wheel',(.46+dx,1.05+dy,.25),(.12,.13,.15),'blue',g='prize')
 sp('Inflatable hull',(.46,1.05,.34),(.38,.57,.21),'glossBlue',g='prize');sp('Soft cabin',(.46,1.15,.50),(.31,.28,.20),'pool2',g='prize')
 for i in range(5):cu('Heat-sealed stitch',(.46-.21+i*.108,.61,.35),(.051,.013,.012),'white',.003,g='prize')
 for xx in (.105,.815):
  ba('Left and right transport strap',(xx,1.02,.47),(xx,1.00,.535),.015,'cord','prize')
  ba('Carrier loop crossbar',(xx,1.00,.535),(xx,1.14,.535),.015,'cord','prize')
  ba('Carrier loop return',(xx,1.14,.535),(xx,1.16,.47),.015,'cord','prize')
 ba('Carry handle',(.38,1.51,.43),(.53,1.51,.43),.022,'cord','prize');pivot(k,'prize',(.46,1.05,.16))
 for yy in (-.07,.04):cy('Rolled spare sock',(.71,.64+yy,.425),.035,.13,'greycloth','x','pair',v=16)
 pivot(k,'pair',(.71,.64,.43))
 cy('Steel flask',(-.04,1.91,.131),.048,.25,'steel',g='flask',v=20);cy('Flask lid',(-.04,1.91,.279),.049,.058,'darkmetal',g='flask',v=20);pivot(k,'flask',(-.04,1.91,.12))
 # The two posts move as objects. Floor graphics are fixed surveying marks.
 for i,(px,py) in enumerate([(-.39,2.52),(.75,2.62)]):
  name='post_'+str(i);cy('Cast queue base',(px,py,.055),.15,.095,'rubber',g=name,v=20)
  cy('Removable queue stem',(px,py,.57),.028,1.06,'steel',g=name,v=16)
  cy('Post band',(px,py,.92),.033,.125,'ochre',g=name,v=16);sp('Post cap',(px,py,1.112),(.041,.041,.045),'darkmetal',g=name)
  pivot(k,name,(px,py,.02))
 # Loose old sign and lashing separate from the underlying hinged gate.
 cu('Take-down slip',(-1.83,3.836,1.09),(.49,.008,.176),'mail',.004,g='oldboard');le('Old placard','ПУНКТ  2',(-1.83,3.828,1.09),.058,'ink',g='oldboard');pivot(k,'oldboard',(-1.83,3.836,1.09))
 for i in range(3):cy('Service tie',(-1.77,3.415,1.11+.015*i),.040,.012,'paper',g='gate_tie',v=18)
 ba('Loose tie end',(-1.77,3.40,1.10),(-1.71,3.40,.98),.009,'paper','gate_tie');pivot(k,'gate_tie',(-1.77,3.415,1.11))
 # A blank, local document sleeve can be carried without giving the other player
 # the approved image; the sole mapped photo panel is isolated above.
 cu('Parcel binding band',(-.04,1.90,.248),(.106,.098,.031),'paper',.008,g='flask_label');pivot(k,'flask_label',(-.04,1.90,.248))
def build(which,k):
 {'set04':car,'set05':booth}[which](k)
