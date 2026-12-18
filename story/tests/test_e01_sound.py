import copy,csv,json,pathlib,unittest
from route_oracle import *
class E01Sound(unittest.TestCase):
    def test_decoded_track_lengths_fit_all_reachable_combinations(self):
        catalog_path=BASE.parent/'audio/catalog.json'
        if not catalog_path.exists():self.skipTest('no decoded durations available')
        catalog=json.loads(catalog_path.read_text(encoding="utf-8"));m,sc=load()
        missing=set();bad=set();tested=set()
        def visit(sid,w):
            s=sc[sid]
            if s['chapter']!='E01':return
            for seat in SEATS:
                errs,unseen=audio_overlap(s,w,seat,catalog)
                for e in errs:bad.add((sid,seat,*e))
                missing.update(unseen)
                tested.update(c.get('lineId') for c in s['cues'] if visible(c,w,seat) and 'lineId'in c)
            for pair in pairs(s['decision'],w) if 'decision'in s else [{}]:
                nextw=copy.deepcopy(w);to=advance(s,nextw,pair)
                if to:visit(to,nextw)
        visit(m['start'],World())
        self.assertEqual(bad,set())
        if missing:self.skipTest(f'{len(missing)} unmeasured lines')
        self.assertGreaterEqual(len(tested),50)
