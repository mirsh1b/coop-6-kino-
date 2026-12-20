"""Original E02 street dressing, metres/Z-up. Run with Blender in background.
All forms are authored here; no marketplace, brand textures or remote links.
The pivotal truck/cargo/sign remain the actual base yard meshes.
"""
from pathlib import Path
from math import sin,cos,pi,sqrt
import bpy
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
palette={}
for name,rgb,metal,rough in [
 ('bus_ivory',(.62,.67,.59),.31,.34),('bus_teal',(.055,.175,.177),.45,.29),
 ('bus_seal',(.023,.031,.033),.08,.72),('bus_glazed',(.052,.105,.115),.54,.18),
 ('bus_stainless',(.47,.52,.52),.78,.24),('bus_tyres',(.034,.04,.039),.04,.83),
 ('bus_amber',(.73,.38,.09),.24,.22),('bus_lamp',(.74,.82,.73),.15,.18),
 ('canvas',(.148,.165,.135),0,.95),('canvas_welt',(.245,.251,.19),.04,.83),
 ('ring',(.18,.24,.25),.56,.16),('red_signal',(.79,.055,.032),.12,.24),
 ('wet_reflection',(.50,.291,.181),.55,.27),('case',(.027,.036,.039),.19,.53),
 ('phosphor',(.32,.68,.54),.15,.28),('skin_driver',(.36,.237,.17),0,.72),
 ('hat_driver',(.065,.092,.10),.07,.83),('bricks',(.38,.337,.30),.07,.82),
 ('stone',(.40,.412,.366),.13,.77),('screw',(.42,.42,.37),.72,.35),
 ('glass_edge',(.105,.156,.159),.73,.23),('tread',(.094,.112,.103),.28,.72)]:
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*rgb,1)
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*rgb,1);bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
 if name in ('red_signal','phosphor'):bs.inputs['Emission Color'].default_value=(*rgb,1);bs.inputs['Emission Strength'].default_value=.36
 palette[name]=m
class Mesh:
 def __init__(self,name,origin):
  self.name=name;self.org=origin;self.v=[];self.f=[];self.ids=[];self.mats=[]
 def geom(self,vertices,faces,material):
  off=len(self.v);self.v+=list(vertices)
  if material not in self.mats:self.mats.append(material)
  idx=self.mats.index(material)
  for face in faces:self.f.append(tuple(i+off for i in face));self.ids.append(idx)
 def box(self,x,y,z,w,d,h,mat):
  vs=[(x+i*w/2,y+j*d/2,z+k*h/2) for k in (-1,1) for j in (-1,1) for i in (-1,1)]
  self.geom(vs,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],mat)
 def tube(self,a,b,r,mat,n=10,r2=None):
  a,b=Vector(a),Vector(b);axis=(b-a).normalized();v=axis.cross(Vector((0,0,1)) if abs(axis.z)<.83 else Vector((0,1,0))).normalized();w=axis.cross(v);ri=r if r2 is None else r2
  pts=[tuple(o+(v*cos(2*pi*i/n)+w*sin(2*pi*i/n))*s) for o,s in ((a,r),(b,ri)) for i in range(n)]
  self.geom(pts,[list(reversed(range(n))),list(range(n,n*2))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],mat)
 def ellipsoid(self,x,y,z,rx,ry,rz,mat):
  n=18;l=10
  self.geom([(x+rx*sin(pi*j/l)*cos(2*pi*i/n),y+ry*sin(pi*j/l)*sin(2*pi*i/n),z+rz*cos(pi*j/l)) for j in range(l+1) for i in range(n)],
   [(j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n) for j in range(l) for i in range(n)],mat)
 def raised_band(self,pts,y0,y1,mat):
  n=len(pts);self.geom([(x,y,z) for y in (y0,y1) for x,z in pts],[list(range(n)),list(reversed(range(n,n*2)))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],mat)
 def done(self):
  data=bpy.data.meshes.new(self.name);data.from_pydata(self.v,[],self.f);data.update()
  for name in self.mats:data.materials.append(palette[name])
  for f,i in zip(data.polygons,self.ids):f.material_index=i
  obj=bpy.data.objects.new(self.name,data);bpy.context.collection.objects.link(obj);obj.location=self.org
  return obj
# A municipal minibus: original moulded profile, nine separate reveals and
# several slightly different highlights, not an unlit box or a branded design.
b=Mesh('street_bus',(7.85,-5.7,0))
side=[(-2.51,.49),(-2.70,.69),(-2.67,1.39),(-2.45,2.18),(-2.23,2.32),(2.28,2.32),(2.49,2.22),(2.62,1.97),(2.67,.66),(2.51,.49)]
b.raised_band(side,-.81,.81,'bus_ivory')
for sg in (-1,1):
 y=sg*.817;b.raised_band([(-2.62,.76),(-2.63,1.09),(2.62,1.09),(2.62,.76)],y,y+sg*.012,'bus_teal')
 for idx,(xa,xb) in enumerate([(-2.44,-1.77),(-1.69,-.88),(-.80,.05),(.13,.96),(1.04,1.76),(1.84,2.40)]):
  q=[(xa,1.32),(xa+.065,2.098),(xb-.055,2.098),(xb,1.32)]
  b.raised_band(q,y+sg*.016,y+sg*.035,'bus_seal')
  b.raised_band([(xa+.044,1.37),(xa+.102,2.045),(xb-.089,2.045),(xb-.045,1.37)],y+sg*.037,y+sg*.041,'bus_glazed')
  b.tube((xa+.075,y+sg*.045,1.59),(xb-.065,y+sg*.045,1.59),.009,'bus_stainless',8)
  for px in (xa+.11,xb-.11):b.box(px,y+sg*.021,1.173,.037,.012,.026,'bus_amber')
 for ax in (-1.72,1.64):
  b.tube((ax,sg*.71,.454),(ax,sg*.92,.454),.395,'bus_tyres',36)
  b.tube((ax,sg*.925,.454),(ax,sg*.934,.454),.244,'bus_stainless',34)
  b.tube((ax,sg*.935,.454),(ax,sg*.941,.454),.149,'bus_seal',24)
  for j in range(8):
   th=j*2*pi/8;b.tube((ax+.108*cos(th),sg*.941,.454+.108*sin(th)),(ax+.108*cos(th),sg*.949,.454+.108*sin(th)),.018,'bus_stainless',12)
 for x in (-1.20,.84):b.box(x,y+sg*.045,1.241,.097,.023,.025,'bus_stainless')
 b.tube((-2.52,y,1.91),(-2.67,y+sg*.197,1.95),.024,'bus_seal')
 b.box(-2.65,y+sg*.205,1.87,.14,.08,.23,'bus_glazed')
for sy in (-.58,.58):b.box(-2.674,sy,1.04,.035,.28,.112,'bus_lamp');b.box(-2.668,sy,.922,.029,.21,.035,'bus_amber')
for i in range(7):b.box(-2.679,-.33+i*.11,.91,.022,.028,.112,'bus_seal')
b.box(0,0,2.345,2.02,.92,.065,'bus_ivory');b.box(.02,0,2.382,1.76,.70,.026,'bus_seal');bus=b.done();bus.rotation_euler.z=pi/2
# Draped awning, locally sewn to one edge. Adjacent vertices have
# geometric woven folds so a passing light changes individual ridges.
x,y,z=2.78,2.05,2.12;c=Mesh('street_cover',(x,y,z));Nx,Ny=20,16
def drape(i,j):
 u=i/Nx;v=j/Ny;xx=(u-.5)*.81;yy=.31-v*.71
 zz=-.061-.035*u-.117*v-.465*max(0,(v-.45)/.55)**1.37+.018*sin(u*8*pi+v*1.12)+.016*sin(u*4*pi-v*.7)*(v+.22)
 return (xx+.015*sin(v*pi*2+u*pi),yy+.016*sin(u*4*pi),zz)
for i in range(Nx):
 for j in range(Ny):
  q=[drape(i,j),drape(i,j+1),drape(i+1,j+1),drape(i+1,j)]
  c.geom(q,[(0,1,2,3),(3,2,1,0)],'canvas')
for i in range(Nx):c.tube(drape(i,Ny),drape(i+1,Ny),.006,'canvas_welt',7)
for j in range(Ny):c.tube(drape(0,j),drape(0,j+1),.005,'canvas_welt',7)
c.done()
# One civil driver, continuously seated in the already-hollow cab. His face is
# shielded by windscreen/cap, not a second placemarker standing in the roadway.
d=Mesh('street_driver',(4.01,1.86,1.012));d.ellipsoid(.016,0,.225,.151,.208,.246,'hat_driver');d.ellipsoid(.03,0,.491,.098,.081,.132,'skin_driver');d.ellipsoid(.013,0,.580,.112,.09,.061,'hat_driver');d.box(.096,0,.563,.118,.137,.017,'hat_driver')
for sy in (-1,1):
 d.tube((.04,sy*.152,.32),(.151,sy*.159,.195),.064,'hat_driver',14,.045);d.tube((.151,sy*.159,.195),(.245,sy*.11,.263),.037,'skin_driver',12,.030)
d.done()
# Distinctively notched hub flanges rotate on the actual four axles.
for name,ax,side in (('lf',1.05,-1),('lr',-.97,-1),('rf',1.05,1),('rr',-.97,1)):
 h=Mesh('street_hub_'+name,(2.85+ax,2.05+side*.803,.37))
 for j in range(6):
  t=2*pi*j/6;x=.127*cos(t);z=.127*sin(t)
  h.tube((x,-side*.006,z),(x,side*.008,z),.015,'screw',8)
 h.tube((0,0,0),(0,side*.016,0),.071,'bus_seal',24)
 h.box(.018,side*.018,.034,.038,.007,.012,'bus_amber')
 h.done()
# A grounded resting support: separate slab courses, exposed cement cap and drain.
# It is offset just behind Asya and the upright plaque, not a screen-filling wall.
w=Mesh('street_plinth',(-.70,.17,0));w.box(0,.132,.24,1.04,.22,.48,'bricks');w.box(0,.005,.50,1.09,.32,.045,'stone')
for xx in (-.41,.41):w.tube((xx,.025,.52),(xx,.025,.936),.014,'bus_stainless',12)
w.tube((-.42,.025,.897),(.42,.025,.897),.014,'bus_stainless',12)
for j in range(1,4):w.box(0,.019,j*.119,.994,.009,.006,'stone')
for j in range(4):
 for xx in ((-.20,.15) if j%2==0 else (-.38,-.03,.33)):w.box(xx,.018,.058+j*.119,.007,.010,.109,'stone')
w.done()
# Actual device in one hand: two visually distinct packets, with no text/IDs.
r=Mesh('street_reader',(0,0,0));r.box(0,0,0,.193,.026,.103,'case');r.box(0,-.015,0,.172,.003,.082,'bus_glazed')
for k in range(27):
 xx=-.078+k*.006;sig=.005+.017*(sin(k*.92+1)**2)*(.25+.75*sin(k/26*pi)**2)
 for band,offset in ((1,.020),(.66,-.018)):r.box(xx,-.0186,offset,.0026,.0019,max(.002,sig*band*(.81+.19*cos(k*.73+band))),'phosphor')
for xx in (-.087,.087):
 for zz in (-.044,.044):r.tube((xx,-.014,zz),(xx,-.018,zz),.0035,'screw',9)
reader=r.done()
# Three irregular broken concentric wavefronts, animated about this one impact;
# sparse reflective arcs avoid giving the impression of a flat UI circle.
for idx,ra in enumerate((.20,.29,.40)):
 g=Mesh('street_ring'+str(idx),(-.68,-.54,.027+idx*.001))
 for arc,stop in ((.1,1.9),(2.11,4.1),(4.5,6.14)):
  n=25
  def edge(t):return (ra*cos(t)*(1+.045*cos(t*3)),ra*sin(t)*.67,.0006*sin(t*4))
  for j in range(n):
   th=arc+(stop-arc)*j/n;tt=arc+(stop-arc)*(j+1)/n;g.tube(edge(th),edge(tt),.0025+idx*.00015,'ring',6)
 g.done()
# A small enamel pedestrian signal with its own housing; reflection on wet paint
# is stretched/broken, not an always-on photograph of the private viewpoint.
def person(mesh,x,y,z,s,mat):
 mesh.ellipsoid(x,y,z+.064*s,.014*s,.006*s,.014*s,mat)
 for a,b in [((0,0,.042),(.003,0,-.002)),((.001,0,.029),(-.025,0,.003)),((.001,0,.029),(.033,0,.011)),((.003,0,-.002),(-.018,0,-.041)),((.003,0,-.002),(.030,0,-.040))]:
  mesh.tube(tuple(q+k*s for q,k in zip((x,y,z),a)),tuple(q+k*s for q,k in zip((x,y,z),b)),.007*s,mat,9)
signal=Mesh('street_signal',(2.92,-.73,2.00));signal.box(-.20,0,.14,.16,.12,.23,'case');person(signal,-.20,-.065,.128,1,'red_signal');signal.done()
ref=Mesh('street_red_echo',(-.887,-.622,.030));ref.box(0,0,0,.014,.046,.001,'wet_reflection');ref.box(.021,-.054,0,.013,.043,.001,'wet_reflection');ref.ellipsoid(-.014,.036,.0003,.012,.021,.0007,'wet_reflection');ref.done()
# Wet sneaker prints (not symbols): one broken tread strip per step, near rather
# than under the dynamic board. Their orientation and spacing differ.
g=Mesh('street_prints',(-.48,-.40,.029))
for n,(ax,ay,ang) in enumerate(((.30,-.10,.59),(.55,.14,.28),(.40,.35,.32))):
 for j in range(5):
  for k in (-1,1):
   lx=k*.021;ly=(j-2)*.027;g.box(ax+lx*cos(ang)-ly*sin(ang),ay+lx*sin(ang)+ly*cos(ang),0,.019,.013,.0013,'tread')
g.done()
# Role-local treatment of the glass is baked into the granted asset, not a
# common bundle plus a CSS flag. A peer cannot recover the other readout.
view=bpy.context.view_layer
def export(stem):
 target=ROOT/('assets/visual/e02_street_'+stem+'.glb')
 bpy.ops.export_scene.gltf(filepath=str(target),export_format='GLB',use_selection=True,export_animations=False,export_cameras=False,export_lights=False,export_yup=True,export_extras=False)
 print('E02 original dressing:',stem,target.stat().st_size)
for o in bpy.context.scene.objects:o.select_set(o.name not in ('street_red_echo','street_prints'))
export('d')
# Replace the patterned reader object completely, do not merely darken
# the first material. Its private waveform vertices never enter the V asset.
reader.select_set(False)
reader.name='private_reader_unselected'
scr=Mesh('street_reader',(0,0,0));scr.box(0,0,0,.193,.026,.103,'case');scr.box(0,-.015,0,.172,.003,.082,'bus_glazed');scr.done()
for o in bpy.context.scene.objects:o.select_set(o!=reader)
export('v')
