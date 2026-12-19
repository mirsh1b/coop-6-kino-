import pathlib,sys,unittest
here=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(here/'tools/qa'))
from stage_contract import graph,physical,poses,seam,seconds
class StageContent(unittest.TestCase):
 def test_prop_can_find_a_descendant_morph_but_not_an_unbound_name(self):
  g={'nodes':[{'name':'door','children':[1]},{'name':'drawer','mesh':0}],'meshes':[{'extras':{'targetNames':['fold']}}]};n=graph(g);c={'props':{'door':{'morph':{'fold':[]}},'ghost':{}},'actors':{}}
  b,w=physical(c,{'full':n},{});self.assertEqual(b,[['full','propMissingOrAmbiguous','ghost',0]]);self.assertFalse(w)
 def test_held_object_needs_the_actual_bound_hand_on_each_emitted_lod(self):
  m=graph({'nodes':[{'name':'cart'}]});c={'actors':{'hero':{}},'props':{'cart':{'held':{'actor':'hero','hand':'l','weight':[[0,1]]}}}}
  b,w=physical(c,{'full':m},{'hero':{'full':(None,{'hand_l','middle_01_l'}),'lite':(None,{'hand_l'})}});self.assertIn(['lite','heldBoneMissingFromSkin','cart','hero','middle_01_l'],b);self.assertIn(['handWithoutDirectedKeys','cart','hero'],w)
 def test_world_seams_compared_at_clip_clock_not_zero(self):
  a={'clock':'scene','duration':10,'props':{'cart':{'transform':[[0,0,0,0,0,0,0,1],[10,2,0,0,0,0,0,1]]}}};s={'atMs':4000};p={'takeOffsetMs':45000};t=seconds(p,s,a,5000);self.assertEqual(t,5);pa=poses(a,t);self.assertEqual(pa['prop:cart'],(1,0,0));self.assertEqual(seam(pa,{'prop:cart':(0,0,0)}),[['prop:cart','worldJumpM',1.]])
if __name__=='__main__':unittest.main()
