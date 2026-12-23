"""Physical bounds, no grants or shared-station changes, E09.S02 workshop."""
from pathlib import Path
import math,json,struct,hashlib,unittest,sys
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT),str(ROOT/'tools/art_units'),str(ROOT/'tools/qa')]
from e09_shift_bay import BASE,SHELL,OUT,ID,PREFIX
def glb(r):
 b=(ROOT/r).read_bytes();n=struct.unpack_from('<I',b,12)[0];return json.loads(b[20:20+n]),b[28+n:]
def bounds(g,name):
 m=next(q for q in g['meshes'] if q['name']==name)
 a=[g['accessors'][p['attributes']['POSITION']]for p in m['primitives']]
 return [(min(x['min'][i] for x in a),max(x['max'][i]for x in a))for i in range(3)]
class WorkBay(unittest.TestCase):
 def test_original_shell_preserved(self):
  old,base=glb(SHELL);new,payload=glb(OUT)
  self.assertTrue(payload.startswith(base));self.assertEqual(new['nodes'][:len(old['nodes'])],old['nodes'])
  for a,b in zip(old['meshes'],new['meshes']):
   if a['name']!='p52_return_perimeter':self.assertEqual(a,b);continue
   self.assertEqual(len(a['primitives']),len(b['primitives']))
   for p,q in zip(a['primitives'],b['primitives']):
    if old['materials'][p['material']]['name'] in ('p52_kraft','p52_wrap'):
     # Triangles of the intersecting shelf stock alone are removed; the
     # original camera-visible rear crates and every vertex/normal/UV stay.
     self.assertEqual({**q,'indices':p['indices']},p);self.assertLess(new['accessors'][q['indices']]['count'],old['accessors'][p['indices']]['count'])
    else:self.assertEqual(p,q)
  for a,b in zip(old['materials'],new['materials']):
   if a['name'] not in ('tile','oak','p52_veneer'):self.assertEqual(a,b);continue
   self.assertEqual(b['name'],a['name']);self.assertIn('normalTexture',b)
   for key in ('baseColorTexture','metallicRoughnessTexture'):self.assertIn(key,b['pbrMetallicRoughness'])
  self.assertEqual(new['images'][:len(old['images'])],old['images'])
  self.assertEqual({q['name'].removeprefix(PREFIX)for q in new['nodes'][len(old['nodes']):]},
    {'roller_frame','drying_trolleys','rollstand','clerestory','booth_roof','floor_utilities','shelf_stock'})
  tri=sum(new['accessors'][p['indices']]['count']//3 for m in new['meshes'][len(old['meshes']):] if m['name']!=PREFIX+'shelf_stock' for p in m['primitives'])
  self.assertGreater(tri,4500);self.assertLess(tri,9000);self.assertLess(len(payload)-len(base),2050000)
  self.assertFalse(any(q.get('uri')for q in new.get('images',[])+new['buffers']))
  self.assertEqual({q['name'] for q in new['images'][len(old['images']):]}, {'bay_enamel','bindery_wearing_aggregate','bindery_wearing_gloss','bindery_wearing_relief','bindery_oak-albedo','bindery_wood_table-normal','bindery_wood_table-rough'})
 def test_tools_rest_on_the_physical_floor(self):
  g,_=glb(OUT);mesh=next(m for m in g['meshes'] if m['name']==PREFIX+'floor_utilities')
  apron=next(p for p in mesh['primitives'] if g['materials'][p['material']]['name']==PREFIX+'slab')
  floor=g['accessors'][apron['attributes']['POSITION']]
  for n in ('drying_trolleys','rollstand','roller_frame'):
   b=bounds(g,PREFIX+n);self.assertAlmostEqual(b[1][0],floor['max'][1],places=5,msg=n)
   self.assertGreater((b[0][0]+b[0][1])/2,floor['min'][0]);self.assertLess((b[0][0]+b[0][1])/2,floor['max'][0])
   self.assertGreaterEqual(b[2][0],floor['min'][2]);self.assertLessEqual(b[2][1],floor['max'][2])
 def test_twelve_local_dressings_are_untouched(self):
  a=json.loads((ROOT/'art/units/E09.json').read_bytes())['shots']
  self.assertEqual({id for id,v in a.items()if v['model']==OUT},ID)
  self.assertEqual({id for id,v in a.items()if v['model']==SHELL},
                   {f'E09.S06.P{i:02}'for i in range(1,21)} | {f'E09.S05.P{i:02}'for i in range(1,11)})
  for k in ID:
   self.assertIn(a[k]['dressing']['model'],('assets/visual/e09_accounts_d.glb','assets/visual/e09_accounts_v.glb'))
  tags={json.loads((ROOT/a[k]['clip']).read_text())['duration'] for k in ID}
  self.assertEqual(tags,{15,17})
 def test_clear_of_every_root_and_lens(self):
  g,_=glb(OUT);catalog=json.loads((ROOT/'art/units/E09.json').read_bytes())['shots']
  close=[bounds(g,PREFIX+n) for n in ('drying_trolleys','roller_frame','rollstand','shelf_stock')]
  def margin(p):
   x,y=p;return min(math.hypot(max(lo-x,0,x-hi), max(vlo+y,0,-y-vhi))
                    for ((lo,hi),_,(vlo,vhi)) in close)
  who=10;camera=10;samples=0
  for k in ID:
   clip=json.loads((ROOT/catalog[k]['clip']).read_bytes())
   for data,c in [(t['root'],False)for t in clip['actors'].values()]+[(clip['camera'],True)]:
    for a,b in zip(data,data[1:] or data):
     n=max(1,math.ceil((b[0]-a[0])*20))
     for i in range(n+1):
      t=i/n;d=margin((a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t));samples+=1
      if c:camera=min(camera,d)
      else:who=min(who,d)
  self.assertGreater(samples,10000);self.assertGreater(who,.48);self.assertGreater(camera,.55)
  print('physical clearance: actor centre %.3f m / lens %.3f m (%d positions)'%(who,camera,samples))
if __name__=='__main__':unittest.main()
