"""Original end-of-rain practicals for the existing shared street, in metres."""
import math
from mathutils import Vector
from pathlib import Path
PI=math.pi
def details(w):
 box,rod,prop,put=w.box,w.rod,w.prop,w.put
 # A real, narrow counter with clear space below the sheet music. The metal
 # lip on the exterior jamb catches the pencil rather than leaving it aloft.
 box((-4.67,4.337,.766),(.59,.245,.040),'oak');box((-4.67,4.337,.739),(.575,.232,.014),'wax')
 for xx in (-4.906,-4.455):
  for yy in (4.248,4.425):rod((xx,yy,.045),(xx,yy,.738),.013,'darkmetal')
 box((-4.336,3.447,.890),(.35,.140,.026),'oak')
 box((-4.336,3.378,.907),(.35,.014,.025),'brass')
 # A real sliding door: the positive-Y passenger side has a full opening;
 # the seats, roof and individual windows remain attached to the van body.
 x,y,z=6.70,-.64,0;n='e04_van';door=prop('e04_van_door',(6.72,.079,.45))
 box((x,y,.427),(2.93,1.29,.21),'darkmetal',n);box((x,y,.570),(2.88,1.25,.071),'rubber',n)
 box((x,y,1.732),(2.94,1.40,.123),'label',n)
 box((x-1.46,y,1.05),(.098,1.31,1.27),'glaze',n);box((x+1.47,y,.885),(.15,1.32,.51),'glaze',n)
 for side in (-1,1):
  Y=y+side*.658
  if side<0:box((x,Y,.829),(2.84,.069,.54),'glaze',n)
  else:
   box((x-.98,Y,.84),(.87,.07,.55),'glaze',n);box((x+1.075,Y,.839),(.71,.07,.55),'glaze',n)
  for off in (-1.35,-.53,.61,1.36):rod((x+off,Y,.52),(x+off*.98,Y,1.70),.022,'darkmetal',n)
  for xc,width in ((-1.01,.71),(.001,1.02),(.97,.67)):
   if side>0 and abs(xc)<.01:continue
   box((x+xc,Y,1.359),(width,.025,.423),'clear_glass',n);box((x+xc,Y,1.585),(width+.08,.047,.044),'label',n)
  box((x,Y,1.665),(2.85,.049,.103),'glaze',n)
 for xx in (x-1.02,x-.38,x+.53):
  for yy in (y-.32,y+.30):
   box((xx,yy,.683),(.36,.34,.071),'seat',n);box((xx-.168,yy,.864),(.055,.34,.355),'seat',n,(0,-.074,0))
 for dx in (-.99,.99):
  for dy in (-.69,.69):
   rod((x+dx,y+dy-.06,.34),(x+dx,y+dy+.06,.34),.28,'rubber',n,n=24)
   end=y+dy+.069*(1 if dy>0 else -1);rod((x+dx,end-.012,.34),(x+dx,end+.012,.34),.147,'steel',n,n=18)
 for yy in (y-.46,y+.46):box((x+1.542,yy,.874),(.035,.22,.11),'label',n);box((x-1.516,yy,1.05),(.028,.075,.212),'rust',n)
 box((x+.08,y+.465,.323),(.89,.38,.051),'darkmetal',n)
 for i in range(13):box((x-.33+i*.065,y+.57,.35),(.007,.15,.006),'steel',n)
 cx,cy=6.72,.079
 box((cx,cy,.833),(1.087,.052,.717),'glaze',door)
 box((cx,cy,1.399),(1.038,.017,.430),'clear_glass',door)
 for dx in (-.524,.524):box((cx+dx,cy,1.414),(.036,.054,.481),'label',door)
 box((cx,cy,1.653),(1.092,.061,.061),'label',door)
 for xx in (7.12,7.19):rod((xx,.095,1.1),(xx,.114,1.1),.008,'steel',door)
 rod((7.12,.114,1.1),(7.191,.114,1.1),.008,'rubber',door)
 # A public, generic document holder. No private route/call/name is printed.
 n=prop('e04_hall_folder',(5.54,1.10,.88));x,y,z=5.54,1.10,.88
 box((x,y,z),(.198,.270,.010),'wax',n);box((x,y,z+.006),(.191,.25,.006),'paper',n);box((x-.002,y,z+.011),(.196,.264,.0022),'weave',n);box((x-.081,y,z+.014),(.006,.253,.004),'wax',n)
 # Hinged folding seat: each individual support stays rigid as it scissors.
 deform={}
 def folding_chair(name,x,y):
  o=prop(name,(x,y,.02));deform[o]=[]
  def group(pivot,angle,fn):
   before=len(w.bins[o]['v']);fn();after=len(w.bins[o]['v'])
   deform[o].append((before,after,Vector((x+pivot[0],y+pivot[1],.02+pivot[2])),angle))
  for xx in (-.197,.197):
   group((0,.145,.43),-.67,lambda:rod((x+xx,y-.22,.047),(x+xx,y+.147,.449),.014,'steel',o))
   group((0,-.106,.42),.43,lambda:rod((x+xx,y+.233,.048),(x+xx,y-.106,.439),.014,'steel',o))
   group((0,.14,.42),-.095,lambda:rod((x+xx,y+.136,.42),(x+xx,y+.191,.868),.015,'darkmetal',o))
   for yy in (-.22,.233):
    group((0,.145 if yy<0 else -.106,.43 if yy<0 else .42),-.67 if yy<0 else .43,lambda:box((x+xx,y+yy,.043),(.037,.048,.036),'rubber',o))
  group((0,.144,.45),-1.24,lambda:box((x,y,.458),(.461,.386,.044),'oak',o))
  group((0,.144,.45),-1.24,lambda:box((x,y-.003,.486),(.428,.354,.019),'seat',o))
  group((0,.14,.42),-.095,lambda:box((x,y+.190,.780),(.425,.040,.163),'seat',o,(.08,0,0)))
  group((0,.14,.42),-.095,lambda:rod((x-.20,y+.193,.829),(x+.20,y+.193,.829),.014,'darkmetal',o))
 folding_chair('e04_wet_chair_l',5.26,1.55);folding_chair('e04_wet_chair_r',6.02,1.55)
 return deform
def morphs(w,ranges):
 for name,tracks in ranges.items():
  o=w.bpy.data.objects[name];base=o.shape_key_add(name='Basis');fold=o.shape_key_add(name='fold');origin=o.location.copy()
  for a,b,world,angle in tracks:
   y=(world-origin).y;z=(world-origin).z;ca,sa=math.cos(angle),math.sin(angle)
   for i in range(a,b):
    v=base.data[i].co;dy=v.y-y;dz=v.z-z;fold.data[i].co=(v.x,y+ca*dy-sa*dz,z+sa*dy+ca*dz)
def text(w):
 # Only public set dressing. The animated route letter is a separate, granted
 # object; no branch-specific text is hidden in the shared street GLB.
 bpy=w.bpy;fn='/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'
 font=bpy.data.fonts.load(fn) if Path(fn).is_file() else bpy.data.fonts.get('Bfont')
 def label(name,body,pos,size,material,owner=None,tilt=0):
  c=bpy.data.curves.new(name,'FONT');c.body=body;c.font=font;c.align_x='CENTER';c.align_y='CENTER';c.size=size;c.extrude=.0006;c.bevel_depth=.00010;c.resolution_u=4
  o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);o.data.materials.append(w.P[material]);o.location=pos;o.rotation_euler=(PI/2+tilt,0,0)
  bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target='MESH');o.select_set(False);o.name='readable_'+name
  if owner:
   p=bpy.data.objects[owner];W=o.matrix_world.copy();o.parent=p;bpy.context.view_layer.update();o.matrix_world=W
 label('pharmacy','АПТЕКА',(-5.83,3.375,2.597),.208,'porcelain')
 label('door','ВХОД',(-4.155,3.499,1.575),.049,'porcelain','e04_pharmacy_door')
 label('shelter','ОСТАНОВКА',(6.085,2.074,2.492),.085,'porcelain')
 label('way','ОСТАНОВКА',(-2.44,2.535,1.01),.050,'ink','e04_sign',.12)
 label('info','ИНФОРМАЦИЯ',(3.55,-2.324,.92),.041,'ink','e04_folding_sign',.12)
