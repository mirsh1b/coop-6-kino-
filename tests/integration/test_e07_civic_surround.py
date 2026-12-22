"""Scope, real routes and source proof for the retained E07 municipal model path."""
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
ASSET='assets/visual/e07_civic_link.glb';SCENES=['E07.S0'+str(n)for n in range(2,6)]

def cases():
 stocks=[(f.stem,json.loads(f.read_bytes()))for f in sorted([*(ROOT/'story/tests/routes').glob('*.json'),*(ROOT/'tools/qa/scene_recipes').glob('*.json')])];yield from stocks
 for base in ('d','h1'):
  for who in '23':
   for how in '12':
    r=dict(dict(stocks)[base]);r['E06.C03']={'denis':'D'+who,'vera':'V2'};r['E07.C01']={'denis':'D'+how,'vera':'V1'};yield base+'cv'+who+how,r

def worlds(c):
 recipes=list(cases())
 for scene in SCENES:
  for name,r in recipes:
   for ex in (0,1):
    try:w,rev,_=_prefix(c,r,scene,extended_cut=bool(ex))
    except PreflightError:continue
    yield scene,name,ex,w,rev

def inventory(c):
 rows=set();samples=Counter()
 for scene,_,_,w,_ in worlds(c):
  for role in ROLES:
   pp=c.project(scene,role,w,{},lambda x:x);samples[scene]+=1
   for q in pp['shots']:
    v=q.get('visual',{});
    if v.get('modelUrl')==ASSET:rows.add((q['id'],v['clipUrl'],v.get('dressing',{}).get('modelUrl','')))
 return dict(projections=samples,rows=sorted(rows))

class CivicModel(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.c=Campaign.from_disk(ROOT)
 def test_model_remains_the_identical_authorized_path_for_each_existing_slot(self):
  ids={k for k,v in self.c.visual.items()if v.get('model')==ASSET};self.assertEqual(len(ids),42);rows=set();views=0
  for scene,_,_,w,rev in worlds(self.c):
   for role in ROLES:
    media=MediaAccess(ROOT/'assets');other=next(r for r in ROLES if r!=role);media.begin(role,rev);media.begin(other,rev)
    exp=self.c.project(scene,role,w,{},lambda x:x);proj=self.c.project(scene,role,w,{},lambda p:media.issue(role,p));views+=1
    for p,q in zip(exp['shots'],proj['shots']):
     v=p.get('visual',{});n=q.get('visual',{});
     if v.get('modelUrl')!=ASSET:continue
     for old,new in ((ASSET,n['modelUrl']),(v['clipUrl'],n['clipUrl']),(v.get('dressing',{}).get('modelUrl'),n.get('dressing',{}).get('modelUrl'))):
      if not old:continue
      t=new.rsplit('/',1)[1];self.assertEqual(media.resolve(role,t),ROOT/old);self.assertIsNone(media.resolve(other,t))
     rows.add((p['id'],v['clipUrl'],v.get('dressing',{}).get('modelUrl','')))
  self.assertSetEqual({a[0]for a in rows},ids);self.assertGreaterEqual(len(rows),49);self.assertGreaterEqual(views,600)
 def test_existing_glb_is_exact_without_new_layer_and_package_path_is_unchanged(self):
  sys.path.insert(0,str(ROOT/'tools/art_units'))
  try:
   from e07_civic_link import civic
   class Mem:
    def write_bytes(self,b):self.b=b
   a=Mem();b=Mem();civic(surround=False).emit(a);civic().emit(b)
   self.assertEqual(hashlib.sha256(a.b).hexdigest(),'ae9b07fb7d7da386bf9cfe0e94eb1d1802bf4471971bb5f9f9834c8655c1ff3b');self.assertEqual((ROOT/ASSET).read_bytes(),b.b)
   import struct
   k=struct.unpack_from('<I',a.b,12)[0];j=struct.unpack_from('<I',b.b,12)[0];self.assertTrue(b.b[28+j:].startswith(a.b[28+k:]));x=json.loads(a.b[20:20+k]);y=json.loads(b.b[20:20+j]);
   for field in ('nodes','meshes','materials','bufferViews','accessors','images','textures'):self.assertEqual(y[field][:len(x[field])],x[field]);
  finally:sys.path.pop(0)
  ep=[json.loads(p.read_bytes())for p in (ROOT/'story/episodes').glob('E*.json')];files,_=published_visual_media({'shots':self.c.visual},ep);self.assertIn(ASSET,files)

if __name__=='__main__':
 if len(sys.argv)==2 and sys.argv[1]=='--inventory':print(json.dumps(inventory(Campaign.from_disk(ROOT))));
 else:unittest.main()
