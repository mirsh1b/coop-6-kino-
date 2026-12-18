import json,itertools,unittest
from route_oracle import *
class E04(unittest.TestCase):
    def setUp(self):
        self.x=json.loads((BASE/'episodes/E04.json').read_text(encoding="utf-8"))['scenes']
    def test_guest_free_without_timeout(self):
        self.assertFalse(any(c.get('speaker','').startswith('g0') for s in self.x.values() for c in s['cues']))
        for s in self.x.values():
            self.assertNotIn('deadline',s.get('decision',{}))
        self.assertEqual(sum(ranges_ms(v['edit']['action']) for v in self.x.values()),120000)
        self.assertEqual(sum(v['durationMs'] for v in self.x.values()),240000)
    def test_correction_changes_performed_action(self):
        for d,v in itertools.product((1,2),repeat=2):
            w=World();advance(self.x['E04.S02'],w,dict(denis=f'D{d}',vera=f'V{v}'))
            self.assertIs(w.flag['timur.heard'],min(d,v)==1)
            for seat in SEATS:
                clips=active_timeline(self.x['E04.S03'],w,seat)
                self.assertEqual(clips[0][0],0)
    def test_turning_down_assignment_is_not_confession(self):
        for role in ('V1','V2','V3','V4'):
            w=World();advance(self.x['E04.S03'],w,dict(denis='D2',vera=role))
            got={c.get('lineId') for c in self.x['E04.S04']['cues'] if visible(c,w,'denis')}
            self.assertEqual(bool(got & {'E04.L028','E04.L029','E04.L030','E04.L031'}),role=='V3')
            self.assertEqual(w.flag['elder.with'],'asya')
            self.assertNotIn('lie',[e['kind'] for e in w.events.values()])
