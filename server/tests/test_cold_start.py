import json
import tempfile
import threading
from unittest.mock import patch
import unittest
from pathlib import Path
from server.campaign import Campaign
from server.game import Game,Reject
from server.store import SaveStore

ROOT=Path(__file__).resolve().parents[2]


class ColdStartRendezvous(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name);self.now=30_000;self.offset=800_000
        self.c=Campaign(json.loads((ROOT/"shared/example.json").read_text()))
        self.restart()
        self.tokens={r:self.g.join({"role":r,"nick":r,"protocol":1})[0] for r in ("denis","vera")}
        for r in self.tokens:self.act(r,"ready",value=True)
        self.rev=self.g.s["sceneRev"]
    def restart(self):
        self.g=Game(self.c,SaveStore(self.root/"save"),self.root,lambda:self.now,lambda:self.now+self.offset)
    def act(self,r,kind,**data):
        return self.g.action(self.tokens[r],{"type":kind,**data})
    def state(self,r,ms=None):
        return self.g.state(self.tokens[r],frame=None if ms is None else (self.rev,ms),supports_recovery=True)
    def both(self,step=0):
        self.now+=step
        return [self.state(r) for r in self.tokens]
    def offer(self):
        for r in self.tokens:self.act(r,"loaded",rev=self.rev,startReady=True)
        a,b=self.both()
        self.assertEqual(a["startPlan"],b["startPlan"])
        p=a["startPlan"];self.assertEqual((p["stage"],p["fromMs"],p["rev"]),( "offer",0,self.rev))
        self.assertFalse(a["self"]["needsLoad"]);self.assertEqual(a["phase"],"loading")
        return p
    def go(self,plan=None):
        plan=plan or self.offer()
        for r in self.tokens: out=self.act(r,"arm",rev=self.rev,id=plan["id"])
        go=out["startPlan"];self.assertEqual(go["stage"],"go")
        self.assertEqual(go["atServerMs"]-out["serverTimeMs"],1500)
        return go
    def test_two_receipts_then_shared_time_without_billing_setup(self):
        p=self.offer()
        self.act("denis","arm",rev=self.rev,id=p["id"])
        for _ in range(5):self.both(1000)
        self.assertEqual(self.g.s["metrics"]["cinemaMs"],0)
        self.assertEqual(self.state("vera")["startPlan"]["stage"],"offer")
        with self.assertRaises(Reject):self.act("vera","arm",rev=self.rev,id="old")
        go=self.go(p)
        self.both(1499)
        self.assertEqual(self.state("denis")["phase"],"loading")
        a,b=self.both(2)
        self.assertEqual([(x["phase"],x["elapsedMs"]) for x in (a,b)],[("playing",1)]*2)
        self.assertEqual(self.g.s["metrics"]["cinemaMs"],1)
        self.assertEqual(self.g.s["metrics"]["choiceMs"],0)
        self.state("denis",1);out=self.state("vera",1);self.assertNotIn("startPlan",out)
        self.assertEqual(self.act("denis","arm",rev=self.rev,id=go["id"])["phase"],"playing")
    def test_one_late_listener_recovers_even_a_short_missing_beginning(self):
        go=self.go();self.both(1528)
        self.state("denis",28)
        held=self.act("vera","hold",rev=self.rev,reason="drift",value=True,startId=go["id"])
        self.assertEqual((held["self"]["recovery"]["fromMs"],held["self"]["recovery"]["toMs"]),(0,28))
        self.assertIsNone(self.state("denis")["self"]["recovery"])
        self.assertIsNotNone(self.state("vera",0)["self"]["recovery"])  # no zero-frame false finish
        self.assertEqual(self.both(400)[0]["elapsedMs"],28)
        self.assertIsNone(self.state("vera",28)["self"]["recovery"])
        self.assertFalse(self.state("denis")["paused"])
    def test_both_late_should_really_replay_both_beginnings(self):
        go=self.go();self.both(2000)
        for r in self.tokens:
            q=self.act(r,"hold",rev=self.rev,reason="drift",value=True,startId=go["id"])
            self.assertEqual((q["self"]["recovery"]["fromMs"],q["self"]["recovery"]["toMs"]),(0,500))
        self.state("denis",500)
        self.assertTrue(self.state("denis")["paused"])
        self.assertIsNotNone(self.state("vera",100)["self"]["recovery"])
        self.state("vera",500);self.assertFalse(self.state("denis")["paused"])
    def test_background_withdrawal_invalidates_old_go_and_restart_reoffers(self):
        first=self.go()
        self.act("vera","hold",rev=self.rev,reason="background",value=True)
        self.assertNotIn("startPlan",self.state("denis"))
        self.both(1700);self.assertEqual(self.g.s["metrics"]["cinemaMs"],0)
        nxt=self.act("vera","hold",rev=self.rev,reason="background",value=False)["startPlan"]
        self.assertNotEqual(first["id"],nxt["id"])
        with self.assertRaises(Reject):self.act("vera","arm",rev=self.rev,id=first["id"])
        self.go(nxt);self.restart();self.now+=86400000
        self.both()
        new=self.offer();self.assertNotEqual(new["id"],nxt["id"])
        with self.assertRaises(Reject):self.act("vera","arm",rev=self.rev-1,id=new["id"])
        self.assertEqual(self.g.s["metrics"]["cinemaMs"],0)
    def test_duplicate_loaded_preserves_possible_capability_upgrade(self):
        self.act("denis","loaded",rev=self.rev)
        gen = self.g.store.generation
        self.act("denis","loaded",rev=self.rev)
        self.assertEqual(self.g.store.generation,gen)
        self.act("denis","loaded",rev=self.rev,startReady=True)
        offer = self.act("vera","loaded",rev=self.rev,startReady=True)
        self.assertEqual(offer["startPlan"]["stage"],"offer")
        gen = self.g.store.generation
        again = self.act("vera","loaded",rev=self.rev,startReady=True)
        self.assertEqual(again["startPlan"],offer["startPlan"])
        self.assertEqual(self.g.store.generation,gen)

    def test_legacy_or_normal_new_scene_is_not_delayed(self):
        self.act("denis","loaded",rev=self.rev,startReady=True)
        q=self.act("vera","loaded",rev=self.rev)
        self.assertNotIn("startPlan",q);self.assertEqual(q["phase"],"playing")
        for _ in range(3):self.both(1000)
        for r in self.tokens:self.act(r,"choice",key="TEST.C01",rev=self.rev,option="a")
        self.rev=self.g.s["sceneRev"]
        for r in self.tokens:q=self.act(r,"loaded",rev=self.rev,startReady=True)
        self.assertNotIn("startPlan",q);self.assertEqual(q["phase"],"playing")
        self.both(100);self.act("denis","pause",value=True);self.restart();self.both()
        for r in self.tokens:q=self.act(r,"loaded",rev=self.rev,startReady=True)
        self.assertEqual(q["elapsedMs"],100);self.assertNotIn("startPlan",q)

    def test_connection_stops_before_go_and_the_old_plan_cannot_start(self):
        first=self.go()
        # Establish fresh keepalive from the healthy browser; suspend the other
        # while an offer exists, before both have re-armed after a manual hold.
        self.act("denis","pause",value=True);self.act("denis","pause",value=False)
        pending=self.state("denis")["startPlan"]
        self.act("denis","arm",rev=self.rev,id=pending["id"])
        for _ in range(5):self.now+=600;self.state("denis")
        self.assertEqual(self.g.s["metrics"]["cinemaMs"],0)
        self.assertNotIn("startPlan",self.state("denis"))
        returning=self.state("vera");self.assertTrue(returning["self"]["needsLoad"])
        replacement=self.act("vera","loaded",rev=self.rev,startReady=True)["startPlan"]
        self.assertNotIn(replacement["id"],(first["id"],pending["id"]))
        with self.assertRaises(Reject):self.act("vera","arm",rev=self.rev,id=pending["id"])

    def test_waiting_read_rechecks_authority_and_does_not_hold_game_lock(self):
        plan=self.go();self.now+=1200
        waiting=threading.Event();resume=threading.Event();out=[]
        def block(seconds):
            self.assertAlmostEqual(seconds,.3);waiting.set()
            self.assertTrue(resume.wait(2))
        with patch("server.game.time.sleep",side_effect=block):
            thread=threading.Thread(target=lambda: out.append(self.g.state(self.tokens["denis"],wait_go=plan["id"])))
            thread.start()
            try:
                self.assertTrue(waiting.wait(2))
                self.act("vera","pause",value=True)
            finally:
                self.now+=310;resume.set();thread.join(2)
        self.assertFalse(thread.is_alive())
        self.assertEqual((out[0]["phase"],out[0]["elapsedMs"],out[0]["preSampleMs"]),("loading",0,310))
        self.assertIn("manual",out[0]["pauseReasons"])
        self.assertNotIn("startPlan",out[0])

    def test_wait_never_turns_a_just_in_time_heartbeat_into_an_expiry(self):
        plan=self.offer();self.act("denis","arm",rev=self.rev,id=plan["id"])
        self.now+=1200;self.act("vera","arm",rev=self.rev,id=plan["id"])
        self.now+=1150
        with patch("server.game.time.sleep") as block:
            out=self.g.state(self.tokens["denis"],wait_go=plan["id"])
            block.assert_not_called()
        self.assertTrue(out["self"]["online"]);self.assertEqual(out["phase"],"loading")
        self.now+=350;self.assertEqual(self.state("vera")["phase"],"playing")

    def test_only_matching_imminent_go_can_wait_old_clients_remain_immediate(self):
        plan=self.go()
        with patch("server.game.time.sleep") as block:
            self.g.state(self.tokens["denis"],wait_go=plan["id"])  # far away
            self.now+=1200
            self.g.state(self.tokens["denis"])
            self.g.state(self.tokens["denis"],wait_go="old-plan")
            block.assert_not_called()
            self.g.state(self.tokens["denis"],fresh=True,wait_go=plan["id"])
            block.assert_not_called()
