import json,itertools,unittest
from route_oracle import *
class E05(unittest.TestCase):
    def setUp(self):
        self.x=json.loads((BASE/'episodes/E05.json').read_text(encoding="utf-8"))['scenes']
    def test_nine_covers_have_individual_responses_and_three_tones(self):
        tones={}; lines=set()
        for d,v in itertools.product((1,2,3),repeat=2):
            w=World();advance(self.x['E05.S01'],w,dict(denis=f'D{d}',vera=f'V{v}'))
            self.assertEqual(w.flag['cover.pair'],f'{d}{v}')
            tones.setdefault(w.flag['cover.tone'],0);tones[w.flag['cover.tone']]+=1
            q=[x for x in self.x['E05.S02']['cues'] if x.get('speaker')=='archivist' and x['atMs']==13000 and visible(x,w,'vera')]
            self.assertEqual(len(q),1);lines.add(q[0]['lineId'])
            for seat in SEATS:active_timeline(self.x['E05.S02'],w,seat)
        self.assertEqual(len(lines),9);self.assertEqual(tones,dict(clean=3,improv=3,suspect=3))
    def test_exposure_is_recoverable_without_false_promise_rewrite(self):
        s=self.x['E05.S02'];w=World(flag={'cover.tone':'suspect','pap.release':False,'pap.promise':'eight'})
        advance(s,w,dict(denis='D2',vera='V2'));self.assertEqual(w.flag['archive.source'],'witness')
        advance(self.x['E05.S04'],w,dict(denis='D3',vera='V1'));self.assertIs(w.flag['pap.release'],False)
        self.assertIs(w.flag['pap.kept'],False);self.assertIs(w.flag['tape.shared'],True)
        for seat in SEATS:active_timeline(self.x['E05.S05'],w,seat)
    def test_distinct_individual_answers_never_leave_the_owner(self):
        w=World(flag={'archive.source':'official'})
        s=self.x['E05.S03'];advance(s,w,dict(denis='D2',vera='V1'))
        self.assertIs(w.flag['pap.trust.denis'],False);self.assertIs(w.flag['pap.trust.vera'],True)
        w.actor['denis']='lida'
        self.assertFalse(any(c.get('lineId')=='E05.L034' and visible(c,w,'denis') for c in self.x['E05.S04']['cues']))
    def test_all_authored_material_including_extended_cut(self):
        self.assertEqual(sum(ranges_ms(v['edit']['action']) for v in self.x.values()),420000)
        self.assertEqual(sum(ranges_ms(v['edit']['participation'].get('g02',[])) for v in self.x.values()),180000)
        self.assertEqual(sum(v['durationMs'] for v in self.x.values()),540000)
