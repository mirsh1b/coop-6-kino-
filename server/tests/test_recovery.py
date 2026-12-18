import json
import tempfile
import unittest
from pathlib import Path
from server.campaign import Campaign
from server.game import Game
from server.store import SaveStore

ROOT=Path(__file__).resolve().parents[2]


class PresentationRecovery(unittest.TestCase):
    def setUp(self):
        self.dir=tempfile.TemporaryDirectory();self.addCleanup(self.dir.cleanup)
        f=json.loads((ROOT/"shared/example.json").read_text())
        f["scenes"][f["start"]]["durationMs"]=15000
        self.c=Campaign(f);self.now=1000;self.g=self.make()
        self.a,self.b=[self.g.join({"protocol":1,"role":r,"nick":r})[0] for r in ("denis","vera")]
        for token in (self.a,self.b):self.g.action(token,{"type":"ready","value":True})
        self.rev=self.g.s["sceneRev"]
        for token in (self.a,self.b):self.loaded(token)
        for token in (self.a,self.b):self.see(token,0)
    def make(self):
        return Game(self.c,SaveStore(Path(self.dir.name)),Path(self.dir.name),lambda:self.now,lambda:self.now)
    def loaded(self,t):
        return self.g.action(t,{"type":"loaded","rev":self.rev})
    def see(self,t,at):
        return self.g.state(t,frame=(self.rev,at),supports_recovery=True)
    def drop_one(self):
        self.now+=500
        self.see(self.a,500);self.see(self.b,500)
        for i in range(7):
            self.now+=400;self.see(self.a,min(2900,900+400*i))
        healthy=self.g.state(self.a)
        self.assertIn("connection",healthy["pauseReasons"])
        self.assertIsNone(healthy["self"]["recovery"])
        self.assertNotIn("recovery",healthy["partner"])
        before=self.g.state(self.b,True)
        self.assertEqual((before["self"]["recovery"]["fromMs"],before["self"]["recovery"]["toMs"]),(500,2900))
        self.assertFalse(before["self"]["recovery"]["ready"])
        return self.loaded(self.b)
    def test_only_dropped_seat_catches_up_at_common_frozen_cursor(self):
        snap=self.drop_one()
        self.assertTrue(snap["self"]["recovery"]["ready"])
        frozen=snap["elapsedMs"]
        self.now+=400
        at=self.see(self.b,1800)
        self.assertEqual(at["elapsedMs"],frozen)
        self.assertIn("recovery",self.g.state(self.a)["pauseReasons"])
        self.assertFalse(self.see(self.b,frozen)["paused"])
        self.now+=250
        self.assertEqual(self.g.state(self.a)["elapsedMs"],frozen+250)
        self.assertEqual(self.g.s["world"]["history"],{})
    def test_user_pause_has_priority_over_recovery(self):
        z=self.drop_one()
        self.g.action(self.a,{"type":"pause","value":True})
        self.assertFalse(self.g.state(self.b)["self"]["recovery"]["ready"])
        self.assertIn("recovery",self.see(self.b,z["elapsedMs"])["pauseReasons"])
        self.g.action(self.a,{"type":"pause","value":False})
        self.assertIsNone(self.see(self.b,z["elapsedMs"])["self"]["recovery"])
    def test_drift_hold_resumes_same_actor_after_process_restore(self):
        self.now+=800
        self.see(self.a,800);self.see(self.b,250)
        self.g.action(self.b,{"type":"hold","reason":"drift","value":True,"rev":self.rev})
        self.g=self.make()
        for token in (self.a,self.b):
            self.g.state(token,True)
            self.loaded(token)
        z=self.g.state(self.b)
        self.assertTrue(z["self"]["recovery"]["ready"])
        self.assertEqual((z["self"]["recovery"]["fromMs"],z["self"]["recovery"]["toMs"]),(250,800))
        done=self.see(self.b,790)
        self.assertFalse(done["paused"])
        self.assertEqual(done["self"]["role"],"vera")
    def test_small_presentation_skew_does_not_create_spurious_recovery(self):
        self.now+=90
        self.see(self.a,90);self.see(self.b,40)
        self.assertIsNone(self.g.state(self.b,True)["self"]["recovery"])
        self.assertFalse(self.loaded(self.b)["paused"])
