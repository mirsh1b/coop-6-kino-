"""Native lawful projections/portable allowlist for the shared, camera-neutral civic district.
`--inventory` emits only verified public asset paths for the geometric authoring test.
"""
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest
ROOT=Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))
from server.campaign import Campaign
from server.media import MediaAccess
from server.rules import ROLES
from tools.qa.checkpoint_preflight import _prefix,PreflightError
from tools.release.candidate import published_visual_media

BASE='assets/visual/e06_shelter.glb';OUT='assets/visual/e06_shelter_district.glb';FIXED='assets/visual/e06_s02_transfer_context.glb'
SCENES=tuple('E06.S0'+str(n) for n in range(1,6))

def scenes_and_worlds(c):
 roots=[ROOT/'story/tests/routes', ROOT/'tools/qa/scene_recipes']
 for scene in SCENES:
  for f in sorted(p for folder in roots for p in folder.glob('*.json')):
   for ex in (False,True):
    try:w,rev,_=_prefix(c,json.loads(f.read_bytes()),scene,extended_cut=ex)
    except PreflightError:continue # a deliberately partial route only supplies its actual prefix
    yield scene,w,rev

def inventory(c):
 rows=set();samples=Counter()
 for scene,w,_ in scenes_and_worlds(c):
  for seat in ROLES:
   p=c.project(scene,seat,w,{},lambda x:x);samples[scene]+=1
   for shot in p['shots']:
    v=shot.get('visual',{});
    if v.get('modelUrl')==OUT:rows.add((shot['id'],v['clipUrl'],v['dressing']['modelUrl']))
 return dict(projections=samples,rows=sorted(rows))

class District(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.c=Campaign.from_disk(ROOT)
 def test_no_change_to_roles_sets_actors_cameras_voice_or_edits(self):
  base=Campaign.from_disk(ROOT);ids={k for k,v in base.visual.items()if v.get('model')==OUT};self.assertEqual(len(ids),39)
  for k in ids:
   self.assertIn(k[:7],SCENES);base.visual[k]['model']=BASE
  visited=set();proofs=set();projection=Counter()
  for scene,w,rev in scenes_and_worlds(self.c):
   for role in ROLES:
    old=base.project(scene,role,w,{},lambda x:x);new=self.c.project(scene,role,w,{},lambda x:x)
    for shot in new['shots']:
     v=shot.get('visual',{});
     if v.get('modelUrl')!=OUT:continue
     self.assertIn(shot['id'],ids);visited.add(shot['id']);proofs.add((shot['id'],v['clipUrl'],v['dressing']['modelUrl']));v['modelUrl']=BASE
    self.assertEqual(old,new);projection[scene]+=1
  self.assertSetEqual(visited,ids);self.assertEqual(len(proofs),41);self.assertTrue(all(projection[s]>=68 for s in SCENES));
 def test_manifest_no_foreign_candidates_and_previous_observer_unchanged(self):
  ep=[json.loads(p.read_bytes())for p in (ROOT/'story/episodes').glob('E*.json')];old=deepcopy(self.c.visual)
  for v in old.values():
   if v.get('model')==OUT:v['model']=BASE
  previous,_=published_visual_media({'shots':old},ep);current,_=published_visual_media({'shots':self.c.visual},ep)
  self.assertEqual(current-previous,{OUT});self.assertEqual(previous-current,{BASE});self.assertIn(FIXED,current)
  self.assertEqual(self.c.visual['E06.S02.P90']['model'],FIXED)
 def test_complete_native_opaque_ticket_and_recovery(self):
  with_seen=set();runs=0
  for scene,w,rev in scenes_and_worlds(self.c):
   for role in ROLES:
    old=self.c.project(scene,role,w,{},lambda x:x);key=tuple((q['id'],q['visual']['clipUrl']) for q in old['shots'] if q.get('visual',{}).get('modelUrl')==OUT)
    if not key or (role,key) in with_seen:continue
    with_seen.add((role,key));other=next(r for r in ROLES if r!=role);m=MediaAccess(ROOT/'assets');m.begin(role,rev);m.begin(other,rev)
    current=self.c.project(scene,role,w,{},lambda p:m.issue(role,p),lambda p:m.cache_key(role,p));seen=[]
    for q in current['shots']:
     if q['id'] not in {k for k,_ in key}:continue
     v=q['visual'];tok=v['modelUrl'].rsplit('/',1)[1];self.assertEqual(m.resolve(role,tok),ROOT/OUT);self.assertIsNone(m.resolve(other,tok));seen.append(tok);runs+=1
    m.begin(role,rev+1);self.assertTrue(all(m.resolve(role,t) is None for t in seen))
  self.assertGreaterEqual(runs,41)

if __name__=='__main__':
 if len(sys.argv)==2 and sys.argv[1]=='--inventory':print(json.dumps(inventory(Campaign.from_disk(ROOT)),sort_keys=True));
 else:unittest.main()
