"""The shared stop board continues across the cut, not any other seat's enclosure or clue."""
import json, struct, sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT),str(ROOT/'story/tests')]
from test_e06_quay_route import route_to
from server.campaign import Campaign
from server.media import MediaAccess
def doc(p):return json.loads(Path(p).read_bytes())
class PublicStopBoard(unittest.TestCase):
 def test_both_issued_reels_and_both_conditions_match_previous_public_object(self):
  c=Campaign.from_disk(ROOT);m=MediaAccess(ROOT/'assets');s='E04.S03'
  for recipe,branch in [('a','R1'),('c','R2')]:
   w,_=route_to(c,s,recipe)
   for seat,other,i in [('denis','vera',0),('vera','denis',1)]:
    m.begin(seat,(s,recipe,seat))
    shot=next(q for q in c.project(s,seat,w,{},lambda p:m.issue(seat,p),lambda p:m.cache_key(seat,p))['shots'] if q['atMs']==0)
    expected=7+i if branch=='R1' else 9+i
    self.assertEqual(shot['id'],f'E04.S03.P{expected:02}');key=shot['visual']['clipUrl'].split('/')[-1]
    path=m.resolve(seat,key);self.assertIsNone(m.resolve(other,key))
    previous=doc(ROOT/'assets/visual/clips'/f'e04_e04_s02_p{7+i:02}.json')
    now=doc(path);self.assertEqual(now['duration'],16)
    old=previous['props']['e04_sign']['transform'][-1][1:]
    self.assertEqual(set(now['props']['e04_sign']),{'transform'})
    self.assertEqual(now['props']['e04_sign']['transform'],[[0,*old],[16,*old]])
    self.assertNotIn('dressing',shot['visual']) # private ground tile from preceding scene stays behind
    self.assertEqual(set(now['props']),{'e04_sign','e04_letter','e04_letter_sleeve',
     'e04_van','e04_pencil','e04_case_lid','e04_older_phone'})
 def test_board_has_only_its_public_label(self):
  glb=(ROOT/'assets/visual/e04_road.glb').read_bytes();j=json.loads(glb[20:20+struct.unpack_from('<I',glb,12)[0]])
  n=next(n for n in j['nodes'] if n.get('name')=='e04_sign')
  self.assertTrue(n['extras']['stageGrantOnly'])
  self.assertEqual([j['nodes'][i]['name'] for i in n.get('children',[])],['readable_way'])
  self.assertNotIn('children',j['nodes'][n['children'][0]])
if __name__=='__main__':unittest.main()
