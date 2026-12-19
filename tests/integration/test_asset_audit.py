import importlib.util,pathlib,unittest
P=pathlib.Path(__file__).resolve().parents[2];s=importlib.util.spec_from_file_location('asset_audit',P/'tools/qa/asset_audit.py');a=importlib.util.module_from_spec(s);s.loader.exec_module(a)
class NestedReferences(unittest.TestCase):
 def test_both_places_and_archives_are_counted(self):
  sc={'cues':[{'lineId':'L001'},{'fxId':'FX.01'}],'decision':{'vera':{'options':[{'relay':{'lineId':'L002'}}]}},'future':[{'archive':True,'lineId':'L003'}]}
  self.assertEqual([(k,v) for k,v,row in a.sound_cues(sc)],[('lineId','L001'),('fxId','FX.01'),('lineId','L002'),('lineId','L003')])
 def test_names_in_dialogue_are_not_files(self):
  self.assertEqual(list(a.sound_cues({'text':'lineId','speaker':'fxId'})),[])
 def test_role_source_cannot_collide_or_switch_in_a_rare_line(self):
  v={'a':'TTS:1','b':'TTS:2'};au={k:{'voiceId':n} for k,n in v.items()}
  self.assertFalse(a.casting_guard(v,v,v,au,{'R':{'speaker':'b','voiceId':'TTS:2'}}))
  bad=a.casting_guard({'a':'TTS:1','b':'tts:1'},dict(v,c='third'),v,au,{'rare':{'speaker':'b','voiceId':'TTS:2'}})
  self.assertEqual(bad['reusedActorVoice'],{'a','b'})
  self.assertIn('c',bad['missingStableSpeakerSource']);self.assertIn('b',bad['speakerChangedFromCastingBaseline'])
  self.assertIn('rare',bad['lineSourceDiffersFromActor']);self.assertIn('b',bad['sourceDiffersFromAudition'])
