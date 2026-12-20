import json,pathlib,re,unittest
ROOT=pathlib.Path(__file__).resolve().parents[2]
class AuthoredLenses(unittest.TestCase):
 def test_all_sourced_cameras_match_independent_published_clips(self):
  src=json.loads((ROOT/'tools/art_units/e04_lenses.json').read_text())['tracks'];checked=set()
  for p in (ROOT/'assets/visual/clips').glob('e04_e04_s*_p*.json'):
   m=re.fullmatch(r'e04_e04_s(\d+)_p(\d+)(?:_(r[12]))?',p.stem);self.assertIsNotNone(m);k=f'E04.S{m[1]}.P{m[2]}';row=src[k];var=m[3]
   if var:row=row['variantTracks'][var.upper()]
   clip=json.loads(p.read_bytes());self.assertEqual(row['camera'],clip['camera']);ts=[r[0] for r in row['camera']];self.assertEqual(ts,sorted(ts));self.assertTrue(all(len(r)==8 for r in row['camera']));self.assertEqual(ts[0],0);self.assertEqual(ts[-1],clip['duration']);checked.add(k)
  self.assertEqual(len(checked),24)
