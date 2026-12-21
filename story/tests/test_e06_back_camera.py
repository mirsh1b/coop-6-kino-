"""Both seats select a neutral optional camera only while the observer can work."""
from pathlib import Path
import json,unittest,sys,struct
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT)]
from server.campaign import Campaign
from server.media import MediaAccess
from tools.qa.checkpoint_preflight import _prefix
class BackCamera(unittest.TestCase):
 def test_both_edited_performances_and_privacy(self):
  c=Campaign.from_disk(ROOT);sc='E06.S02'
  for recipe,basename,midcode in [('a','e06_wait_observer',5),('r2b2','e06_wait_fixed_t',7)]:
   plan=json.loads(((ROOT/('story/tests/routes' if recipe=='a' else 'tools/qa/scene_recipes')/(recipe+'.json'))).read_bytes());w,*_=_prefix(c,plan,sc)
   for i,role in enumerate(('denis','vera')):
    access=MediaAccess(ROOT/'assets');access.begin(role,(sc,role))
    get=lambda world:c.project(sc,role,world,{},lambda p:access.issue(role,p))['shots']
    shot=next(q for q in get(w) if q['id']==sc+'.P90');self.assertEqual((shot['atMs'],shot['durationMs'],shot['cameraId']),(18000,38000,'cam-timur'))
    grant=shot['visual'];p=lambda obj:access.resolve(role,obj.rsplit('/',1)[1]);clipfile=p(grant['clipUrl']);self.assertEqual(clipfile.stem,basename);clip=json.loads(clipfile.read_bytes())
    self.assertIsNone(access.resolve(('vera','denis')[i],grant['clipUrl'].split('/')[-1]));self.assertNotIn('timur',clip['actors'])
    self.assertEqual(clip['duration'],38);self.assertEqual((clip['camera'][0][0],clip['camera'][-1][0]),(0,38))
    self.assertFalse(any(k.startswith(('d_','v_')) for k in clip['props']))
    glb=p(grant['dressing']['modelUrl']).read_bytes();j=json.loads(glb[20:20+struct.unpack_from('<I',glb,12)[0]]);old=json.loads((ROOT/('assets/visual/clips/ce06s02p%02d.json'%(midcode+i))).read_bytes())
    self.assertFalse(any(x.get('name','').startswith(('d_','v_','yardprint')) for table in ('images','nodes','materials','meshes') for x in j.get(table,[])))
    self.assertEqual(clip['props']['shelter_folded_platform']['transform'][0],old['props']['shelter_folded_platform']['transform'][0])
    self.assertEqual(clip['props']['shelter_folded_platform']['transform'][-1][1:],old['props']['shelter_folded_platform']['transform'][-1][1:])
    self.assertNotEqual(clip['camera'][0][1:4],old['camera'][0][1:4])
    for unavailable in ('dead','injured'):
     state={**w,'status':{**w['status'],'timur':unavailable}}
     self.assertNotIn(sc+'.P90',[q['id'] for q in get(state)])
if __name__=='__main__':unittest.main()
