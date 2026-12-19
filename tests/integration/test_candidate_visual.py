import importlib.util,pathlib,unittest,io
from PIL import Image
p=pathlib.Path(__file__).resolve().parents[2]/'tools/release/candidate.py';s=importlib.util.spec_from_file_location('candidate',p);c=importlib.util.module_from_spec(s);s.loader.exec_module(c)
class FinalVisuals(unittest.TestCase):
 def test_only_actually_referenced_stills_and_performances(self):
  photo='assets/visual/portraits/p09.webp';clip='assets/visual/clips/a01.json';model='assets/visual/actor01.glb';bad='assets/visual/references/source-photo.jpg';v={'shots':{'P':{'cast':[{'model':model}],'notes':bad,'performances':{'r2':{'clip':clip,'portraits':[{'node':'monitor','photo':photo}],'model':bad}}}}};self.assertEqual(c.published_visual_media(v,[]),({model,photo,clip},{photo}))
  with self.assertRaises(ValueError):c.published_visual_media({'shots':{'p':{'portraits':[{'photo':'assets/visual/portraits/a.gif'}]}}},[])
 def test_private_art_manifest_but_no_studio_materials(self):
  self.assertTrue(c.include("art/units/E04.json"));self.assertFalse(c.include("art/support/E04_SET.json"));self.assertFalse(c.include("art/units/references.json"));self.assertFalse(c.include("art/units/E04/poses.json"))
 def test_static_only(self):
  b=io.BytesIO();Image.new('RGB',(16,16),'red').save(b,'WEBP');d=b.getvalue();c.assert_still_webp(d)
  with self.assertRaises(ValueError):c.assert_still_webp(d[:-4])
  b=io.BytesIO();Image.new('RGB',(16,16),'red').save(b,'WEBP',save_all=True,append_images=[Image.new('RGB',(16,16),'blue')],duration=70)
  with self.assertRaises(ValueError):c.assert_still_webp(b.getvalue())
