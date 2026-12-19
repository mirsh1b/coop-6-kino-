import os,json,pathlib,unittest
from route_oracle import *
class E02Sound(unittest.TestCase):
    def test_longest_per_perspective_takes_fit(self):
        path=pathlib.Path(os.environ.get('PATROL_E02_QA_CATALOG',str(BASE.parent/'audio/catalog.json')))
        if not path.exists():self.skipTest('no timing manifest')
        cat=json.loads(path.read_text(encoding="utf-8"));m,sc=load()
        if 'E02.L048' not in cat:self.skipTest('second batch has not finished rendering')
        errs=set()
        def visit(sid,w):
            s=sc[sid]
            if s['chapter']!='E02':return
            for seat in SEATS:
                bad,missing=audio_overlap(s,w,seat,cat);self.assertEqual(missing,set())
                for e in bad:errs.add((sid,seat,*e))
            for ans in pairs(s['decision'],w) if 'decision'in s else [{}]:
                nextw=copy.deepcopy(w);to=advance(s,nextw,ans)
                if to:visit(to,nextw)
        visit('E02.S01',World());self.assertEqual(errs,set())
