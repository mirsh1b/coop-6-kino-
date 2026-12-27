import importlib.util, json, pathlib, unittest
P=pathlib.Path(__file__).resolve().parents[2]
s=importlib.util.spec_from_file_location('candidate',P/'tools/release/candidate.py');c=importlib.util.module_from_spec(s);s.loader.exec_module(c)
class CandidatePolicy(unittest.TestCase):
 def test_deny_internal_material(self):
  for f in ('docs/GAME_BRIEF.txt','PROGRESS.txt','story/production/episodes.tsv','tests/client/helper.js','server/tests/test_main.py','client/fixtures/fake.js','qa/SCENES.tsv','../server/main.py','.git/config','saves/slot.json','art/SHOT_PLAN.md','assets/visual/complete-story.json','assets/visual/clips/private/other.json','.env'):
   self.assertFalse(c.include(f),f)
 def test_expected_local_assets(self):
  for f in ('START.bat','LAUNCH.bat','launcher/main.py','launcher/proxy.py','launcher/index.html','server/main.py','client/core/clock.mjs','story/episodes/E01.json','story/ranks.json','assets/audio/abcd.ogg','art/catalog.json','assets/visual/clips/clip123.json','assets/visual/vendor/three.LICENSE.txt'):
   self.assertTrue(c.include(f),f)
 def test_pin(self):
  p=json.loads((P/'tools/release/windows-runtime.json').read_text());self.assertEqual(len(p['sha256']),64);self.assertTrue(p['url'].startswith('https://www.python.org/ftp/python/'+p['version']+'/'));self.assertEqual(p['library'],'python314.zip')
 def test_only_current_referenced_audio_is_shipped(self):
  name='assets/audio/'+'a'*16+'.ogg';digest='a'*64
  row={'url':'/'+name,'sha256':digest}
  self.assertEqual(c.soundtrack_members([{'L001':row},{'FX.01':row}]),{name:digest})
  for bad in ({'url':'../demo.wav','sha256':digest},{'url':'/'+name,'sha256':'unknown'}):
   with self.assertRaises(ValueError):c.soundtrack_members([{'L001':bad}])
  with self.assertRaises(ValueError):c.soundtrack_members([{'L001':row},{'FX.01':dict(row,sha256='b'*64)}])
