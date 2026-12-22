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
 def test_empty_matching_override_is_an_explicit_host_grant(self):
  s={'id':'E07.S01.P30','kind':'stage','visibility':'both','variant':'A'};u={'model':'assets/room.glb','cast':[{'model':'assets/person.glb'}],'clip':'assets/real.json','variantOnly':True,'performances':{'A':{}}};files={'assets/room.glb','assets/person.glb','assets/real.json'}
  def count(variant,paths):return scan({'E07.S01':{'shots':[{**s,'variant':variant}]}},{s['id']:u},paths)['totals']['highStageGrants']
  self.assertEqual(count('A',files),1);self.assertEqual(count('B',files),0);self.assertEqual(count('A',files-{'assets/real.json'}),0)
 def test_only_measured_explicitly_empty_cast_with_clip_matches_retail_ticket(self):
  shot={'id':'E10.PR.HHA','kind':'stage','visibility':'both'}
  scenes={'E10.S07':{'shots':[shot]}}; files={'assets/set.glb','assets/clip.json'}
  base={'model':'assets/set.glb','cast':[],'setup':'measured','clip':'assets/clip.json'}
  def count(asset,paths=files):return scan(scenes,{shot['id']:asset},paths)['totals']['highStageGrants']
  self.assertEqual(count(base),1);self.assertEqual(count({**base,'setup':'return-printer'}),0)
  self.assertEqual(count(base,files-{'assets/clip.json'}),0);self.assertEqual(count({**base,'cast':None}),0)
 def test_dangling_dressing_does_not_count_or_imply_screening(self):
  s={'id':'E02.S01.P01','kind':'stage','visibility':'both'};u={'model':'assets/s.glb','cast':[{'model':'assets/a.glb'}],'dressing':{'model':'assets/d.glb'}};result=scan({'E02.S01':{'shots':[s]}},{s['id']:u},{'assets/s.glb','assets/a.glb'});self.assertEqual(result['totals']['highStageGrants'],0);self.assertEqual(result['newSignedReviews'],0)
if __name__=='__main__':unittest.main()
