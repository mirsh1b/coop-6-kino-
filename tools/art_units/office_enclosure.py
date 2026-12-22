"""Complete the existing shared station's missing room edges, not its action.

Original office and any different locations stay unmodified. At the opening,
this reproducible static room backing is an extra, ordinary scene-local High
artist asset. The already-existing return-office generator appends the same
physical backing after it produces its specific service-tray geometry. Existing
source plaster (Poly Haven CC0, see art/SOURCES.md) feeds the same visible
wall finish; no outside visual reference or live proprietary texture is copied.
"""
from pathlib import Path
import argparse, io, json, struct
from PIL import Image,ImageEnhance
from e03_court_model import Model,ROOT
from e07_key_return import combine_static

CATALOG=Path('art/catalog.json')
AS='assets/visual/'
ORIGINAL=AS+'set01.glb'
DRESSING=AS+'p52_station_room_shell.glb'
RETURN=AS+'e10_return_office.glb'
OPENING=tuple(f'E01.S01.P{i:02}' for i in range(1,6))
PREFIX='p52_room_shell_'


def texture(root,name,contrast=1.,size=512):
 raw=(root/ORIGINAL).read_bytes();n=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+n]);bins=raw[28+n:]
 im=next(x for x in g['images'] if x['name']==name);v=g['bufferViews'][im['bufferView']];off=v.get('byteOffset',0)
 with Image.open(io.BytesIO(bins[off:off+v['byteLength']])) as src:
  img=src.convert('RGB')
 img.thumbnail((size,size),Image.Resampling.LANCZOS)
 if contrast!=1.:img=ImageEnhance.Contrast(img).enhance(contrast)
 with io.BytesIO() as data:
  img.save(data,'JPEG',quality=89,subsampling=0,optimize=True)
  return 'image/jpeg',data.getvalue()


def enclosure(root=ROOT):
 w=Model()
 w.maps.update(wall_same=texture(root,'plaster-albedo',.94),wainscot_same=texture(root,'lower-albedo',.93,384),wood_same=texture(root,'veneer-albedo',.91,384))
 m=(('plaster','ffffff',.90,0,'wall_same'),('enamel','ffffff',.80,0,'wainscot_same'),('oak','ded9c6',.70,0,'wood_same'),
    ('base','424e49',.76,0,None),('joint','69756e',.86,0,None),('floor','687a73',.72,0,None),
    ('cap','bdb8a2',.83,0,None),('metal','70796f',.57,.14,None),('register','4f5c56',.76,.04,None),('pinboard','797a64',.94,0,None))
 for args in m:w.mat('p52_office_'+args[0],*args[1:])
 def box(node,material,p,d):return w.box(PREFIX+node,'p52_office_'+material,p,d)
 # The old long walls end at z=3.04m with no roof. Carry their real office
 # plaster up to a deep high return rather than hang a flat dark card in view.
 # There is deliberately no artificial roof occluder across the established
 # key/window light paths. The actual highest approved lens rays meet the
 # upper longitudinal walls; shadow camera and window aperture remain open.
 x0,x1,y0,y1=-4.18,4.18,-4.18,3.75
 mid=(y1+y0)/2;span=y1-y0
 low,top=3.036,4.44
 for x in (x0,x1):
  box('upper','plaster',(x,mid,(low+top)/2),(.14,span+.14,top-low))
 for y in (y0,y1):
  box('upper','plaster',(0,y,(low+top)/2),(8.48,.14,top-low))
 # Narrow casing follows interior corner and leaves the window heads and old
 # sign at their present coordinates; it is a finish seam, not a blocking beam.
 z=3.083
 for x in (x0+.067,x1-.067):box('fascia','cap',(x,mid,z),(.028,span-.13,.09))
 for y in (y0+.068,y1-.068):box('fascia','cap',(0,y,z),(8.25,.032,.09))
 # Camera-facing missing southern wall is the natural staff side of the
 # station. Floor continuing to that wall covers the documented down-angle
 # hole without interfering with a single foreground/cast point.
 box('staff_wall','plaster',(0,y0,(low+.018)/2),(8.48,.14,low+.018))
 box('staff_wall','enamel',(0,y0+.074,.652),(8.28,.022,1.296))
 box('staff_wall','cap',(0,y0+.090,1.304),(8.28,.039,.037))
 box('staff_wall','base',(0,y0+.096,.064),(8.29,.061,.123))
 # A continuous subfloor meets the original slab; same-scale floor strips.
 box('staff_threshold','joint',(0,-3.95,-.045),(8.69,.55,.09))
 for j in range(11):
  box('staff_threshold','floor',(-3.80+j*.760,-3.972,.003),(.754,.274,.006))
 # Purposeful permanent fittings only: two filing fronts and one recessed
 # ventilation return belong on the staff service wall, never in the route.
 # No text, plot marks, extra lighting or duplicated printer/doors.
 for x in (-2.77,-1.69):
  box('filewall','base',(x,y0+.092,.575),(1.035,.059,1.125))
  for z in (.195,.474,.753,.974):
   box('filewall','oak',(x,y0+.130,z),( .952,.044,.208))
   box('filewall','metal',(x,y0+.162,z+.042),(.145,.044,.023))
 for z in (1.486,2.025):box('board','oak',(.62,y0+.087,z),(1.70,.052,.045))
 for x in (-.215,1.455):box('board','oak',(x,y0+.087,1.757),(.045,.056,.56))
 box('board','pinboard',(.62,y0+.081,1.756),(1.604,.026,.480))
 x,y,z=2.86,3.665,3.42
 box('return_grille','register',(x,y,z),(.61,.041,.294))
 box('return_grille','metal',(x-.316,y-.011,z),(.035,.035,.317));box('return_grille','metal',(x+.316,y-.011,z),(.035,.035,.317))
 for zz in (-.145,-.097,-.049,0,.049,.097,.145):box('return_grille','metal',(x,y-.012,z+zz),(.637,.055,.012))
 # The shared western window is genuinely open to an exterior yard. A small
 # missing pair of diagonal rays looked past the end of the old building.
 # Continue its residential/municipal wing with real recessed rear windows
 # and pavement, well behind the old glazing and window-light line.
 box('west_footway','joint',(-7.93,11.0,-.074),(4.36,8.35,.148))
 box('west_wing','base',(-8.57,11.05,.405),(1.83,7.86,.81))
 box('west_wing','plaster',(-8.57,11.05,3.05),(1.82,7.84,4.52))
 box('west_wing','cap',(-8.57,11.05,5.34),(1.96,7.96,.14))
 for yy in (7.936,9.71,11.48,13.23,14.24):
  for zz in (1.72,3.57):
   box('west_reveals','register',(-7.649,yy,zz),(.066,1.03,1.39))
   box('west_reveals','joint',(-7.620,yy,zz),(.031,.88,1.24))
   for y0 in (yy-.451,yy+.451):box('west_reveals','cap',(-7.596,y0,zz),(.076,.060,1.31))
   box('west_reveals','metal',(-7.586,yy,zz+.026),(.086,.905,.044))
   box('west_reveals','cap',(-7.568,yy,zz-.690),(.239,1.11,.073))
 return w


def apply_opening(root):
 src=root/CATALOG;doc=json.loads(src.read_text());rows=doc['shots'];changed=[]
 for key in OPENING:
  row=rows[key];assert row['model']==ORIGINAL and row['set']=='office'
  if row.get('dressing')=={'model':DRESSING}:continue
  assert 'dressing' not in row,key
  row['dressing']={'model':DRESSING};changed.append(key)
 assert set(k for k,r in rows.items() if (r.get('dressing') or {}).get('model')==DRESSING)==set(OPENING)
 if changed:src.write_text(json.dumps(doc,ensure_ascii=False,separators=(',',':'))+'\n')
 return changed


def extend_return(path,root=ROOT):
 src=root/DRESSING
 raw=path.read_bytes();n=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+n]);assert not any(x.get('name','').startswith(PREFIX) for x in g['nodes'])
 # combine_static overwrites its first argument. Start with a beside-file
 # copy of the exact dressing, then atomically replace the generated set.
 temp=path.with_suffix('.shelltmp')
 try:
  if src.is_file():temp.write_bytes(src.read_bytes())
  else:enclosure(root).emit(temp)
  combine_static(temp,path);temp.replace(path)
 finally:temp.unlink(missing_ok=True)


if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=ROOT);p.add_argument('--activate',action='store_true');p.add_argument('--output',type=Path)
 u=p.parse_args();out=u.output or u.root/DRESSING
 enclosure(u.root).emit(out)
 if u.activate:
  assert out==u.root/DRESSING
  print('opening records:',','.join(apply_opening(u.root)))
  from e10_printer_tray import shape
  print('return service-tray vertices:',shape(u.root))
