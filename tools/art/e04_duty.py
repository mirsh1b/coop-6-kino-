"""Duty-room practicals in the existing office footprint; Blender metres (+Z).
Build: blender -b --factory-startup --threads 2 --python-exit-code 1 --python tools/art/e04_duty.py -- full
"""
from pathlib import Path
import sys,math
sys.path.insert(0,str(Path(__file__).resolve().parent))
import e04_world as w
from e04_world import bpy,Vector,AS,P,box,rod,panel,put,prop,pi
def day_room():
 # Keep original embedded paint, ply and glazing material names intact.
 for m in P.values():m.name='e04_duty_'+m.name
 bpy.ops.import_scene.gltf(filepath=str(AS/('lod' if w.lite else '')/'set01.glb'),import_pack_images=True)
 for q in list(bpy.data.objects):
  if q.name=='sheet' or q.parent and q.parent.name=='sheet':bpy.data.objects.remove(q,do_unlink=True)
 # One overhead bank is off already; the remaining practical is the desk light,
 # not the sunny daylight screen of this familiar room's morning version.
 for m in bpy.data.materials:
  if m.use_nodes and m.name in ('cold','mint','horizon','pane'):
   bs=m.node_tree.nodes.get('Principled BSDF')
   if bs:bs.inputs['Emission Strength'].default_value=.04 if m.name=='cold' else .10
def practicals():
 # A genuinely separate letter hangs 28mm *in front* of the weathered board,
 # so two low raking lamps actually cast two displaced shapes.
 n=prop('e04_duty_sign',(-2.01,3.01,.01),False)
 box((-2.01,3.043,.682),(.62,.048,1.08),'oak',n,(.022,0,-.012))
 for dy in (-.001,.013):
  box((-2.01,3.016+dy,1.228),(.646,.035,.038),'wax',n)
 box((-2.01,3.013,.32),(.553,.016,.026),'brass',n)
 for ix in range(19):
  x=-2.299+.032*ix;h=.12+((17*ix)%9)*.020
  box((x,3.015,.29+h/2),(.003+(.002 if ix%4==0 else 0),.003,h),'rust',n,(0,0,.005*(-1)**ix))
 for x in (-2.238,-1.785):
  for z in (.229,1.123):rod((x,3.003,z),(x,3.011,z),.0105,'steel',n,n=12)
  rod((x,3.06,.08),(x,3.20,.045),.024,'wax',n)
 n=prop('e04_duty_letter',(-2.01,2.97,.75),False)
 for xx in (-2.078,-1.942):box((xx,2.97,.75),(.020,.015,.181),'brass',n)
 box((-2.01,2.97,.751),(.124,.016,.018),'brass',n)
 for xx in (-2.078,-1.942):rod((xx,2.973,.74),(xx,3.022,.74),.004,'darkmetal',n,n=8)
 # Original floor practical and desk-mounted inspection lamp; filaments have
 # distinct finite beam positions. Their projected vectors are deliberately not parallel.
 for top,base in [((-3.13,2.53,1.22),(-3.24,2.47,.018)),((-1.27,2.02,1.46),(-1.16,1.99,.018))]:
  x,y,z=base;sx,sy,sz=top
  rod((x,y,z),(x,y,.086),.14,'darkmetal',n=24);rod((x,y,.078),(x,y,sz-.24),.012,'steel')
  rod((x,y,sz-.25),(sx,sy,sz),.015,'darkmetal');rod((sx-.02,sy-.04,sz),(sx+.016,sy+.04,sz+.008),.078,'darkmetal',n=20)
  rod((sx+.013,sy+.035,sz+.006),(sx+.016,sy+.04,sz+.008),.058,'amberlit',n=20)
 # An actual rocker with stationary backplate, and a mail slot in the other room.
 box((1.57,3.583,1.21),(.089,.035,.128),'porcelain');n=prop('e04_duty_switch',(1.57,3.56,1.21),False);box((1.57,3.550,1.21),(.056,.026,.076),'wax',n)
 for z in (1.163,1.257):rod((1.57,3.561,z),(1.57,3.565,z),.0034,'steel',n=8)
 box((2.10,4.646,1.094),(.36,.091,.321),'glaze');box((2.10,4.591,1.139),(.301,.019,.092),'ink')
 n=prop('e04_duty_mailflap',(2.10,4.60,1.21),False);box((2.10,4.584,1.172),(.313,.014,.072),'brass',n);rod((1.94,4.584,1.21),(2.26,4.584,1.21),.007,'steel',n)
 # No private sentence baked into shared geometry: the physical log has ruled
 # paper, a used fold, stitched spine and high contrast edges, never an address.
 n=prop('e04_duty_log',(-.94,.40,.817));x,y,z=-.94,.40,.817
 box((x,y,z),(.39,.267,.009),'wax',n)
 for k in (-1,1):
  xx=x+k*.096
  box((xx,y,z+.006),(.189,.253,.009),'paper',n,(0,-k*.020,0))
  for j in range(15):box((xx,y-.107+j*.015,z+.012),(.160,.0008,.0006),'glaze',n)
  box((xx-.051,y,z+.012),(.001,.229,.0009),'rust',n)
 rod((x,y-.128,z+.012),(x,y+.128,z+.012),.0025,'wax',n)
 n=prop('e04_duty_pen',(-.78,.28,.826));x,y,z=-.78,.28,.826
 rod((x-.064,y,z),(x+.057,y,z),.0041,'ink',n,n=12);rod((x+.056,y,z),(x+.067,y,z),.0029,'brass',n,n=10);rod((x+.066,y,z),(x+.071,y,z),.0011,'steel',n,n=7);rod((x-.06,y-.004,z+.004),(x-.023,y-.004,z+.004),.0012,'steel',n,n=6)
def main():
 day_room();practicals();w.finish();w.apply_material_aliases()
 dest=AS/('lod' if w.lite else '')/'e04_duty.glb';bpy.context.view_layer.update()
 bpy.ops.export_scene.gltf(filepath=str(dest),export_format='GLB',export_animations=False,export_morph=True,export_morph_normal=False,export_extras=True,export_cameras=False)
 print('E04 duty',dest,dest.stat().st_size)
if __name__=='__main__':main()
