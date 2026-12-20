import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from native_pair import local_origin,proof,accepted_mode
class NativePair(unittest.TestCase):
 def test_no_remote_or_credentials(self):
  self.assertEqual(local_origin('http://127.0.0.1:3852/'),'http://127.0.0.1:3852')
  for s in ('https://localhost','http://user@localhost','http://localhost/api','http://10.1.1.1'):
   with self.assertRaises(ValueError):local_origin(s)
 def test_real_and_diagnostic_cannot_substitute(self):
  for mode,backend,q in [('high','software','high'),('flat','qa-flat','qa-fixture')]:
   p=proof({'engine':{'stageBackend':backend,'stageQuality':q,'stageFrameCount':'4','secret':'x'},'health':{}})
   self.assertTrue(accepted_mode(p,mode));self.assertFalse(accepted_mode(p,'flat' if mode=='high' else 'high'));self.assertNotIn('secret',str(p))
   self.assertFalse(accepted_mode(dict(p,draws=0),mode))
 def test_redact_free_text_and_false_high(self):
  p=proof({'health':{'display':{'phase':'secret phase','ack':100,'nick':'badnick'}},'engine':{'stageBackend':'badnick','stageQuality':'auto','stageFrameCount':'1'}})
  self.assertNotIn('badnick',str(p));self.assertNotIn('secret phase',str(p));self.assertFalse(accepted_mode(p,'high'))
