"""Asset eligibility tests; no renderer and no artistic claims."""
import unittest
from pathlib import Path
from high_projection_audit import Audit
ROOT=Path(__file__).resolve().parents[2]
class Contract(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  import os
  cls.a=Audit(Path(os.environ.get('P52_AUDIT_ROOT',ROOT)).resolve())
 def inspect(self,shots):
  return self.a.view('denis',{'id':'E00.TEST','durationMs':200,'shots':shots,'cues':[]})
 def shot(self,id='fixture',t=0,ms=200,**q):
  return dict(id=id,kind='stage',atMs=t,durationMs=ms,**q)
 def test_optional_camera_is_required_by_preload(self):
  r=self.inspect([self.shot(),self.shot('p90',cameraId='cam-extra')])
  self.assertEqual(len(r['shots']),2);self.assertEqual(r['shots'][1][2],'cam-extra');self.assertIn('set:no-grant',r['shots'][1][7])
 def test_lite_does_not_satisfy_high_and_ungranted_archive_is_distinct(self):
  r=self.inspect([self.shot(next(iter(self.a.archive_source)),frame='archive',visual={'liteUrl':'@visual/model-lite.glb'})])
  self.assertIn('archive:no-authorized-source-do-not-grant',r['shots'][0][7]);self.assertIn('set:no-grant',r['shots'][0][7])
 def test_a_real_procedural_model_is_not_a_missing_clip(self):
  r=self.inspect([self.shot(visual={'set':'office','setup':'printer','modelUrl':'@visual/e06_shelter.glb','cast':[{'role':'denis','modelUrl':'@visual/actor01.glb'}]})])
  self.assertFalse(r['shots'][0][7]);self.assertTrue(r['shots'][0][9])
 def test_clip_absence_does_not_make_an_unknown_office_camera_valid(self):
  r=self.inspect([self.shot(visual={'set':'office','setup':'unknown','modelUrl':'@visual/e06_shelter.glb','cast':[{'role':'denis','modelUrl':'@visual/actor01.glb'}]})])
  self.assertIn('procedural:unsupported-office-camera',r['shots'][0][8])
 def test_timeline_preload_distinct_from_midcut_draw(self):
  r=self.inspect([self.shot(t=20,ms=80),self.shot('b',t=120,ms=80)])
  self.assertIn('timeline:gap-at-0',r['block']);self.assertIn('timeline:gap-at-100',r['draw'])
if __name__=='__main__':unittest.main()
