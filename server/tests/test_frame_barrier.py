import json
import tempfile
import unittest
from pathlib import Path

from server.campaign import Campaign
from server.game import Game
from server.store import SaveStore

ROOT=Path(__file__).resolve().parents[2]


class PresentationBarrier(unittest.TestCase):
    def setUp(self):
        self.dir=tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        c=Campaign(json.loads((ROOT/"shared/example.json").read_text()))
        self.now=100
        self.g=Game(c,SaveStore(Path(self.dir.name)),Path(self.dir.name),lambda:self.now,lambda:self.now)
        self.tokens=[self.g.join({"protocol":1,"role":r,"nick":r})[0] for r in ("denis","vera")]
        for token in self.tokens:self.g.action(token,{"type":"ready","value":True})
        self.rev=self.g.s["sceneRev"]
        for token in self.tokens:self.g.action(token,{"type":"loaded","rev":self.rev})
        for token in self.tokens:self.g.state(token,frame=(self.rev,0))
    def advance(self,step=500,n=6):
        for i in range(n):
            self.now+=step
            for token in self.tokens:self.g.state(token)
    def test_end_waits_for_each_actual_frame(self):
        a,b=self.tokens
        self.advance()
        self.assertTrue(self.g.state(a)["endBarrier"])
        self.assertEqual(self.g.state(a,frame=(self.rev,2995))["phase"],"playing")
        self.assertEqual(self.g.state(b,frame=(self.rev-1,2998))["phase"],"playing")
        self.assertEqual(self.g.state(b,frame=(self.rev,301))["phase"],"playing")
        self.assertEqual(self.g.state(b,frame=(self.rev,2952))["phase"],"choice")
        self.assertFalse(self.g.state(b)["endBarrier"])
    def test_untouched_controls_and_impossible_future_stamp_do_not_advance(self):
        for token in self.tokens:self.g.state(token,frame=(self.rev,999999999))
        self.assertEqual(self.g.s["display"]["confirmed"],{"denis":0,"vera":0})
        self.assertEqual(self.g.s["phase"],"playing")
    def test_loss_at_cut_does_not_transition_during_absence(self):
        a,b=self.tokens
        self.advance(n=3)
        self.now+=6000
        z=self.g.state(a,frame=(self.rev,3000))
        self.assertEqual(z["phase"],"playing")
        self.assertIn("connection",z["pauseReasons"])
        self.assertEqual(self.g.s["world"]["history"],{})
        self.g.state(b,fresh=True)
        for token in self.tokens:self.g.action(token,{"type":"loaded","rev":self.rev})
        self.g.state(a,frame=(self.rev,2999)); self.g.state(b,frame=(self.rev,2999))
        self.assertEqual(self.g.s["phase"],"choice")

    def test_stationary_barrier_does_not_repeat_disk_writes(self):
        a,b = self.tokens
        self.advance(step=500,n=9)
        self.assertTrue(self.g.state(a)["endBarrier"])
        persisted = self.g.store.generation
        self.advance(step=500,n=24)
        self.assertEqual(self.g.store.generation, persisted)  # unchanged healthy heartbeats
        self.g.state(a,frame=(self.rev,2998))
        self.advance(step=500,n=15)
        self.assertEqual(self.g.store.generation, persisted + 1)
        self.assertEqual(self.g.store.load()["display"]["confirmed"]["denis"], 2998)
        self.assertEqual(self.g.state(b)["phase"], "playing")
        self.assertEqual(self.g.state(b,frame=(self.rev,3000))["phase"], "choice")

    def test_native_24s_report_lagging_167ms_then_submitted_tail(self):
        a,b=self.tokens;self.g.c.scenes[self.g.s["scene"]]["durationMs"]=24000
        for pos in range(1000,24000,1000):
            self.now+=1000
            for token in self.tokens:self.g.state(token,frame=(self.rev,pos),supports_recovery=True)
        self.now+=833
        self.g.state(a,frame=(self.rev,24000),supports_recovery=True)
        self.g.state(b,frame=(self.rev,23833),supports_recovery=True)
        self.now+=167
        for _ in range(170):
            self.now+=1000
            self.g.state(a,frame=(self.rev,24000),supports_recovery=True)
            second=self.g.state(b,frame=(self.rev,23833),supports_recovery=True)
        self.assertEqual(second["elapsedMs"],24000)
        self.assertEqual(second["phase"],"playing");self.assertTrue(second["endBarrier"])
        self.assertEqual(second["pauseReasons"],[])
        self.assertEqual(self.g.s["display"]["confirmed"],{"denis":24000,"vera":23833})
        final=self.g.state(b,frame=(self.rev,24000),supports_recovery=True)
        self.assertEqual(final["phase"],"choice")
        self.assertFalse(final["endBarrier"])
