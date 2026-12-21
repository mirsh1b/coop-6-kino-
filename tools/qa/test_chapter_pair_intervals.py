import importlib.util,json,tempfile,unittest
from pathlib import Path
s=importlib.util.spec_from_file_location('cp',Path(__file__).with_name('chapter_pair.py'));cp=importlib.util.module_from_spec(s);s.loader.exec_module(cp)
class Test(unittest.TestCase):
 def test_no_other_seat_or_advance_at_pause(self):
  with tempfile.TemporaryDirectory() as d:
   z=cp.Intervals(Path(d));q={'scene':{'id':'E01.S01','durationMs':1000},'sceneRev':3,'phase':'playing','paused':False,'elapsedMs':1}
   for r in ('denis','vera'):z.record(r,q)
   z.frame('vera',{'rev':3,'playedMs':68});z.frame('vera',{'rev':3,'playedMs':68});z.frame('vera',{'rev':3,'playedMs':2})
   z.record('vera',{**q,'paused':True,'elapsedMs':900});z.frame('denis',{'rev':999,'playedMs':999999});z.save()
   v=json.loads((Path(d)/'vera/role-intervals.json').read_bytes())['scenes'][0];h=json.loads((Path(d)/'denis/role-intervals.json').read_bytes())['scenes'][0]
   self.assertEqual((v['maxHostElapsedMs'],v['maxPublishedClientFrameMs'],v['distinctAdvancingFrameClaims']), (900,68,1));self.assertEqual(v['phaseCounts'],{'playing':1,'hold':1});self.assertIsNone(h['maxPublishedClientFrameMs'])
if __name__=='__main__':unittest.main()
