"""Lawful option matrix for the final call, not still-image or audiovisual QA."""
from collections import Counter
import json
from itertools import product
from pathlib import Path
import tempfile
import unittest

from server.campaign import Campaign
from server.family_call import KIN, witnessed
from server.media import MediaAccess
from server.store import SaveStore
from tools.qa.checkpoint_preflight import _prefix
from tools.release.family_media import call_media

ROOT = Path(__file__).resolve().parents[2]
SEATS = ('denis', 'vera')
OUTER = {1, 2, 5, 6}
CANDIDATE = 'E10.S04'


def natural_calls(campaign, *, extended=False):
    """Expand only the visible answers for the last common scene in each recipe."""
    for file in sorted((ROOT/'story/tests/routes').glob('*.json')):
        recipe = json.loads(file.read_bytes())
        scene = 'E10.S03'
        world, index, at = _prefix(campaign, recipe, scene, extended_cut=extended)
        world['visited'].append(scene)
        possible = [[x['id'] for x in campaign.options(scene, s, world, {})['options']] for s in SEATS]
        for pair in product(*possible):
            candidate = json.loads(json.dumps(world))
            answers = dict(zip(SEATS, pair))
            nxt = campaign.transition(scene, candidate, answers)
            if nxt != CANDIDATE:
                raise AssertionError('authorized ballot left the target scene')
            candidate['history']['E10.C03'] = {
                'scene': scene, 'answers': answers, 'sceneRev': index+1, 'next': nxt,
                'actors': dict(world['actors']), 'atMs': at+campaign.scenes[scene]['durationMs'],
            }
            candidate['visited'].append(nxt)
            yield file.stem, pair, candidate


def without(key):
    """A comparison baseline changes only our candidate media table in memory."""
    before = Campaign.from_disk(ROOT)
    for n in OUTER:
        row = before.visual[f'E10.S04.P{n:02}']['callTakes']
        row.pop(key, None)
    return before


def grants_for(campaign, world, seat, tickets):
    consumed = set()

    def grant(path):
        url = tickets.issue(seat, path)
        consumed.add((path, url))
        return url

    view = campaign.project(CANDIDATE, seat, world, {}, grant)
    peer = SEATS[1-SEATS.index(seat)]
    for path, url in consumed:
        ticket = url.removeprefix('/media/')
        assert tickets.resolve(seat, ticket) == ROOT/path
        assert tickets.resolve(peer, ticket) is None
    return view, {p for p, _ in consumed}


class DutyRoom(unittest.TestCase):
    def setUp(self):
        self.c = Campaign.from_disk(ROOT)
        self.before = without('room/staff')

    def test_staff_is_visible_for_all_lawful_current_and_extended_histories(self):
        for old in (False, True):
            seen = Counter()
            for recipe, pair, w in natural_calls(self.c, extended=old):
                if w['flags']['caller'] != 'staff':
                    continue
                facts = witnessed(w)
                self.assertIsNotNone(facts)
                kin, staff, actors, status = facts
                seen[recipe] += 1
                tickets = MediaAccess(ROOT/'assets')
                for seat in SEATS:
                    tickets.begin(seat, 'family-call-visit')
                for seat, indices in zip(SEATS, ((1,3,5),(2,4,6))):
                    base = self.before.project(CANDIDATE, seat, w, {}, lambda p:p)
                    result = self.c.project(CANDIDATE, seat, w, {}, lambda p:p)
                    self.assertEqual(result['cues'], base['cues'])
                    route = [(s['atMs'],s['durationMs']) for s in result['shots']]
                    self.assertEqual(route, [(0,12000),(12000,18000),(30000,14500)])
                    for n,s in zip(indices,result['shots']):
                        self.assertEqual(s['id'],f'E10.S04.P{n:02}')
                        v=s['visual']
                        self.assertEqual(v['role'],seat)
                        self.assertEqual(v['setup'],'measured')
                        if n in OUTER:
                            self.assertEqual(v['clipUrl'],f'assets/visual/clips/e10_call_room_staff_{n:02}.json')
                            self.assertEqual(v['dressing']['modelUrl'],'assets/visual/e10_call_duty_neutral.glb')
                            roles=[x['role'] for x in v['cast']]
                            self.assertEqual(len(roles),len(set(roles)))
                            self.assertIn('major',roles)
                            for player in SEATS:
                                active=actors[player]
                                if status[active]=='healthy':self.assertIn(active,roles)
                                if status[player]!='healthy':self.assertNotIn(player,roles)
                                self.assertNotIn('support_'+active,roles)
                        else:
                            self.assertEqual(v['cast'],[])
                            self.assertEqual(v['modelUrl'],f'assets/visual/e10_family_{kin}.glb')
                    real,media=grants_for(self.c,w,seat,tickets)
                    self.assertEqual(len(real['shots']),3)
                    self.assertFalse(any(f'e10_family_{other}' in p for other in ('home',*KIN) if other!=kin for p in media))
                    for s in result['shots']:
                        n=int(s['id'][-2:])
                        if n in OUTER:
                            self.assertIn(s['visual']['clipUrl'],call_media(s['id'],self.c.visual[s['id']]))
                self.assertEqual(self.c.transition(CANDIDATE,w,{}),'E10.S05')
            self.assertEqual(dict(seen),{p.stem:4 for p in (ROOT/'story/tests/routes').glob('*.json')})

    def test_reopened_save_uses_same_grants_and_inconsistent_history_is_not_used(self):
        wanted={('a',('D3','V4')),('d',('D3','V3')),('h1',('D4','V3'))}
        found=set()
        with tempfile.TemporaryDirectory() as tmp:
            directory=Path(tmp)
            for name,pair,w in natural_calls(self.c):
                if (name,pair) not in wanted:continue
                found.add((name,pair))
                store=SaveStore(directory)
                store.load()
                self.assertEqual(store.write({'world':w,'scene':CANDIDATE},'E10'),[])
                reopened=SaveStore(directory).load()['world']
                self.assertEqual(w,reopened)
                views=[self.c.project(CANDIDATE,role,reopened,{},lambda p:p) for role in SEATS]
                self.assertEqual(views,[self.c.project(CANDIDATE,role,w,{},lambda p:p) for role in SEATS])
                older={**reopened,'history':{}}
                self.assertEqual(views,[self.c.project(CANDIDATE,role,older,{},lambda p:p) for role in SEATS])
                reopened['history']['E10.C03']['answers']['vera']='V2'
                for role in SEATS:
                    self.assertTrue(all('visual' not in s for s in self.c.project(CANDIDATE,role,reopened,{},lambda p:p)['shots']))
        self.assertEqual(found,wanted)


if __name__ == '__main__':
    unittest.main()
