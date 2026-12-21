"""Standard and extended routes are two edits of one world, not a save migration."""
import csv
import json
import unittest
from dataclasses import asdict

from route_oracle import BASE, SEATS, World, active_timeline, load, play
from test_route_pacing import route_summary


HALL = [f'E05.S{i:02}' for i in range(6, 11)]


class Editions(unittest.TestCase):
    def test_same_decisions_people_and_endings_across_all_recipes(self):
        _, scenes = load()
        recipes = sorted((BASE / 'tests' / 'routes').glob('*.json'))
        self.assertEqual(len(recipes), 17)
        endings = set()
        for path in recipes:
            with self.subTest(recipe=path.stem):
                route = json.loads(path.read_bytes())
                new, standard = play(route)
                old, extended = play(route, world=World())
                self.assertEqual(standard, [s for s in extended if s not in HALL])
                i = extended.index('E05.S05')
                self.assertEqual(extended[i + 1:i + 7], [*HALL, 'E06.S01'])
                new_flags = dict(new.flag)
                self.assertIs(new_flags.pop('edition.standard50'), True)
                self.assertEqual({**asdict(new), 'flag': new_flags}, asdict(old))
                self.assertEqual(new.choices, route)
                endings.add(new.flag['ending'])
                clocks = route_summary(route), route_summary(route, extended=True)
                for clock, screen in zip(clocks, (2400000, 2700000)):
                    self.assertEqual(clock['film_ms'], screen)
                    self.assertEqual(clock['credits_in_film_ms'], 28000)
                    self.assertEqual(clock['principal_screen_ms'], 840000)
                    self.assertEqual(clock['audible_guest_count'], 15)
                    self.assertEqual(clock['primary'], 40)
                    self.assertTrue(.70 <= clock['action_with_assumed_discussion_ms'] / clock['projected_ms'] <= .80)
                self.assertTrue(all(c['film_ms'] == 240000 for c in clocks[0]['chapters'].values()))
                offsets = []
                for sid in standard:
                    s = scenes[sid]
                    if (take := s.get('take')) and take['id'] == 'E08.T01':
                        offsets.append((take['offsetMs'], s['durationMs'], take['totalMs']))
                self.assertEqual(offsets, [(0, 45000, 135000), (45000, 45000, 135000), (90000, 45000, 135000)])
        self.assertEqual(endings, set('ABCD'))

    def test_optional_nodes_are_not_one_of_the_eighteen_anchors_or_five_chains(self):
        _, scenes = load()
        for sid in HALL:
            s = scenes[sid]
            self.assertFalse(s.get('decision') or s.get('rules') or s['edit'].get('participation'))
            done = s['outcomes']
            self.assertEqual([(x['when'], x['effects']) for x in done], [({}, {})])
            for seat in SEATS:
                self.assertEqual(active_timeline(s, World(), seat)[-1][1], 60000)
        with (BASE / 'production' / 'mechanics.tsv').open(encoding='utf-8') as f:
            mechanics = list(csv.DictReader(f, delimiter='\t'))
        with (BASE / 'production' / 'long-chains.tsv').open(encoding='utf-8') as f:
            chains = list(csv.DictReader(f, delimiter='\t'))
        self.assertEqual(len(mechanics), 18)
        self.assertEqual(len(chains), 5)
        anchors = [r['choice_or_scene_anchors'] for r in mechanics]
        anchors += [r[k] for r in chains for k in ('seed', 'echo', 'payoff')]
        self.assertFalse(any(sid in anchor for anchor in anchors for sid in HALL))
        # Both views still have their full five-part extra scene, with no silent
        # stand-ins or relabelled dialogue. Other tests check the actual audio.
        catalog = json.loads((BASE.parent / 'audio' / 'catalog.json').read_bytes())
        lines = {q['lineId'] for sid in HALL for q in scenes[sid]['cues'] if q.get('lineId')}
        self.assertEqual(len(lines), 25)
        for key in lines:
            row = catalog[key]
            self.assertGreater(row['durationMs'], 0)


if __name__ == '__main__':
    unittest.main()
