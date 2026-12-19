import sys,pathlib,unittest,copy,json
P=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(P/'tools/art_units'))
from e04_reels import at,window
class CutMotion(unittest.TestCase):
 def test_boundary_and_no_future_disclosure(self):
  raw={'root':[[0,0,0,20],[9,1,1,30],[14,2,4,36],[31,8,7,90]]};x=window(raw,9.5,15)
  self.assertEqual(x['root'][0],[0,*at(raw['root'],9.5)]);self.assertEqual(x['root'][-1],[5.5,*at(raw['root'],15)]);self.assertNotIn([31,8,7,90],x['root'])
 def test_unrelated_channel_and_constant(self):
  self.assertEqual(window({'held':{'actor':'denis','weight':[[0,1]]}},15,31),{'held':{'actor':'denis','weight':[[0,1],[16,1]]}})
