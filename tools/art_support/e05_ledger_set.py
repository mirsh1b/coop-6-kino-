"""E05.S02 ordinary archive props. Only the chosen public variant's real mesh
is exported to its separate media grant; there are no hidden route props.
blender -b -t 2 -P tools/art_support/e05_ledger_set.py
"""
from pathlib import Path
from math import sin,cos,pi
import bpy
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'assets/visual'
matl={};groups={};piv={}
def material(k,c,rough,metal=0):
 v=[int(c[i:i+2],16)/255 for i in (0,2,4)]
 colour=tuple(n/12.92 if n<=.04045 else ((n+.055)/1.055)**2.4 for n in v)+(1,)
 m=bpy.data.materials.new('ledger_'+k);m.use_nodes=True;m.diffuse_color=colour;n=m.node_tree.nodes.get('Principled BSDF');n.inputs['Base Color'].default_value=colour;n.inputs['Metallic'].default_value=metal;n.inputs['Roughness'].default_value=rough;matl[k]=m
def mesh(k,m,vs,fs):
 data=bpy.data.meshes.new(k);data.from_pydata(vs,[],fs);data.materials.append(matl[m]);data.update();o=bpy.data.objects.new(k,data);bpy.context.collection.objects.link(o);groups.setdefault(k,[]).append(o);return o
def box(k,m,x,y,z,w,d,h):
 return mesh(k,m,[(x+i*w/2,y+j*d/2,z+l*h/2) for l in(-1,1) for j in(-1,1) for i in(-1,1)],[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)])
def wire(k,m,pts,r=0.0025,n=7):
 pts=list(map(Vector,pts));vs=[]
 for i,p in enumerate(pts):
  along=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized();up=along.cross(Vector((0,0,1)))
  if up.length<.05:up=along.cross(Vector((0,1,0)))
  up.normalize();side=along.cross(up).normalized();vs.extend(p+r*(up*cos(2*pi*j/n)+side*sin(2*pi*j/n)) for j in range(n))
 o=mesh(k,m,vs,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(pts)-1) for j in range(n)])
 for p in o.data.polygons:p.use_smooth=True
def loop(k,m,x,y,z,w,d,r,thick):
 pts=[]
 for xx,yy,t0 in [(x+w/2-r,y+d/2-r,0),(x-w/2+r,y+d/2-r,90),(x-w/2+r,y-d/2+r,180),(x+w/2-r,y-d/2+r,270)]:
  for i in range(6):
   a=(t0+i*18)*pi/180;pts.append((xx+r*cos(a),yy+r*sin(a),z))
 wire(k,m,[*pts,pts[0]],thick)
def start():
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete();groups.clear();piv.clear();bpy.ops.import_scene.gltf(filepath=str(OUT/'e05_intake.glb'),import_pack_images=False)
def finish(id):
 for k,obs in groups.items():
  bpy.ops.object.select_all(action='DESELECT')
  for o in obs:o.select_set(True)
  bpy.context.view_layer.objects.active=obs[0];bpy.ops.object.join();o=bpy.context.object;o.name=k;bpy.context.scene.cursor.location=piv[k];bpy.ops.object.origin_set(type='ORIGIN_CURSOR');o['stageGrantOnly']=True
 bpy.ops.export_scene.gltf(filepath=str(OUT/f'e05_ledger_{id}.glb'),export_format='GLB',export_animations=False,export_extras=True)
def forms():
 for k,(x,y,z),colour,lines in [('ledger_request',(1.376,1.920,.915),'buff',4),('ledger_inventory',(1.498,1.957,.918),'paper',7)]:
  piv[k]=(x,y,z);box(k,colour,x,y,z+.001,.137,.188,.002)
  for i in range(lines):box(k,'ink',x,y-.054+i*.019,z+.0024,.105,.00135,.0004)
  if lines==7:
   for j in range(3):box(k,'ink',x-.050+j*.038,y,z+.0024,.0008,.150,.0005)
  else:box(k,'red',x-.027,y+.068,z+.0024,.051,.003,.0004)
def basket():
 k='ledger_basket';x,y,z=(1.705,2.273,.914);piv[k]=(x,y,z)
 for side in (-1,1):
  for i in range(11):
   xx=x+(i-5)*.0205;wire(k,'steel',[(xx,y+side*.060,z+.007),(xx,y+side*.076,z+.021),(xx,y+side*.081,z+.105)],.0019)
  for i in range(7):
   yy=y+(i-3)*.020;wire(k,'steel',[(x+side*.099,yy,z+.008),(x+side*.111,yy,z+.022),(x+side*.124,yy,z+.105)],.0019)
  # A dark moulded sleeve on the two near/far rails gives both holders a
  # thick, stable grip instead of grasping featureless air inside a mesh.
  wire(k,'grip',[(x-.065,y+side*.081,z+.104),(x+.065,y+side*.081,z+.104)],.0085,12)
 for at,w,d,t in [(.008,.20,.127,.0027),(.044,.231,.151,.0020),(.105,.25,.164,.0030)]:loop(k,'steel',x,y,z+at,w,d,.012,t)
 for n in range(11):wire(k,'steel',[(x+(n-5)*.020,y-.062,z+.006),(x+(n-5)*.020,y+.062,z+.006)],.0016)
 box(k,'buff',x-.035,y,z+.009,.067,.042,.002);box(k,'ink',x-.052,y,z+.0104,.002,.025,.0005)
 # Stamped general inventory mark 03, intentionally on the inner bottom;
 # public on this chosen route only, never a private clue.
 for q,segments in [(0,'ab cdef'.replace(' ','')),(1,'abcdg')]:
  xx=x-.04+q*.015;yy=y;bars={'a':(0,.01,.009,.0015),'b':(.0045,.005,.0015,.009),'c':(.0045,-.005,.0015,.009),'d':(0,-.01,.009,.0015),'e':(-.0045,-.005,.0015,.009),'f':(-.0045,.005,.0015,.009),'g':(0,0,.009,.0015)}
  for s in segments:
   dx,dy,w,d=bars[s];box(k,'ink',xx+dx,yy+dy,z+.0104,w,d,.0005)
if __name__=='__main__':
 start()
 for k,h,r,m in [('steel','718581',.47,.56),('grip','314942',.73,0),('buff','d5bf92',.89,0),('paper','ebe4cf',.89,0),('ink','677971',.81,0),('red','a36e61',.8,0)]:material(k,h,r,m)
 forms();basket();finish('11')
