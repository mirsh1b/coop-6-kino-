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

    def test_match_continuations_join_common_camera_through_real_clip_poses(self):
        from pathlib import Path
        root=BASE.parent/'assets/visual/clips'; opening=self.x['E04.S01'];s=self.x['E04.S02']
        shots={x['id']:x for x in s['shots']}
        for d,v in itertools.product(('D1','D2'),('V1','V2')):
            w=World();self.assertEqual(advance(opening,w,dict(denis=d,vera=v)),s['id'])
            matched=(d,v)==('D1','V1');self.assertIs(w.flag['stop.match'],matched)
            for i,role in enumerate(SEATS):
                clips=active_timeline(s,w,role)
                want=(1+i if matched else 3+i,5+i if matched else 9+i,7+i)
                self.assertEqual([(a,z) for a,z,_ in clips],[(0,20000),(20000,36000),(36000,53000)])
                self.assertEqual([x[2] for x in clips],[s['id']+f'.P{n:02}' for n in want])
                actual=[]
                for start,end,ident in clips:
                    var=shots[ident].get('variant');postfix='_'+var.lower() if var else ''
                    p=root/('e04_'+ident.lower().replace('.','_')+postfix+'.json')
                    reel=json.loads(p.read_bytes())
                    self.assertEqual(reel['duration']*1000,end-start)
                    actual.append(reel)
                # Compare the real published movement at the 20s split and 36s join.
                # Root directions are included: no cut may silently twist either person.
                for subject in ('older','vera'):
                    for before,after in zip(actual,actual[1:]):
                        self.assertEqual(before['actors'][subject]['root'][-1][1:],after['actors'][subject]['root'][0][1:],(d,v,role,subject))
                self.assertIs('e04_pharmacy_door' in actual[1]['props'],not matched)
                self.assertIs('asya' in actual[1]['actors'],not matched)
