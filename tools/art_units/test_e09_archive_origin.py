"""Match every five-second inset to its actual previous role/variant and source clock, not a reconstruction."""
from copy import deepcopy
import itertools,json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from server.campaign import Campaign
from tools.qa.checkpoint_preflight import _prefix

class ArchiveOrigin(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.c=Campaign.from_disk(ROOT);cls.route=json.loads((ROOT/'story/tests/routes/d.json').read_bytes())
 def material(self,sid,world,role):
  return [s for s in self.c.project(sid,role,world,{},lambda p:p)['shots'] if s.get('frame') in ('bodycam','archive') and s.get('id','').startswith('E08.T01.')]
 def test_actual_origin_both_seats_all_past_outcomes(self):
  seen=set()
  for dk,vk,pair in itertools.product(('D1','D2'),('V1','V2'),(('D2','V1','safe'),('D3','V1','wound'),('D3','V2','loss'))):
   with self.subTest(dk=dk,vk=vk,outcome=pair[-1]):
    route=deepcopy(self.route);route.update({'E08.C01':dict(denis=dk,vera=vk),'E08.C02':dict(denis=pair[0],vera=pair[1]),'E08.C03':dict(denis='D2',vera='V2')})
    first=_prefix(self.c,route,'E08.S03')[0];later=_prefix(self.c,route,'E09.S01')[0];prior=deepcopy(later)
    self.assertEqual((later['status']['timur'],first['flags']['dark.nina']),('dead',pair[-1]))
    for role in ('denis','vera'):
     (live,)=self.material('E08.S03',first,role);(archive,)=self.material('E09.S01',later,role)
     self.assertEqual((archive['id'],archive['variant'],archive['cameraId']), (live['id'],live['variant'],live['cameraId']))
     self.assertEqual((archive['sourceTakeId'],archive['sourceOffsetMs'],archive['atMs'],archive['durationMs']),('E08.T01',85000,10000,5000))
     self.assertEqual(archive['visual']['clipUrl'],live['visual']['clipUrl']);self.assertEqual(archive['visual']['cast'],live['visual']['cast']); self.assertEqual(archive['visual']['modelUrl'],live['visual']['modelUrl']);seen.add((role,archive['id'],archive['variant']))
     source=json.loads((ROOT/live['visual']['clipUrl']).read_bytes());self.assertEqual(source['clock'],'take');self.assertLessEqual(source['camera'][0][0],85);self.assertGreaterEqual(source['camera'][-1][0],90)
     unwatched=deepcopy(later);unwatched['visited'].remove('E08.S03');(missing,)=self.material('E09.S01',unwatched,role);self.assertNotIn('sourceTakeId',missing);self.assertNotIn('visual',missing)
    self.assertEqual(prior,later)
  self.assertEqual(len(seen),12)
 def test_no_extra_camera_in_ordinary_or_incomplete_histories(self):
  for role in ('denis','vera'):
   w=_prefix(self.c,self.route,'E09.S01')[0];w['status']['timur']='healthy';self.assertEqual(self.material('E09.S01',w,role),[])
   w['status']['timur']='dead';w['flags'].pop('dark.nina',None);self.assertEqual(self.material('E09.S01',w,role),[])
if __name__=='__main__':unittest.main()
