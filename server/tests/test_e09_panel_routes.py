"""E09.S04 saved-route matrix and isolated normal-protocol ballot handoff.

Uses the actual HTTP server with two independent seat credentials, but a
controlled clock and protocol-v1 loading. There are no rendered/claimed
frames, audio playback, hardware or A/V acceptance in these tests.
"""
from copy import deepcopy
from pathlib import Path
import unittest
import json
from threading import Thread

from server.campaign import Campaign
from server.game import Game
from server.main import COOKIE, LANServer
from server.store import SaveStore
from server.tests.test_http import Client
from server.tests.test_e09_panel_grants import (ROOT, SCENE, SEATS, PRIVATE_INSIDE,
                                                PRIVATE_OUTSIDE, recipe)
from tools.qa.checkpoint_preflight import _prefix, prepare


class SavedPartitions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c = Campaign.from_disk(ROOT)

    def test_all_ten_reachable_station_partitions_both_editions(self):
        positions = dict(zip('ABCDE', [(5,6),(7,8),(9,10),(11,12),(13,14)]))
        choice = {'A': ('LISTEN','TWO'), 'B': ('LISTEN','CHECK'), 'C': ('LISTEN','CREW'),
                  'D': ('LISTEN','CREW'), 'E': ('HELP','CREW')}
        fingerprints = {r: set() for r in SEATS}
        for extended in (False, True):
            for inside in SEATS:
                for variant in positions:
                    with self.subTest(inside=inside, middle=variant, extended=extended):
                        r = recipe('h1' if variant in 'DE' else 'a')
                        if inside=='vera':
                            r['E09.C01'] = {'denis':'D2','vera':'V2'}
                            r['E09.C02'] = {'denis':'READ','vera':'S1'}
                        other = next(s for s in SEATS if s != inside)
                        r['E09.C03'] = dict(zip((inside,other),choice[variant]))
                        world, _, _ = _prefix(self.c,r,SCENE,extended_cut=extended)
                        self.assertEqual(world['flags']['inside'],inside)
                        before = deepcopy(world)
                        for ix,seat in enumerate(SEATS):
                            q = self.c.project(SCENE,seat,world,{},lambda p:p)
                            self.assertEqual(len(q['shots']),3)
                            self.assertEqual(q['durationMs'],52000)
                            self.assertEqual([(s['atMs'],s['durationMs']) for s in q['shots']],[(0,20000),(20000,16000),(36000,16000)])
                            expected = positions[variant][ix]
                            self.assertEqual(q['shots'][1]['id'],f'E09.S04.P{expected:02}')
                            clip_urls=set()
                            for pos, shot in enumerate(q['shots']):
                                v=shot['visual']; data=json.loads((ROOT/v['clipUrl']).read_bytes()); clip_urls.add(v['clipUrl'])
                                self.assertEqual(v['role'],seat)
                                self.assertEqual(data['duration']*1000,shot['durationMs'])
                                self.assertEqual(len(v.get('portraits',[])),int(seat==other))
                                self.assertTrue(all((point[2]>-1.23)==(seat==other) for point in data['camera']))
                                self.assertFalse(set(data['props']) & (PRIVATE_INSIDE if seat==other else PRIVATE_OUTSIDE))
                                self.assertTrue((PRIVATE_OUTSIDE if seat==other else PRIVATE_INSIDE) <= set(data['props']))
                                self.assertTrue((ROOT/v['dressing']['modelUrl']).is_file())
                                self.assertNotIn('insideVeraCut',v)
                                for portrait in v.get('portraits',[]):
                                    self.assertTrue((ROOT/portrait['photoUrl']).is_file())
                                if pos==1 and not extended:
                                    fingerprints[seat].add(v['clipUrl'])
                                    self.assertEqual(v['clipUrl'].endswith('_iv.json'),inside=='vera')
                            self.assertEqual(len(clip_urls),3)
                            self.assertTrue(all(not cue.get('missingAudio') and (ROOT/cue['url']).is_file() for cue in q['cues']))
                        self.assertEqual(world,before)
        self.assertEqual({r:len(files) for r,files in fingerprints.items()}, {'denis':10,'vera':10})

    def test_two_http_seats_exact_media_and_single_ballot_handoff_after_restore(self):
        for route in ('a','d'):
            with self.subTest(recipe=route), prepare(ROOT,SCENE,route) as checkpoint:
                start=checkpoint.game; directory=start.store.directory
                now=[6_000]
                create=lambda: Game(self.c,SaveStore(directory),ROOT/'assets',clock=lambda:now[0],wall=lambda:now[0])
                listener=LANServer(('127.0.0.1',0),ROOT,create())
                thread=Thread(target=lambda:listener.serve_forever(poll_interval=.01),daemon=True);thread.start()
                try:
                    base=f'http://127.0.0.1:{listener.server_port}'
                    def peer(r):
                        client=Client(base)
                        h={'Cookie': f'{COOKIE}={checkpoint.credential_for(r)}'}
                        return lambda path,body=None,raw=False: client.call(path,body,headers=h,raw=raw)
                    peers={r:peer(r) for r in SEATS}
                    snap={r:call('/api/state?fresh=1')[1] for r,call in peers.items()}
                    revision=snap['denis']['sceneRev']
                    for r,o in zip(SEATS,reversed(SEATS)):
                        self.assertEqual(snap[r]['self']['role'],r)
                        for v in [s['visual'] for s in snap[r]['scene']['shots']]:
                            for u in [v['clipUrl'],v['dressing']['modelUrl'],*[p['photoUrl'] for p in v.get('portraits',[])]]:
                                self.assertEqual(peers[r](u,raw=True)[0],200)
                                self.assertEqual(peers[o](u,raw=True)[0],404)
                        self.assertEqual(peers[r]('/api/action',dict(type='loaded',rev=revision))[0],200)
                    for _ in range(26):
                        now[0]+=2_000
                        snap={r:call('/api/state')[1] for r,call in peers.items()}
                    self.assertTrue(all(v['phase']=='choice' and v['elapsedMs']==52_000 for v in snap.values()))
                    self.assertTrue(all(v['scene']['id']==SCENE for v in snap.values()))
                    vote=lambda r: dict(type='choice',rev=revision,key=snap[r]['decision']['key'],option=snap[r]['decision']['options'][0]['id'])
                    first,second=(vote(r) for r in SEATS)
                    self.assertEqual(peers['denis']('/api/action',first)[0],200)
                    old=SaveStore._valid(directory/'session.json')
                    self.assertEqual(old,SaveStore._valid(directory/'session.mirror.json'))
                    self.assertEqual(old['state']['answers'], {'denis':first['option']})
                    self.assertNotIn(first['key'],old['state']['world']['history'])
                    stale=snap['denis']['scene']['shots'][0]['visual']['clipUrl']
                    # A fresh host and fresh HTTP sessions restore only their own
                    # data. The already committed first vote is never resent.
                    listener.game=create(); peers={r:peer(r) for r in SEATS}
                    self.assertEqual(peers['denis'](stale,raw=True)[0],404)
                    for r,call in peers.items():
                        current=call('/api/state?fresh=1')[1]
                        self.assertEqual(current['sceneRev'],revision)
                        self.assertEqual(current['elapsedMs'],52000)
                        self.assertEqual(current['self']['submitted'],r=='denis')
                        self.assertEqual(current['decision'] is None,r=='denis')
                        self.assertEqual(call('/api/action',dict(type='loaded',rev=revision))[0],200)
                    code,outcome=peers['vera']('/api/action',second)
                    self.assertEqual(code,200)
                    final=SaveStore._valid(directory/'session.json')
                    self.assertEqual(final,SaveStore._valid(directory/'session.mirror.json'))
                    state=final['state']; self.assertEqual(state['sceneRev'],revision+1)
                    self.assertEqual(state['scene'],outcome['scene']['id'])
                    self.assertEqual(state['world']['history'][first['key']]['answers'],
                                     {r:v['option'] for r,v in zip(SEATS,(first,second))})
                    self.assertEqual(len(state['world']['history']),len(old['state']['world']['history'])+1)
                    # Transport-level idempotency check only: no user click or
                    # replay was necessary for completing the real handoff.
                    self.assertEqual(peers['vera']('/api/action',second)[0],200)
                    self.assertEqual(SaveStore._valid(directory/'session.json'),final)
                finally:
                    listener.shutdown(); listener.server_close(); thread.join(1)


if __name__ == '__main__':
    unittest.main()
