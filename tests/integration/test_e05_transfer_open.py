"""E05 conservation: canonical two-seat projection, real physical continuity, binary grants; not final QA."""
from pathlib import Path
import json,struct,sys,math,itertools,unittest,tempfile
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT),str(ROOT/'tools/art_units')]
from server.campaign import Campaign
from server.rules import initial_world
from e05_s04_transfer_open import emit,opening,SILL,B0,CAST
from e05_review_case import HINGE
from e04_reels import at
def glb(p):
 b=p.read_bytes();return json.loads(b[20:20+struct.unpack_from('<I',b,12)[0]])
class Opening(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.c=Campaign.from_disk(ROOT);cls.g=json.loads((ROOT/'art/units/E05.json').read_text())['shots'];cls.p,cls.s=opening()
 def test_all_previous_sources_only_get_their_unchanged_19_second_cut(self):
  for earlier in ('witness','official','duplicate'):
   for trust in (False,True):
    w=initial_world();w['flags'].update({'archive.source':earlier,'pap.trust.denis':trust,'pap.trust.vera':not trust})
    for i,role in enumerate(('denis','vera')):
     view=self.c.project('E05.S04',role,w,{},lambda x:x);shot=view['shots'][0]
     self.assertEqual((shot['id'],shot['atMs'],shot['durationMs']),('E05.S04.P0'+str(i+1),0,19000))
     self.assertEqual([x['atMs'] for x in view['shots']],[0,19000,35000]);self.assertEqual(sum(x['durationMs'] for x in view['shots']),52000)
     self.assertEqual(set(x['role'] for x in shot['visual']['cast']),set(CAST))
     self.assertTrue((ROOT/shot['visual']['clipUrl'].lstrip('/')).is_file())
 def test_both_real_windows_and_one_physical_performance(self):
  v=[self.g['E05.S04.P0'+str(n)] for n in (1,2)];a,b=[json.loads((ROOT/r['clip']).read_text()) for r in v]
  self.assertEqual(v[0]['model'],'assets/visual/e05_reading.glb');self.assertEqual(v[0]['model'],v[1]['model']);self.assertEqual(a['actors'],b['actors']);self.assertNotEqual(a['camera'],b['camera'])
  for role in ('denis','vera'):self.assertEqual(a['actors'][role]['costume'],'everyday')
  bp=b['props'].copy();note=bp.pop('transfer_versions');self.assertEqual(note,bp['transfer_card_blank']);self.assertEqual(a['props'],bp)
  for i,q in enumerate(v):
   g=glb(ROOT/q['dressing']['model']);ns={x['name'] for x in g['nodes']};self.assertEqual('transfer_versions' in ns,bool(i));self.assertNotIn('transfer_timebound',ns)
   self.assertTrue(all('uri' not in e for e in g['images']));self.assertTrue({'review_blue_case','review_blue_lid','review_trolley','transfer_tray_original','transfer_tray_extract','transfer_film'}<=ns)
   self.assertEqual(next(m for m in g['materials'] if m['name']=='clear')['alphaMode'],'BLEND')
 def test_registration_support_and_shelf_physics(self):
  self.assertEqual(tuple(self.s['review_blue_case']['transform'][0][1:4]),B0);self.assertEqual(tuple(self.s['review_blue_case']['transform'][-1][1:4]),SILL)
  for t in (0,3.8,6.35,8.55,11.0,12.3,14.4,16.45,19):
   body=at(self.s['review_blue_case']['transform'],t);lid=at(self.s['review_blue_lid']['transform'],t)
   for i in range(3):self.assertAlmostEqual(lid[i]-body[i],HINGE[i],places=5)
  self.assertEqual(self.s['transfer_board']['transform'][-1][3]+.0078,SILL[2])
  self.assertLess(self.s['transfer_board']['transform'][5][0],14.1)
 def test_actor_roots_remain_on_their_own_side_of_floor_and_result_is_reproducible(self):
  for t in [i/8 for i in range(153)]:
   vals=[at(v['root'],t) for v in self.p.values()]
   self.assertTrue(all(q[0]<4.13 for q in vals))
   for a,b in itertools.combinations(vals,2):self.assertGreater(math.hypot(a[0]-b[0],a[1]-b[1]),.34)
  with tempfile.TemporaryDirectory() as td:
   rt=Path(td);(rt/'assets/visual/clips').mkdir(parents=True)
   for sid,q in emit(rt).items():
    self.assertEqual(q,self.g[sid])
    for n in (q['clip'],q['dressing']['model']):self.assertEqual((rt/n).read_bytes(),(ROOT/n).read_bytes())
if __name__=='__main__':unittest.main()

