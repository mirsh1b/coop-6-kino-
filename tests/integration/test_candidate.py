import importlib.util, json, pathlib, unittest
P=pathlib.Path(__file__).resolve().parents[2]
s=importlib.util.spec_from_file_location('candidate',P/'tools/release/candidate.py');c=importlib.util.module_from_spec(s);s.loader.exec_module(c)
class CandidatePolicy(unittest.TestCase):
 def test_deny_internal_material(self):
  for f in ('docs/GAME_BRIEF.txt','PROGRESS.txt','story/production/episodes.tsv','tests/client/helper.js','server/tests/test_main.py','client/fixtures/fake.js','qa/SCENES.tsv','../server/main.py','.git/config','saves/slot.json','art/SHOT_PLAN.md','assets/visual/complete-story.json','assets/visual/clips/private/other.json','.env'):
   self.assertFalse(c.include(f),f)
 def test_expected_local_assets(self):
  for f in ('START.bat','server/main.py','client/core/clock.mjs','story/episodes/E01.json','assets/audio/abcd.ogg','art/catalog.json','assets/visual/clips/clip123.json','assets/visual/vendor/three.LICENSE.txt'):
   self.assertTrue(c.include(f),f)
 def test_pin(self):
  p=json.loads((P/'tools/release/windows-runtime.json').read_text());self.assertEqual(len(p['sha256']),64);self.assertTrue(p['url'].startswith('https://www.python.org/ftp/python/'+p['version']+'/'));self.assertEqual(p['library'],'python314.zip')
