"""E09.S04 occupied-station grants, not visual/pair acceptance."""
from copy import deepcopy
import json
from pathlib import Path
import unittest

from server.campaign import Campaign
from tools.qa.checkpoint_preflight import _prefix

ROOT = Path(__file__).resolve().parents[2]
SCENE = 'E09.S04'
SEATS = ('denis', 'vera')
PRIVATE_INSIDE = {'p09_inner_device', 'p09_inner_ack', 'p09_inside_book'}
PRIVATE_OUTSIDE = {'print_source_mount', 'p09_outside_sheet', 'p09_timestamp_card'}


def recipe(name):
    return json.loads((ROOT / f'story/tests/routes/{name}.json').read_bytes())


def load(p):
    return json.loads((ROOT / p).read_bytes())


class StationGrants(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.campaign = Campaign.from_disk(ROOT)

    def station(self, visual, seat, outside):
        self.assertEqual(visual['role'], seat)
        suffix = 'v' if outside else 'd'
        self.assertTrue(visual['dressing']['modelUrl'].endswith(f'e09_glass_relief_{suffix}.glb'))
        self.assertEqual(len(visual.get('portraits', [])), int(outside))
        self.assertNotIn('insideVeraCut', visual)
        motion = load(visual['clipUrl'])
        self.assertEqual(set(motion['props']) & (PRIVATE_INSIDE if outside else PRIVATE_OUTSIDE), set())
        self.assertTrue((PRIVATE_OUTSIDE if outside else PRIVATE_INSIDE) <= set(motion['props']))
        cast = {a['role']: a for a in visual['cast']}
        for r, model in zip(SEATS, ('actor01.glb', 'actor02.glb')):
            if r in cast:
                self.assertTrue(cast[r]['modelUrl'].endswith(model))
        return motion

    def test_inverted_entry_and_exit_keep_exact_occupant_and_only_their_document(self):
        reversed_world, _, _ = _prefix(self.campaign, recipe('d'), SCENE)
        self.assertEqual(reversed_world['flags']['inside'], 'vera')
        for seat, wanted, outside in zip(SEATS, ('03', '04'), (True, False)):
            q = self.campaign.project(SCENE, seat, reversed_world, {}, lambda p: p)
            opening, _, end = q['shots']
            prev = self.campaign.project('E09.S03', seat, reversed_world, {}, lambda p: p)['shots'][-1]
            for s, n in ((opening, wanted), (end, str(14 + int(wanted)))):
                self.assertEqual((s['id'][-2:], s['variant']), (n, 'IV'))
                clip = self.station(s['visual'], seat, outside)
                self.assertEqual(clip['duration'] * 1000, s['durationMs'])
                self.assertTrue(all((point[2] > -1.23) == outside for point in clip['camera']))
                if s is opening:
                    before = load(prev['visual']['clipUrl'])
                    self.assertEqual(clip['camera'][0][1:], before['camera'][-1][1:])
                    for who in SEATS:
                        self.assertEqual(clip['actors'][who]['root'][0][1:], before['actors'][who]['root'][-1][1:])

    def test_reversed_injured_seat_never_adds_a_field_body(self):
        w, _, _ = _prefix(self.campaign, recipe('d'), SCENE)
        injured = deepcopy(w)
        injured['status']['denis'] = 'wounded'
        for seat in SEATS:
            scene = self.campaign.project(SCENE, seat, injured, {}, lambda p: p)
            for q in (scene['shots'][0], scene['shots'][-1]):
                self.assertNotIn('denis', {a['role'] for a in q['visual']['cast']})
                self.assertIn('vera', {a['role'] for a in q['visual']['cast']})


if __name__ == '__main__':
    unittest.main()
