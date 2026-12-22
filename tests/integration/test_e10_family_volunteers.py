"""Existing legal field changes wake only their own pose, leave all votes and credits unchanged."""
from collections import Counter
import json
import sys
import unittest

from server.campaign import Campaign
from server.family_call import witnessed
from server.media import MediaAccess
from tests.integration.test_e10_family_staff import ROOT,SEATS,OUTER,CANDIDATE,natural_calls,grants_for

sys.path.insert(0,str(ROOT/'story/tests'))
from test_route_pacing import route_summary

KEYS = {('denis','timur'),('denis','asya'),('denis','lida'),('vera','lida')}


class E10Volunteers(unittest.TestCase):
    def test_complete_reachable_matrix_and_targeted_grants(self):
        c = Campaign.from_disk(ROOT)
        base = Campaign.from_disk(ROOT)
        for n in OUTER:
            entries = base.visual[f'E10.S04.P{n:02}']['callTakes']
            for seat, actor in KEYS: entries.pop(f'room/field/{seat}/{actor}')
        for old in (False,True):
            seen = Counter()
            witnesses = set()
            for recipe,pair,w in natural_calls(c,extended=old):
                kin,caller,actors,status = witnessed(w)
                person = actors.get(caller)
                hit = (caller,person) in KEYS
                if hit: seen[(caller,person)] += 1
                t = MediaAccess(ROOT/'assets')
                for r in SEATS: t.begin(r,'selected-call')
                for seat in SEATS:
                    actual = c.project(CANDIDATE,seat,w,{},lambda p:p)
                    baseline = base.project(CANDIDATE,seat,w,{},lambda p:p)
                    self.assertEqual(actual['cues'],baseline['cues'])
                    self.assertEqual(sum(s['durationMs'] for s in actual['shots'] if s.get('visual')),44500)
                    if not hit:
                        self.assertEqual(actual,baseline)
                        continue
                    view, media = grants_for(c,w,seat,t)
                    self.assertEqual(len(view['shots']),3)
                    for s in (actual['shots'][0],actual['shots'][-1]):
                        n = int(s['id'][-2:])
                        x=s['visual']
                        target=f'assets/visual/clips/e10_call_room_field_{caller}_{person}_{n:02}.json'
                        self.assertEqual(x['clipUrl'],target)
                        self.assertIn(target,media)
                        self.assertNotIn('room_staff',target)
                        roles = [a['role'] for a in x['cast']]
                        self.assertIn(person,roles)
                        self.assertNotIn(caller,roles)
                        self.assertNotIn('support_'+person,roles)
                        self.assertEqual(len(set(roles)),len(roles))
                        self.assertIsNone(baseline['shots'][0].get('visual'))
                    self.assertEqual(actual['shots'][1],baseline['shots'][1])
                after = c.transition(CANDIDATE,w,{})
                self.assertEqual(after,'E10.S05')
                if hit and (recipe,pair) not in witnesses:
                    witnesses.add((recipe,pair))
                    choice = json.loads((ROOT/'story/tests/routes'/f'{recipe}.json').read_bytes())
                    before_plan = route_summary(choice,extended=old)
                    choice['E10.C03'] = dict(zip(SEATS,pair))
                    after_plan = route_summary(choice,extended=old)
                    for k in ('film_ms','projected_ms','credits_in_film_ms','primary','followups',
                              'action_with_assumed_discussion_ms','audible_guest_count','principal_screen_ms'):
                        self.assertEqual(after_plan[k],before_plan[k])
            self.assertEqual(dict(seen),dict.fromkeys(KEYS,4))

    def test_volunteers_continue_from_their_actual_prior_marks(self):
        c=Campaign.from_disk(ROOT)
        for seat,person in KEYS:
            for n,prior in ((1,5),(2,6)):
                d=c.visual[f'E10.S04.P{n:02}']['callTakes'][f'room/field/{seat}/{person}']
                old=c.visual[f'E10.S03.P{prior:02}']
                prev=json.loads((ROOT/old['clip']).read_bytes())
                next_=json.loads((ROOT/d['clip']).read_bytes())
                self.assertEqual(next_['camera'][0][1:],prev['camera'][-1][1:])
                marks=next_['actors'][person]['root']
                if person in prev['actors']:
                    self.assertEqual(marks[0][1:],prev['actors'][person]['root'][-1][1:])
                else:
                    self.assertEqual(marks[0][1:3],[3.1,4.24])
                self.assertGreater(abs(marks[0][1]-marks[-1][1]),.5)


if __name__=='__main__':
    unittest.main()
