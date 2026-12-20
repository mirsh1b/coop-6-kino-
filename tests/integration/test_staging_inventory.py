import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'tools/qa'))
from staging_inventory import scan
class Inventory(unittest.TestCase):
 def test_both_roles_and_every_option_required(self):
  p={'id':'E01.S02.P01','kind':'stage','visibility':'denis','variant':'R1'};q={'id':'E01.S02.P02','kind':'stage','visibility':'vera'}
  scenes={'E01.S02A':{'shots':[p,q]},'E01.S02B':{'shots':[{**p,'variant':'R2'},q]}}
  common={'model':'assets/x.glb','cast':[{'role':'denis','model':'assets/a.glb'}]};one={**common,'variantOnly':True,'performances':{'R1':{'clip':'assets/1.json'}}}
  out=scan(scenes,{p['id']:one,q['id']:common},{'assets/x.glb','assets/a.glb','assets/1.json'});self.assertEqual(out['totals']['completeModelGrants'],0);self.assertEqual(out['totals']['partialModelGrants'],1);self.assertEqual(out['totals']['highStageGrants'],3);self.assertEqual(out['totals']['canonicalScenes'],1)
 def test_dangling_dressing_does_not_count_or_imply_screening(self):
  s={'id':'E02.S01.P01','kind':'stage','visibility':'both'};u={'model':'assets/s.glb','cast':[{'model':'assets/a.glb'}],'dressing':{'model':'assets/d.glb'}};result=scan({'E02.S01':{'shots':[s]}},{s['id']:u},{'assets/s.glb','assets/a.glb'});self.assertEqual(result['totals']['highStageGrants'],0);self.assertEqual(result['newSignedReviews'],0)
if __name__=='__main__':unittest.main()
