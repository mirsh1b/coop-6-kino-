import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from native_pair import console_summary,local_origin,proof,accepted_mode,control_status,vote_step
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

class VoteDiagnostics(unittest.IsolatedAsyncioTestCase):
 def test_console_keeps_diagnostics_without_unrelated_sources(self):
  r={'build':'private temporary path','lastView':{'html':'not allowed'},'errors':0,'check':'votes','voteTrace':[{'role':'denis','action':'select','completed':False,'ms':12}],'lastControls':{'denis':control_status({'answerTarget':False,'raw':'ignore'})}}
  out=console_summary(r)
  self.assertEqual(set(out),{'check','voteTrace','lastControls','errors'})
  self.assertNotIn('private',str(out));self.assertNotIn('ignore',str(out))
 def test_control_details_only_include_bounded_counts_and_flags(self):
  self.assertEqual(control_status(None),{'sampled':False})
  raw={'options':3,'selected':1,'sheetVisible':True,'confirmVisible':'secret','roleName':'private','answerTarget':False}
  self.assertEqual(control_status(raw),{'sampled':True,'sheetVisible':True,'answerTarget':False,'options':3,'selected':1})
  self.assertEqual(control_status({'options':True,'selected':65}),{'sampled':True})
 async def test_timeout_marks_exact_attempt_and_is_not_suppressed(self):
  async def step(fail):
   if fail:raise TimeoutError('must never serialize exception text')
  r={}
  await vote_step(r,'denis','select',step(False))
  with self.assertRaises(TimeoutError):await vote_step(r,'denis','confirm',step(True))
  self.assertEqual([(i['role'],i['action'],i['completed']) for i in r['voteTrace']],[('denis','select',True),('denis','confirm',False)])
  self.assertTrue(all(i['ms']>=0 for i in r['voteTrace']))
  self.assertNotIn('must never',str(r))
