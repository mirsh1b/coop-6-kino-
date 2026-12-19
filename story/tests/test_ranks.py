import json,csv,unittest
from route_oracle import *
class Ranks(unittest.TestCase):
 def test_both_originals_same_rank_not_same_identity(self):
  r=json.loads((BASE/'ranks.json').read_text());self.assertEqual(r['seats'],['denis','vera'])
  with (BASE/'production/episodes.tsv').open() as f:author=list(csv.DictReader(f,delimiter='\t'))
  self.assertEqual(list(r['episodes']),[x['id'] for x in author])
  self.assertEqual([x['stage'] for x in author],[r['episodes'][x['id']]['rank'] for x in author])
  self.assertEqual([v['kit'] for v in r['episodes'].values()],['trainee']*5+['patrol']*3+['elite']*2)
 def test_every_archive_explicitly_points_to_original_wardrobe(self):
  _,s=load()
  for scene in s.values():
   for p in scene.get('shots',[]):
    if p.get('frame')=='archive':self.assertEqual(p['sourceChapter'],{'E07':'E01','E08':'E08','E09':'E08','E10':'E01'}[scene['chapter']])
    else:self.assertNotIn('sourceChapter',p)
if __name__=='__main__':unittest.main()
