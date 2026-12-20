import json,sys,struct,unittest,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT),str(ROOT/'tools/art_support')]
from e05_ledger_end import produce,score,CASES
from e05_ledger_relay import score as aisle,DEST,KIND
class S02Returned(unittest.TestCase):
 def test_both_actors_and_furniture_continue_from_previous_cut_on_every_saved_ending(self):
  before,prev=aisle()
  for tone in CASES:
   a,p=score(tone)
   for r in a:
    self.assertEqual(a[r]['root'][0][1:],before[r]['root'][-1][1:]);self.assertEqual(a[r]['neck'][0][1:],before[r]['neck'][-1][1:])
    for s in ['l','r']:self.assertEqual(a[r]['feet'][s][0][1:],before[r]['feet'][s][-1][1:])
    for s,h in a[r]['hands'].items():
     if s in before[r]['hands']:
      for k in ['keys','grip']:self.assertEqual(h[k][0][1:],before[r]['hands'][s][k][-1][1:])
   self.assertEqual('end_returned' in p,tone!='neutral');self.assertEqual(p['end_lamp']['visible'][-2],[9.88,0])
   self.assertAlmostEqual(p['end_power']['transform'][-1][3],-.0025)
   b=(ROOT/f'assets/visual/e05_ledger_end_{tone}.glb').read_bytes();j=json.loads(b[20:20+struct.unpack_from('<I',b,12)[0]]);nodes={n['name']:n for n in j['nodes']}
   self.assertEqual('end_returned' in nodes,tone!='neutral');self.assertTrue({'end_stamper','end_power','end_lamp',*KIND}<=nodes.keys())
   for i,key in enumerate(KIND):
    x,y,z=DEST[i];self.assertTrue(all(abs(v-w)<.00001 for v,w in zip(nodes[key]['translation'],(x,z,-y))));self.assertEqual(p[key]['transform'][0][1:4],[0,0,0])
 def test_separate_grounded_histories_without_editing_game_decision(self):
  rr,files=produce();unit=json.loads((ROOT/'art/units/E05.json').read_text())['shots'];self.assertTrue(all(unit[k]==v for k,v in rr.items()))
  for f,c in files.items():self.assertEqual(c,json.loads((ROOT/f).read_bytes()))
  for tone in CASES:
   x,y=[files[f'assets/visual/clips/e05_ledger_end_{tone}_{n}.json'] for n in [21,22]]
   self.assertEqual(x['duration'],15);self.assertEqual(x['clock'],'shot');self.assertNotEqual(x['camera'],y['camera']);self.assertEqual(x['actors'],y['actors']);self.assertEqual(x['props'],y['props'])
   if tone!='neutral':
    pts=x['props']['end_returned']['transform'];self.assertEqual(pts[0][1:4],[0,0,0]);self.assertEqual(pts[-1][3],0)
  s=json.loads((ROOT/'story/episodes/E05.json').read_text())['scenes']['E05.S02'];self.assertEqual(s['durationMs'],56000);self.assertEqual(s['decision']['key'],'E05.C02')
if __name__=='__main__':unittest.main()
