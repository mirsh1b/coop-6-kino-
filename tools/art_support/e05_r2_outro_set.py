"""Build original E05.S05 small props. Units in metres, Blender XYZ. No external media.
The two exit documents never coexist in one exported file. Rebuild: blender -b -t 1 -P tools/art_support/e05_r2_outro_set.py
"""
from pathlib import Path
import math,sys
import bpy
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]; sys.path.insert(0,str(Path(__file__).parent)); from e05_ledger_set import material,mesh,box,wire,loop,matl,groups,piv
C,S=math.cos,math.sin; TAU=2*math.pi
for a in [('leather','605545',.73,0),('navy','4a6173',.69,0),('canvas','748493',.9,0),('brass','98805a',.41,.63),('rim','bcc5bd',.36,.63),('tray','aab8ad',.48,.15),('dark','433f37',.87,0),('kraft','b99a69',.87,0),('paper','d9cba5',.89,0),('bone','dccca4',.55,.11),('ink','4b5957',.76,0),('seal','b79e71',.91,0),('umber','805342',.55,.04),('umber2','8c6045',.47,.05),('teal','4e706b',.58,.04),('claret','89564f',.58,.04),('glass','c1cfc7',.21,.06),('water','646d61',.26,.19),('chalk','d1bd95',.84,0)]:material(*a)
m=matl['glass'];b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Alpha'].default_value=.17;m.diffuse_color=(*m.diffuse_color[:3],.17)
if hasattr(m,'surface_render_method'):m.surface_render_method='DITHERED'
elif hasattr(m,'blend_method'):m.blend_method='BLEND'
m.name='clear_glass'
# GLB objects preserve Blender-centric origins. Revolved stamped knobs and reel
# rings have real profiles, silhouettes and negative spaces, not printed discs.
def mk(k,v):piv[k]=v;return v
def lat(k,m,x,y,z,rz,n=40):
 vs=[(x+r*C(TAU*j/n),y+r*S(TAU*j/n),z+h) for r,h in rz for j in range(n)];o=mesh(k,m,vs,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(rz)-1) for j in range(n)]);[setattr(p,'use_smooth',True) for p in o.data.polygons]
def start():
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete();groups.clear();piv.clear()
def export(id):
 for name,obs in groups.items():
  bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in obs];bpy.context.view_layer.objects.active=obs[0];bpy.ops.object.join();o=bpy.context.object;o.name=name;bpy.context.scene.cursor.location=piv[name];bpy.ops.object.origin_set(type='ORIGIN_CURSOR');o['originalProp']=True
 bpy.ops.export_scene.gltf(filepath=str(ROOT/'assets/visual'/('e05_r2_outro_'+id+'.glb')),export_format='GLB',export_animations=False,export_extras=True)
def tray(k,x,y,z):
 mk(k,(x,y,z));box(k,'glass',x,y,z+.004,.268,.181,.008);loop(k,'rim',x,y,z+.022,.263,.176,.014,.0038)
 for i in (-1,1):
  box(k,'glass',x+i*.133,y,z+.015,.004,.161,.021);box(k,'glass',x,y+i*.089,z+.015,.244,.004,.021)
  wire(k,'rim',[(x-.051,y+i*.083,z+.019),(x-.043,y+i*.089,z+.028),(x+.043,y+i*.089,z+.028),(x+.051,y+i*.083,z+.019)],.0035,8)
def reel(k,x,y,z,r):
 mk(k,(x,y,z));lat(k,'dark',x,y,z,[(.007,0),(r*.87,.001),(r*.88,.013),(.007,.013)],56)
 for a in range(7):
  ax=lambda r,t,d:(x+r*C(t)+d*S(t),y+r*S(t)-d*C(t),z+.016);t=TAU*a/7
  mesh(k,'bone',[ax(.010,t,-.003),ax(r*.94,t,-.0046),ax(r*.94,t,.0046),ax(.010,t,.003)],[(0,1,2,3),(3,2,1,0)])
 lat(k,'rim',x,y,z,[(r*.88,.013),(r,.013),(r,.017),(r*.88,.017),(r*.88,.013)],56);lat(k,'brass',x,y,z,[(.003,.015),(.012,.015),(.012,.019),(.003,.019),(.003,.015)],24)
def cardstock(k,x,y,z,ww,dd):
 mk(k,(x,y,z));box(k,'kraft',x,y,z+.0017,ww,dd,.0034);loop(k,'paper',x,y,z+.0039,ww*.96,dd*.92,.012,.0013)
def case():
 sys.path.insert(0,str(ROOT/'tools/art_units'));from e05_review_case import review_case_model,HINGE
 class Parts:
  def mat(self,n,c,r,m):material(n,c,r,m)
  def box(self,n,m,p,s):box(n,m,*p,*s)
  def tube(self,n,m,a,b,r,v):wire(n,m,[a,b],r,v)
 body,lid=review_case_model(Parts());origin=Vector((4.32,.605,1.071));hinge=origin+Vector(HINGE)
 from mathutils import Matrix
 rotation=Matrix.Rotation(math.radians(-84),3,'X')
 for name,base in [(body,origin),(lid,hinge)]:
  mk(name,list(base))
  for o in groups[name]:
   for v in o.data.vertices:v.co=base+(rotation@v.co if name==lid else v.co)
def opening():
 start();case();o=(4.285,-.45,1.064);e=(4.285,.035,1.064);tray('out_original_tray',*o);tray('out_extract_tray',*e);reel('out_original',o[0],o[1],1.075,.071);reel('out_excerpt',e[0],e[1],1.075,.044)
 cardstock('out_lid',4.283,-.725,1.064,.213,.16);k='out_paper_seal';x,y,z=mk(k,(4.22,-.840,1.064));box(k,'seal',x,y,z+.0008,.021,.120,.0016)
 for i in range(5):box(k,'ink',x-.004,y-.025+i*.006,z+.0018,.008+(i%2)*.003,.0008,.0003)
 cardstock('out_stub',.57,.356,.803,.088,.058);cardstock('out_coaster',.35,.395,.8016,.143,.128);export('opening')
def stamp(k,x,y,z,m):
 mk(k,(x,y,z));box(k,'dark',x,y,z+.004,.065,.044,.008);box(k,'brass',x,y,z+.0095,.064,.043,.003);box(k,m,x,y,z+.017,.069,.049,.012)
 lat(k,'umber2',x,y,z,[(.024,.022),(.018,.029),(.0095,.042),(.009,.058),(.013,.066),(.023,.077),(.025,.085),(.022,.093),(.011,.096),(.0001,.097)],32);lat(k,'brass',x,y,z,[(.011,.052),(.0118,.054),(.011,.057)],24)
def end(side):
 start();k='out_stamp_plinth';x,y,z=mk(k,(4.275,2.04,1.063));box(k,'leather',x,y,z+.006,.23,.49,.012);loop(k,'kraft',x,y,z+.012,.216,.475,.008,.0013)
 for n,(x,y,m) in enumerate([(4.28,1.901,'teal'),(4.31,2.014,'umber'),(4.24,2.163,'claret')],1):stamp('out_stamp'+str(n),x,y,1.076,m)
 # Separate documents per seat. Transparent glazing has a genuine narrow brass sash.
 k='out_manifest_'+side;x,y,z=mk(k,(4.24,2.69,1.063));box(k,'leather',x,y,z+.008,.186,.265,.016);box(k,'paper',x,y,z+.0169,.170,.248,.0018)
 for i in range(3 if side=='d' else 8):box(k,'ink',x-.040,y-.080+i*.010,z+.0181,.055+(i%3)*.008,.0013,.0004)
 if side=='v':
  wire(k,'claret',[(x+.006,y+.000,z+.0183),(x+.025,y+.001,z+.0185),(x+.059,y-.002,z+.0183)],.0009,7);wire(k,'teal',[(x+.012,y+.014,z+.0183),(x+.018,y+.008,z+.0183),(x+.031,y+.025,z+.0183)],.0011,7)
 else:
  for dx,dy in [(-.073,-.106),(.073,.106)]:box(k,'brass',x+dx,y+dy,z+.020,.016,.005,.005)
 k='out_manifest_glass';mk(k,(x,y,z));box(k,'glass',x,y,z+.029,.176,.25,.002);loop(k,'brass',x,y,z+.029,.181,.254,.010,.0026)
 # An unstable wet glint stops short of an older pale scratch at the exit; never covers it.
 k='out_threshold';x,y,z=mk(k,(2.25,3.37,.011));wire(k,'chalk',[(x-.56,y,z),(x-.20,y-.008,z),(x+.18,y+.012,z),(x+.59,y-.011,z)],.003,7)
 for i in range(8):
  xx=x-.57+.151*i;yy=y+.080+.010*S(i*1.6);wire(k,'water',[(xx,yy+.023,z-.003),(xx+.06,yy+.001,z-.003),(xx+.114,yy+.01,z-.003)],.0035,7)
 export('exit_'+side)
if __name__=='__main__':opening();end('d');end('v')
