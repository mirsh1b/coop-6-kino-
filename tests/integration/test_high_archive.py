import importlib.util,json,pathlib,unittest
P=pathlib.Path(__file__).resolve().parents[2];spec=importlib.util.spec_from_file_location('candidate',P/'tools/release/candidate.py');c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c)
class HighArchive(unittest.TestCase):
 def test_catalog_grants_and_shipped_files_agree(self):
  full='assets/visual/actor01.glb';lite='assets/visual/lod/actor01.glb'
  desc={'model':full,'lite':lite,'cast':[{'role':'a','model':full,'liteUrl':lite,'liteKey':'dev'}],'performances':{'R1':{'lite':lite}}}
  for path in ('art/catalog.json','art/units/E04.json'):
   raw=json.dumps({'shots':{'s':desc}}).encode();cur=json.loads(c.high_metadata(path,raw));self.assertNotIn('lite',str(cur));self.assertEqual(c.published_visual_media(cur,[])[0],{full});self.assertTrue(c.include(full));self.assertFalse(c.include(lite));self.assertIn('lite',str(raw))
 def test_only_visual_metadata_changes_in_the_story(self):
  d={'scenes':{'S':{'shots':[{'id':'p','visual':{'model':'assets/visual/set01.glb','lite':'assets/visual/lod/set01.glb'},'when':{'lite':True}}],'text':'lite'}}};x=json.loads(c.high_metadata('story/episodes/E02.json',json.dumps(d).encode()));self.assertFalse('lite' in x['scenes']['S']['shots'][0]['visual']);self.assertTrue(x['scenes']['S']['shots'][0]['when']['lite']);self.assertEqual(x['scenes']['S']['text'],'lite')
 def test_no_disguised_low_geometry_or_unrelated_changes(self):
  d=b'{"shots":{"s":{"model":"assets/visual/lod/actor01.glb"}}}';self.assertRaises(ValueError,c.high_metadata,'art/catalog.json',d);self.assertEqual(c.high_metadata('audio/catalog.json',d),d);self.assertEqual(c.high_metadata('story/episodes/E03.json',b'{"scenes":{}}'),b'{"scenes":{}}')
