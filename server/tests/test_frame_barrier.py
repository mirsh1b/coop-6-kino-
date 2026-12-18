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
