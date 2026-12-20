"""Public intake dressing for E05.S01. Build locally in Blender, no external inputs.
blender -b -t 2 -P tools/art_support/e05_intake_set.py
World positions in Blender XYZ; each independent prop has a measured origin.
"""
from pathlib import Path
from math import sin,cos,pi
import bpy
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete()
M={};groups={};piv={'intake_station':(1.71,2.1,0),'intake_cup':(1.91,2.245,.931),'intake_gloves':(1.38,1.98,.914),'intake_book':(1.77,1.95,.914),'intake_pen':(1.78,1.97,.94)}
def mat(k,h,r,metal=0):
 c=tuple((v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v in [int(h[i:i+2],16)/255 for i in (0,2,4)])+(1,)
 m=bpy.data.materials.new('intake_'+k);m.use_nodes=True;m.diffuse_color=c
 b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=c;b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=metal;M[k]=m
for r in [('oak','79543c',.48),('edge','a68255',.5),('green','425c54',.65),('brass','a38b58',.36,.6),('pad','2e514d',.79),('stitch','c0aa8c',.89),('porcelain','efe7d3',.21),('stripe','527185',.28),('tea','713d21',.16),('linen','ddd4ba',.92),('seam','b7a785',.91),('page','dfd1af',.88),('ink','6b8181',.70),('dark','433d3a',.67)]:mat(*r)
def mesh(k,ma,vs,fs,smooth=False):
 m=bpy.data.meshes.new(k);m.from_pydata(vs,[],fs);m.materials.append(M[ma]);m.update()
 o=bpy.data.objects.new(k,m);bpy.context.collection.objects.link(o);groups.setdefault(k,[]).append(o)
 if smooth:
  for f in m.polygons:f.use_smooth=True
 return o
def box(k,ma,x,y,z,w,d,h):
 vs=[(x+a*w/2,y+b*d/2,z+c*h/2) for c in(-1,1) for b in(-1,1) for a in(-1,1)]
 return mesh(k,ma,vs,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)])
def revol(k,ma,x,y,profile,n=36):
 vs=[(x+r*cos(2*pi*j/n),y+r*sin(2*pi*j/n),z) for r,z in profile for j in range(n)]
 return mesh(k,ma,vs,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(profile)-1) for j in range(n)],True)
def rod(k,ma,pts,r,n=10):
 pts=[Vector(p) for p in pts];vs=[]
 for i,p in enumerate(pts):
  along=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized();u=along.cross(Vector((0,1,0)))
  if u.length<.05:u=along.cross(Vector((1,0,0)))
  u.normalize();v=along.cross(u).normalized()
  vs.extend([p+r*(u*cos(2*pi*j/n)+v*sin(2*pi*j/n)) for j in range(n)])
 return mesh(k,ma,vs,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(pts)-1) for j in range(n)],True)
# An oak writing station with inset edging, turned foot caps and a padded landing.
k='intake_station';x,y=1.71,2.1
box(k,'oak',x,y,.876,1.43,.54,.064);box(k,'edge',x,y,.906,1.44,.55,.013)
for xx in (x-.60,x+.60):
 for yy in (y-.19,y+.19):
  box(k,'green',xx,yy,.421,.058,.064,.84);box(k,'brass',xx,yy,.06,.062,.068,.078)
box(k,'green',x,y+.19,.77,1.26,.036,.16);box(k,'brass',x,y+.21,.745,1.14,.005,.006)
box(k,'pad',1.91,2.245,.917,.262,.200,.009)
for sg in (-1,1):
 box(k,'stitch',1.91,2.245+sg*.091,.922,.239,.002,.001);box(k,'stitch',1.91+sg*.121,2.245,.922,.002,.183,.001)
revol(k,'brass',1.91,2.245,[(.052,.923),(.056,.925),(.057,.929),(.054,.931),(.047,.928)],40)
# Hollow enamel cup, bonded D handle, lipped rim, tea surface inside.
k='intake_cup';x,y,z=piv[k]
revol(k,'porcelain',x,y,[(.018,z),(.032,z),(.034,z+.006),(.038,z+.022),(.041,z+.08),(.043,z+.085),(.042,z+.088),(.039,z+.089),(.038,z+.086),(.035,z+.017),(.002,z+.013),(.0001,z+.013)],48)
revol(k,'stripe',x,y,[(.0416,z+.075),(.0421,z+.079)],48);revol(k,'tea',x,y,[(.0365,z+.073),(.0001,z+.0735)],40)
rod(k,'porcelain',[(x+.037+.032*sin(pi*i/16),y,z+.047+.027*cos(pi*i/16)) for i in range(17)],.006,12)
# A real folded pair, each with a finger fan, gusseted cuff and seam contour.
k='intake_gloves';x,y,z=piv[k]
for side in (0,1):
 xx=x+.035*side;yy=y+.009*side;zz=z+.010*side
 box(k,'linen',xx,yy,zz+.006,.081,.090,.012);box(k,'seam',xx,yy-.043,zz+.008,.079,.014,.012)
 for i,(dx,ln) in enumerate([(-.027,.049),(-.009,.063),(.009,.058),(.027,.047)]):
  rod(k,'linen',[(xx+dx,yy+.034,zz+.007),(xx+dx*1.08,yy+.047,zz+.008),(xx+dx*1.18,yy+.034+ln,zz+.006)],.0087)
  rod(k,'seam',[(xx+dx-.004,yy+.036,zz+.015),(xx+dx*1.12-.004,yy+.032+ln,zz+.014)],.0008,6)
 rod(k,'linen',[(xx-.03,yy+.006,zz+.006),(xx-.047,yy+.026,zz+.008),(xx-.052,yy+.045,zz+.007)],.0095)
# Blank visitor ledger. Lines but no names, labels, choices or private text.
k='intake_book';x,y,z=piv[k]
box(k,'green',x,y,z+.004,.275,.195,.008)
for sg in (-1,1):
 box(k,'page',x+sg*.068,y,z+.011,.132,.184,.011)
 for i in range(7):box(k,'ink',x+sg*.068,y-.063+i*.019,z+.017,.112,.00085,.0005)
rod(k,'brass',[(x,y-.087,z+.017),(x,y+.087,z+.017)],.0025)
k='intake_pen';x,y,z=piv[k];rod(k,'green',[(x-.065,y,z),(x+.037,y,z)],.0048)
rod(k,'brass',[(x+.037,y,z),(x+.051,y,z)],.003);rod(k,'dark',[(x+.051,y,z),(x+.054,y,z)],.0012,6)
# Two physical file carriers. The side grips are actual open slots bounded by
# strips of board; an anonymous label pocket carries no data or printed clue.
for k,(x,y,z),w,d,h,colour in [('intake_box_d',(2.22,2.145,.914),.292,.200,.168,'oak'),('intake_box_v',(1.102,2.055,.914),.235,.17,.140,'green')]:
 piv[k]=(x,y,z);board=.004;slot=.070;at=h*.56;sh=.025
 box(k,'page',x,y,z+.003,w,d,.006)
 for sg in (-1,1):
  xx=x+sg*w/2
  box(k,colour,xx,y,z+(at-sh/2)/2,board,d,at-sh/2)
  box(k,colour,xx,y,z+(at+sh/2+h)/2,board,d,h-(at+sh/2))
  for edge in (-1,1):box(k,colour,xx,y+edge*(d+slot)/4,z+at,board,(d-slot)/2,sh)
  box(k,colour,x,y+sg*d/2,z+h/2,w,board,h)
  box(k,'edge',x,y+sg*(d/2+.001),z+.015,w*.98,.002,.006)
 box(k,'page',x,y,z+h-.004,w-.008,d-.008,.005)
 box(k,colour,x,y,z+h+.004,w+.008,d+.008,.008)
 for sg in (-1,1):box(k,'edge',x,y+sg*(d/2+.003),z+h-.004,w+.01,.004,.012)
 box(k,'brass',x+.016,y+d/2+.002,z+h*.60,w*.41,.003,.035)
 box(k,'linen',x+.016,y+d/2+.005,z+h*.60,w*.36,.002,.026)
for k,obs in groups.items():
 bpy.ops.object.select_all(action='DESELECT')
 for o in obs:o.select_set(True)
 bpy.context.view_layer.objects.active=obs[0];bpy.ops.object.join();o=bpy.context.object;o.name=k;bpy.context.scene.cursor.location=piv[k];bpy.ops.object.origin_set(type='ORIGIN_CURSOR');o['stageGrantOnly']=True
bpy.ops.export_scene.gltf(filepath=str(ROOT/'assets/visual/e05_intake.glb'),export_format='GLB',export_extras=True,export_animations=False)
