"""Static motion contract, not visual acceptance of the entire parking sequence."""
import json,unittest,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'tools/art'))
from park_footprint import arrange
class Parking(unittest.TestCase):
 def test_both_lenses_share_absolute_crew_and_cloth_footprint(self):
  base=ROOT/'assets/visual/clips';left,right=[json.loads((base/(s+'.json')).read_text()) for s in ('b031d','b031v')]
  for k in ('actors','props'):self.assertEqual(left[k],right[k])
  for role in ('anton','worker'):
   self.assertEqual(set(left['actors'][role]['hands']),{'l','r'});self.assertEqual(left['actors'][role]['hands']['r']['pad'],'palm')
   for t,x,y,yaw in left['actors'][role]['root']:
    # 1.70m is the source tarp depth; allow 0.18m for an extended shoe and
    # another 0.17m for both of the existing lateral fabric morphs.
    self.assertGreater(y-.18,1.70+left['props']['pool_cover']['transform'][0][2]+.17)
  self.assertNotEqual(left['camera'],right['camera'])
 def test_never_overrides_measured_prop_or_restores_the_sheet_between_cuts(self):
  key=[[0,0,-1.89,0,0,0,0,1]];v={'props':{'pool_cover':{'transform':key}}};self.assertEqual(arrange(v)['props']['pool_cover']['transform'],key)
  cat=json.loads((ROOT/'art/catalog.json').read_text())['shots'];actual=0
  for s in cat.values():
   if s.get('model')!='assets/visual/set05.glb':continue
   v=json.loads((ROOT/s['clip']).read_text());self.assertIn('transform',v['props']['pool_cover']);actual+=1
  self.assertGreaterEqual(actual,20)
if __name__=='__main__':unittest.main()
