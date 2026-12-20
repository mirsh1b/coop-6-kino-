"""Only harmless pre-mutation timing races retain both existing authorized
views. A real story transition or possibly mutating rollback revokes them."""
import copy, tempfile, json, unittest
from pathlib import Path
from unittest.mock import patch
from server.campaign import Campaign
from server.game import Game, Reject
from server.store import SaveStore, SaveError
ROOT = Path(__file__).resolve().parents[2]

class PairGrantLifetime(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.p = Path(self.tmp.name)
        self.now = 15000
        story = json.loads((ROOT / 'shared/example.json').read_text())
        first = story['scenes'][story['start']]
        self.sid = first['id']
        first['decision']['key'] = self.key = 'E09.C01'
        dest = self.p / 'visual'
        dest.mkdir()
        (dest / 'private_l.glb').write_bytes(b'role-L')
        (dest / 'private_r.glb').write_bytes(b'role-R')
        art = {'schema': 1, 'shots': {shot['id']: {'model': 'assets/visual/private_' + letter + '.glb', 'set': 'room'} for shot, letter in zip(first['shots'], 'lr')}}
        # Play both authored decisions to reach a real, permitted reassignment.
        second = copy.deepcopy(first)
        second.update(id='TEST.S02', chapter='E09')
        second['decision']['key'] = 'E09.C02'
        first['outcomes'][1]['next'] = second['id']
        story['scenes'][second['id']] = second
        second['outcomes'][0]['effects'] = {'status': {'vera': 'dead'}}
        last = story['scenes']['TEST.END']
        last['shots'] = []
        for role, actor in (('denis', 'denis'), ('vera', 'vera'), ('vera', 'timur')):
            shot = {'id': 'TEST.END.' + actor, 'visibility': role, 'ownerCharacter': actor, 'atMs': 0, 'durationMs': 1000, 'kind': 'stage'}
            last['shots'].append(shot)
            name = 'private_' + actor + '.glb'
            (dest / name).write_bytes(actor.encode())
            art['shots'][shot['id']] = {'model': 'assets/visual/' + name, 'set': 'room'}
        self.g = Game(Campaign(story, visual=art), SaveStore(self.p / 'save'), self.p, lambda: self.now, lambda: 900000 + self.now)
        self.seats = ('denis', 'vera')
        self.tk = {r: self.g.join({'role': r, 'nick': r, 'protocol': 1})[0] for r in self.seats}
        for r in self.seats:
            self.act(r, 'ready', value=True)
        self.rev = self.g.s['sceneRev']

    def act(self, r, typ, **kwargs):
        return self.g.action(self.tk[r], dict(type=typ, **kwargs))

    def state(self, r):
        return self.g.state(self.tk[r])

    def views(self):
        out = {}
        for r in self.seats:
            s = self.state(r)
            out[r] = (s['sceneTag'], s['scene']['shots'][0]['visual']['modelUrl'].split('/')[-1])
            self.assertIsNotNone(self.g.media.resolve(r, out[r][1]))
            self.assertIsNone(self.g.media.resolve(self.seats[1 - self.seats.index(r)], out[r][1]))
        return out

    def offer(self):
        for r in self.seats:
            self.act(r, 'loaded', rev=self.rev, startReady=True)
        return self.state('denis')['startPlan']['id']

    def test_genuine_offer_expiry_reuses_unchanged_views_not_the_old_offer(self):
        ident = self.offer()
        old = self.views()
        self.now += self.g.OFFLINE_MS + 5
        self.state('denis')
        with self.assertRaises(Reject) as e:
            self.act('denis', 'arm', id=ident, rev=self.rev)
        self.assertEqual(e.exception.code, 'stale_start')
        self.assertEqual(self.views(), old)
        self.assertFalse(self.g.startup.armed)
        self.assertEqual(self.g.s['sceneRev'], self.rev)
        self.assertEqual(self.g.s['elapsedMs'], 0)

    def choice(self):
        for r in self.seats:
            self.act(r, 'loaded', rev=self.rev)
        for _ in range(13):
            self.now += 250
            for r in self.seats:
                self.state(r)
        self.assertEqual(self.g.s['phase'], 'choice')

    def test_vote_crossing_partner_disconnect_and_real_transition(self):
        self.choice()
        old = self.views()
        self.now += self.g.OFFLINE_MS + 5
        with self.assertRaises(Reject) as e:
            self.act('denis', 'choice', rev=self.rev, key=self.key, option='a')
        self.assertEqual(e.exception.code, 'paused')
        self.assertFalse(self.g.s['answers'])
        self.assertEqual(self.views(), old)
        for r in self.seats:
            self.act(r, 'loaded', rev=self.rev)
        for r in self.seats:
            self.act(r, 'choice', rev=self.rev, key=self.key, option='a')
        self.assertTrue(self.g.s['world']['flags']['testMatched'])
        self.assertNotEqual(self.g.s['sceneRev'], self.rev)
        for r in self.seats:
            self.assertIsNone(self.g.media.resolve(r, old[r][1]))

    def test_post_mutation_durability_rollback_revokes_and_reauthorizes(self):
        self.choice()
        old = self.views()
        self.act('denis', 'choice', rev=self.rev, key=self.key, option='a')
        with patch.object(self.g.store, 'write', side_effect=SaveError('injected temporary filesystem failure')):
            with self.assertRaises(SaveError):
                self.act('vera', 'choice', rev=self.rev, key=self.key, option='a')
        self.assertEqual(self.g.s['sceneRev'], self.rev)
        self.assertFalse(self.g.s['world']['history'])
        self.assertNotIn('vera', self.g.s['answers'])
        for r in self.seats:
            self.assertIsNone(self.g.media.resolve(r, old[r][1]))
        current = self.views()
        for r in self.seats:
            self.assertNotEqual(old[r][0], current[r][0])
            self.assertNotEqual(old[r][1], current[r][1])

    def test_real_role_reassignment_revokes_previous_cut_for_both_seats(self):
        self.choice()
        for r in self.seats:
            self.act(r, 'choice', rev=self.rev, key=self.key, option='b')
        self.rev = self.g.s['sceneRev']
        self.assertEqual(self.g.s['scene'], 'TEST.S02')
        self.choice()
        old = self.views()
        for r in self.seats:
            self.act(r, 'choice', rev=self.rev, key='E09.C02', option='a')
        self.assertNotEqual(self.g.s['sceneRev'], self.rev)
        self.assertEqual(self.state('vera')['self']['character'], 'timur')
        new = self.views()
        for r in self.seats:
            self.assertIsNone(self.g.media_path(self.tk[r], old[r][1]))
            self.assertNotEqual(old[r][0], new[r][0])
            self.assertEqual(self.g.media_path(self.tk[r], new[r][1]).read_bytes(), ('timur' if r == 'vera' else 'denis').encode())
        self.assertEqual([x['id'] for x in self.state('vera')['scene']['shots']], ['TEST.END.timur'])
