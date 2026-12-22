"""The reading-room finish uses the same published model across all 92 existing shots.
--inventory gives the optical test its actual legal cut/overlay paths. The six additional
cases below use ordinary simultaneous answers (never injected flags or impossible worlds).
"""
from collections import Counter
from pathlib import Path
import hashlib,json,sys,unittest
ROOT=Path(__file__).resolve().parents[2]
if str(ROOT)not in sys.path:sys.path.insert(0,str(ROOT))
from server.campaign import Campaign
from server.media import MediaAccess
from server.rules import ROLES
from tools.qa.checkpoint_preflight import _prefix,PreflightError
from tools.release.candidate import published_visual_media
ASSET='assets/visual/e05_reading.glb';SCENES=['E05.S'+str(n).zfill(2)for n in range(1,11)]

def cases():
 stocks=[(f.stem,json.loads(f.read_bytes()))for f in sorted([*(ROOT/'story/tests/routes').glob('*.json'),*(ROOT/'tools/qa/scene_recipes').glob('*.json')])];base=dict(stocks)['a']
 yield from stocks
 for ds,vs in [('1','2'),('1','3'),('2','1'),('2','2'),('2','3'),('3','1')]:
  # For one pair this also witnesses the official source; another ordinary
  # fourth decision sends the shared ending, both absent from the previous bank.
  r=dict(base);r['E05.C01']={'denis':'D'+ds,'vera':'V'+vs};r['E05.C02']={'denis':'D1','vera':'V1'};r['E05.C04']={'denis':'D3','vera':'V1'};yield 'lib'+ds+vs,r

def worlds(c):
 recipes=list(cases())
 for scene in SCENES:
  for name,r in recipes:
   for ex in (0,1):
    try:w,rev,_=_prefix(c,r,scene,extended_cut=bool(ex))
    except PreflightError:continue # authored choices need not reach every scene
    yield scene,name,ex,w,rev

def inventory(c):
 rows=set();samples=Counter()
 for scene,_,_,w,_ in worlds(c):
  for role in ROLES:
   sceneobj=c.project(scene,role,w,{},lambda x:x);samples[scene]+=1
   for q in sceneobj['shots']:
    v=q.get('visual',{});
    if v.get('modelUrl')==ASSET:rows.add((q['id'],v['clipUrl'],v.get('dressing',{}).get('modelUrl','')))
 return dict(projections=samples,rows=sorted(rows))

class ReadingRoom(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.c=Campaign.from_disk(ROOT)
 def test_no_new_public_asset_name_or_seat_permission_for_any_return(self):
  ids={k for k,v in self.c.visual.items()if v.get('model')==ASSET};self.assertEqual(len(ids),92);seen=set();recipes=set();clipsets=set();pcount=0
  for scene,name,ex,w,rev in worlds(self.c):
   for role in ROLES:
    other=next(r for r in ROLES if r!=role);m=MediaAccess(ROOT/'assets');m.begin(role,rev);m.begin(other,rev)
    expected=self.c.project(scene,role,w,{},lambda x:x);proj=self.c.project(scene,role,w,{},lambda x:m.issue(role,x),lambda x:m.cache_key(role,x))
    for q,r in zip(expected['shots'],proj['shots']):
     orig=q.get('visual',{});v=r.get('visual',{});
     if orig.get('modelUrl')!=ASSET:continue
     seen.add(q['id']);recipes.add((role,ex));pcount+=1
     tok=v['modelUrl'].rsplit('/',1)[1];self.assertEqual(m.resolve(role,tok),ROOT/ASSET);self.assertIsNone(m.resolve(other,tok));self.assertNotIn('e05_reading.glb',str(v));
     self.assertEqual(m.resolve(role,v['clipUrl'].rsplit('/',1)[1]),ROOT/orig['clipUrl']);self.assertEqual(set(v.get('dressing',{})),set(orig.get('dressing',{}))|({'modelKey'} if orig.get('dressing')else set()))
     if orig.get('dressing'):self.assertEqual(m.resolve(role,v['dressing']['modelUrl'].rsplit('/',1)[1]),ROOT/orig['dressing']['modelUrl'])
     clipsets.add((q['id'],orig['clipUrl'],orig.get('dressing',{}).get('modelUrl','')))
  self.assertSetEqual(seen,ids);self.assertEqual(len(recipes),4);self.assertEqual(len(clipsets),96);self.assertGreater(pcount,1000)
 def test_source_geometry_materials_and_antique_skin_are_identical(self):
  # The source/bin checks are independent of Git, so a clean source or exported QA tree can verify them.
  sys.path.insert(0,str(ROOT/'tools/art_units'))
  try:
   from e05_reading_reverse import make,clean,pages
   b=(ROOT/ASSET).read_bytes();j,data=clean(*pages(b));self.assertEqual(hashlib.sha256(data).hexdigest(),'8ab5af7a0ba94e0e30f39382bd47094f54f26fdcaf4a893c8144f3054bd2f3b1');self.assertEqual(hashlib.sha256(json.dumps(j,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest(),'9f715c57b8f284cb73e44f057bc5b90b00bf88852b9accb0b01eaa71ee7091aa')
   self.assertEqual(make(b),b)
  finally:sys.path.pop(0)
 def test_packaging_keeps_one_shared_reading_room(self):
  eps=[json.loads(p.read_bytes())for p in (ROOT/'story/episodes').glob('E*.json')];files,_=published_visual_media({'shots':self.c.visual},eps)
  self.assertIn(ASSET,files);self.assertFalse(any('reading_reverse' in f for f in files));

if __name__=='__main__':
 if len(sys.argv)==2 and sys.argv[1]=='--inventory':print(json.dumps(inventory(Campaign.from_disk(ROOT))));
 else:unittest.main()
