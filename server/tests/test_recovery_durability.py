"""Normal players' existing signed-in polling / on-disk recovery checkpoint.

The partial 1334..2718 range is modelled on qa/MIX_RECOVERY_HORIZON.json. The
timestamps below are scheduled inputs, NOT recorded frames or a Windows run.
No media receipt is fabricated by the host, and no secret becomes public.
"""
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.parse import urlencode

from server.campaign import Campaign
from server.game import Game
from server.main import LANServer
from server.store import SaveStore
from server.tests.native_saved_state import pair_result
from server.tests.test_http import Client

ROOT=Path(__file__).resolve().parents[2]


class ResumeDurability(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.data=Path(temp.name);self.campaign=Campaign.from_disk(ROOT);self.now=15000
        self.host=LANServer(('127.0.0.1',0),ROOT,self.new_game())
        thread=threading.Thread(target=self.host.serve_forever,kwargs={'poll_interval':.01},daemon=True)
        thread.start()
        self.addCleanup(lambda:(self.host.shutdown(),self.host.server_close(),thread.join(1)))
        self.peers={r:Client('http://127.0.0.1:'+str(self.host.server_port)) for r in ('denis','vera')}
        for r,p in self.peers.items():
            p.post('/api/join',role=r,nick='QA '+r,protocol=1)
            p.post('/api/action',type='ready',value=True)
        self.rev=self.peers['denis'].call('/api/state')[1]['sceneRev']
        for p in self.peers.values():state=p.post('/api/action',type='loaded',rev=self.rev,startReady=True)
        for p in self.peers.values():go=p.post('/api/action',type='arm',rev=self.rev,id=state['startPlan']['id'])
        self.now=go['startPlan']['atServerMs']
        self.tags={r:p.call('/api/state')[1]['sceneTag'] for r,p in self.peers.items()}
        for r in self.peers:self.poll(r,0)
        for delta,ack in [(750,750),(584,1334),(550,1334),(834,1334)]:
            self.now+=delta
            self.poll('denis',self.now-go['startPlan']['atServerMs'])
            self.poll('vera',ack)
        hold=self.peers['vera'].post('/api/action',type='hold',reason='drift',rev=self.rev,value=True)
        self.assertEqual(self.window(hold),(1334,2718))

    def new_game(self):
        return Game(self.campaign,SaveStore(self.data),ROOT/'assets',lambda:self.now,lambda:self.now)

    def poll(self,r,pos=None,**extra):
        q=dict(recover=1,seen=self.tags[r])
        if pos is not None:q.update(rev=self.rev,playedMs=pos,ackTag=self.tags[r])
        q.update(extra)
        code,st=self.peers[r].call('/api/state?'+urlencode(q));self.assertEqual(code,200)
        return st

    def window(self,st):
        rc=st['self']['recovery']
        return None if rc is None else (rc['fromMs'],rc['toMs'])

    def disk(self):
        pair=pair_result(self.data);self.assertEqual((pair['validCopies'],pair['sameSnapshot']),(2,True))
        return pair['snapshots'][0]

    def test_partial_real_scope_receipt_survives_host_restore_at_its_frozen_cursor(self):
        before=self.disk();self.assertEqual(before['confirmed'],{'denis':2718,'vera':1334})
        # The healthy peer keeps its frame and keeps polling. 1.3 s + 0.9 s actual
        # presentation are separated by a long stall: no host movie time may run.
        for pos in (1570,1860,2110,2110,2110,2110,2110):
            self.now+=800
            self.assertIsNone(self.poll('denis',2718)['self']['recovery'])
            s=self.poll('vera',pos);self.assertEqual((s['phase'],s['elapsedMs']),('playing',2718))
        saved=self.disk()
        self.assertEqual(saved['confirmed'],{'denis':2718,'vera':2110})
        self.assertGreater(saved['generation'],before['generation'])
        gen=saved['generation']
        # Repeated identical receipts and requests in the wrong projection are not
        # grounds for another synchronous dual save, even across many flush periods.
        for _ in range(15):
            self.now+=800;self.poll('denis',2718);self.poll('vera',2718,ackTag=self.tags['denis']);self.poll('vera',2110)
        self.assertEqual(self.disk()['generation'],gen)
        self.host.game=self.new_game()
        old=self.tags.copy()
        for r in self.peers:self.tags[r]=self.poll(r,fresh=1)['sceneTag']
        self.assertNotEqual(old['vera'],self.tags['vera'])
        for p in self.peers.values():p.post('/api/action',type='loaded',rev=self.rev)
        self.assertEqual(self.window(self.poll('vera',2718,ackTag=old['vera'])),(2110,2718))
        self.assertIsNone(self.window(self.poll('denis',2718)))
        self.assertFalse(self.poll('vera',2718)['paused'])
        self.now+=200
        self.assertEqual(self.poll('denis',2918)['elapsedMs'],2918)
        self.assertFalse(self.disk()['firstDecisionResolved'])

    def test_duplicate_and_old_scope_alone_never_create_a_durable_advance(self):
        initial=self.disk()
        for _ in range(12):
            self.now+=800;self.poll('denis',2718);self.poll('vera',1334)
            self.poll('vera',2600,ackTag='discarded-old-view')
        after=self.disk()
        self.assertEqual(after['generation'],initial['generation'])
        self.assertEqual(after['confirmed'],initial['confirmed'])
        self.assertTrue(self.poll('vera',1334)['paused'])
