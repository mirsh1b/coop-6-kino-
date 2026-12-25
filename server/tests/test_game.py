import concurrent.futures
import json
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

from server.campaign import Campaign
from server.game import Game, Reject
from server.store import SaveError, SaveStore

ROOT = Path(__file__).resolve().parents[2]


class Clock:
    def __init__(self):
        self.now = 50_000

    def __call__(self):
        return self.now


class TwoSeats(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.clock = Clock()
        self.fixture = json.loads((ROOT / "shared/example.json").read_text())
        self.c = Campaign(self.fixture)
        self.game = self.make()
        self.t, self.v = [self.game.join({"protocol": 1, "role": r, "nick": n})[0]
                          for r,n in (("denis","Первый"),("vera","Вторая"))]

    def make(self):
        return Game(self.c, SaveStore(self.root / "host"), self.root, self.clock, self.clock)

    def send(self, token, typ, **kw):
        return self.game.action(token, {"type":typ, **kw})

    def start(self):
        self.send(self.v, "ready", value=True)
        s = self.send(self.t, "ready", value=True)
        self.assertEqual(s["phase"], "loading")
        self.rev = s["sceneRev"]
        self.send(self.t, "loaded", rev=self.rev)
        self.assertEqual(self.game.state(self.t)["phase"], "loading")
        self.assertEqual(self.send(self.v, "loaded", rev=self.rev)["phase"], "playing")

    def both(self, ms):
        while ms:
            step = min(300, ms)
            self.clock.now += step
            ms -= step
            self.game.state(self.v)
            self.game.state(self.t)

    def vote(self, tok, opt):
        return self.send(tok, "choice", key="TEST.C01", option=opt, rev=self.rev)

    def test_slow_save_does_not_make_old_elapsed_look_fresh(self):
        self.start()
        self.game.FLUSH_MS = 100
        self.clock.now += 105
        sampled = self.clock.now
        write = self.game.store.write
        def delayed(*args):
            result = write(*args)
            self.clock.now += 600  # emulate contention/durable disk delay
            return result
        with patch.object(self.game.store, "write", side_effect=delayed):
            held_reply = self.game.state(self.t)
        self.assertEqual((held_reply["elapsedMs"], held_reply["serverTimeMs"]), (105, sampled))
        self.assertEqual(self.clock.now - held_reply["serverTimeMs"], 600)
        # No frame ACK or hold was forged to compensate for the response cost.
        self.assertFalse(held_reply["paused"])
        self.assertEqual(self.game.s["display"]["confirmed"], {})
        self.assertEqual(self.game.state(self.v)["elapsedMs"], 705)

    def test_two_private_sessions_branch_and_no_leaks(self):
        self.start()
        self.both(3000)
        self.assertEqual(self.game.state(self.t)["phase"], "choice")
        self.assertEqual(self.game.state(self.t)["scene"]["cues"][0]["id"], "TEST.CUE01")
        self.assertEqual(self.game.state(self.v)["scene"]["cues"], [])
        self.vote(self.t, "b")
        snapshot = self.game.state(self.v)
        self.assertTrue(snapshot["partner"]["submitted"])
        self.assertNotIn("option", snapshot["partner"])
        self.assertNotIn("answers", snapshot)
        self.assertNotIn("world", snapshot)
        with self.assertRaises(Reject):
            self.vote(self.t, "a")
        self.assertTrue(self.vote(self.t, "b")["self"]["submitted"])
        self.assertEqual(self.vote(self.v, "a")["scene"]["id"], "TEST.END")
        self.assertFalse(self.game.s["world"]["flags"]["testMatched"])
        self.assertEqual(len(self.game.s["world"]["history"]), 1)
        self.vote(self.t, "b")  # lost 200 retry after both advanced
        self.assertEqual(len(self.game.s["world"]["history"]), 1)
        with self.assertRaises(Reject):
            self.vote(self.t, "a")

    def test_two_answers_arrive_together(self):
        self.start()
        self.both(3000)
        joined = threading.Barrier(2)
        def run(arg):
            token, opt = arg
            joined.wait(2)
            return self.vote(token, opt)
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            outcomes = list(pool.map(run, [(self.t,"a"),(self.v,"a")]))
        self.assertEqual(self.game.s["scene"], "TEST.END")
        self.assertTrue(self.game.s["world"]["flags"]["testMatched"])
        self.assertEqual(len(self.game.s["world"]["history"]), 1)
        self.assertEqual({o["phase"] for o in outcomes}, {"choice", "loading"})

    def test_independent_pauses_and_reconnect(self):
        self.start()
        self.both(500)
        pos = self.game.state(self.v)["elapsedMs"]
        self.send(self.t, "pause", value=True)
        self.send(self.v, "hold", value=True, reason="background", rev=self.rev)
        self.both(2000)
        self.send(self.t, "pause", value=False)
        self.assertEqual(self.game.state(self.t)["pauseReasons"], ["background"])
        self.assertEqual(self.game.state(self.v)["elapsedMs"], pos)
        self.send(self.v, "hold", value=False, reason="background", rev=self.rev)
        self.both(300)
        self.assertEqual(self.game.state(self.t)["elapsedMs"], pos + 300)
        self.game.state(self.v, fresh=True)
        self.both(1200)
        self.assertTrue(self.game.state(self.v)["self"]["needsLoad"])
        self.assertEqual(self.game.state(self.t)["elapsedMs"], pos + 300)
        self.send(self.v, "loaded", rev=self.rev)
        self.both(200)
        self.assertEqual(self.game.state(self.t)["elapsedMs"], pos + 500)

    def test_drop_does_not_progress_past_boundary_and_saved_vote_survives(self):
        self.start()
        self.both(3000)
        self.vote(self.t, "a")
        self.clock.now += Game.OFFLINE_MS + 100
        x = self.game.state(self.t)
        self.assertIn("connection", x["pauseReasons"])
        self.assertTrue(x["self"]["submitted"])
        self.assertEqual(x["elapsedMs"], 3000)
        self.game = self.make()
        x = self.game.state(self.v)
        self.assertEqual(x["self"]["role"], "vera")
        self.assertTrue(x["partner"]["submitted"])
        self.assertIsNotNone(x["decision"])
        for t in (self.t, self.v):
            self.send(t, "loaded", rev=self.rev)
        self.vote(self.v, "a")
        self.assertEqual(self.game.s["scene"], "TEST.END")
        with self.assertRaises(Reject):
            self.game.state("not-a-session")

    def test_unavailable_store_never_acknowledges_first_private_answer(self):
        self.start()
        self.both(3000)
        with patch.object(self.game.store, "write", side_effect=SaveError("simulated")):
            with self.assertRaises(SaveError):
                self.vote(self.t, "b")
        self.assertFalse(self.game.state(self.t)["self"]["submitted"])
        self.vote(self.t, "b")
        self.assertTrue(self.game.state(self.t)["self"]["submitted"])

    def test_new_campaign_requires_both_and_clears_entire_story(self):
        self.start()
        self.both(3000)
        self.vote(self.t,"a"); self.vote(self.v,"a")
        rev = self.game.s["sceneRev"]
        self.send(self.t,"loaded",rev=rev); self.send(self.v,"loaded",rev=rev)
        self.both(1000)
        self.assertEqual(self.game.state(self.t)["phase"], "finished")
        old_id = self.game.s["campaignId"]
        self.assertEqual(self.send(self.t,"new_campaign")["phase"], "finished")
        self.assertEqual(self.send(self.v,"new_campaign")["phase"], "lobby")
        self.assertNotEqual(self.game.s["campaignId"],old_id)
        self.assertEqual(self.game.s["world"]["history"],{})
        self.assertFalse(self.game.state(self.v)["self"]["ready"])

    def test_seat_hijack_rejected_and_tokens_never_saved_in_plaintext(self):
        with self.assertRaises(Reject) as e:
            self.game.join({"protocol":1,"role":"denis","nick":"Другой"})
        self.assertEqual(e.exception.code,"seat_taken")
        saved = (self.root / "host/session.json").read_text()
        self.assertNotIn(self.t,saved); self.assertNotIn(self.v,saved)
        self.assertNotIn("digest",json.dumps(self.game.state(self.t)))

    def test_role_changes_with_committed_decision_across_host_restart(self):
        scene = self.c.scenes[self.c.start]
        # An authorized test fixture starts late with a sealed earlier decision.
        scene["chapter"] = "E09"
        scene["outcomes"][0]["effects"]["status"] = {"denis":"dead","timur":"wounded","asya":"dead"}
        self.game.s["world"]["history"]["E09.C01"] = {"answers":{"denis":"x","vera":"y"}}
        self.start(); self.both(3000); self.vote(self.t,"a"); self.vote(self.v,"a")
        self.game = self.make()
        s = self.game.state(self.t)
        self.assertEqual((s["self"]["role"],s["self"]["character"]),("denis","lida"))
        self.assertEqual(self.game.state(self.v)["partner"]["character"], "lida")

    def test_committed_utterance_visible_once_per_key_not_other_options(self):
        d=self.fixture["scenes"][self.fixture["start"]]["decision"]
        d["order"]="denisFirst"
        d["denis"]["options"][0]["relay"]={"lineId":"TEST.L01"}
        d["denis"]["options"][1]["relay"]={"lineId":"TEST.L02"}
        self.c.audio={"TEST.L01":{"url":"/assets/audio/first.ogg","text":"Одно","durationMs":95},
                      "TEST.L02":{"url":"/assets/audio/other.ogg","text":"Другое","durationMs":96}}
        self.start();self.both(3000)
        self.assertNotIn("relay", self.game.state(self.t)["self"])
        self.assertIsNone(self.game.state(self.v)["decision"])
        a=self.vote(self.t,"a"); b=self.game.state(self.v)
        self.assertIsNone(a["decision"]);self.assertNotIn("relay",a["partner"]);self.assertNotIn("relay",b["partner"])
        self.assertNotIn("relay",b["self"]);self.assertNotIn("TEST.L02",str(b))
        sender=a["self"]["relay"]; hearer=b["decision"]["relay"]
        self.assertEqual(sender["id"],hearer["id"]);self.assertEqual(sender["lineId"],"TEST.L01")
        self.assertNotEqual(sender["url"],hearer["url"])
        self.assertEqual(self.vote(self.t,"a")["self"]["relay"],sender)
        self.game=self.make()
        a=self.game.state(self.t);self.assertEqual(a["self"]["relay"]["id"],sender["id"])
        pending=self.game.state(self.v)
        self.assertEqual(pending["decision"]["relay"]["id"],sender["id"])
        for t in (self.t,self.v):
            self.send(t,"loaded",rev=self.rev)
        self.vote(self.v,"a")
        self.assertNotIn("relay",self.game.state(self.t)["self"])
    def test_private_parallel_commits_have_no_self_or_partner_relay(self):
        self.fixture["scenes"][self.fixture["start"]]["decision"]["denis"]["options"][0]["relay"]={"lineId":"TEST.L01"}
        self.start();self.both(3000)
        self.assertNotIn("relay",str(self.vote(self.t,"a")))
        self.assertNotIn("relay",str(self.game.state(self.v)))

    def test_continuous_bed_counts_discussion_but_not_freeze_load_or_process_downtime(self):
        rows=self.fixture["scenes"]
        rows[self.c.start]["take"]={"id":"TEST.T","offsetMs":0,"totalMs":4000}
        rows["TEST.END"]["take"]={"id":"TEST.T","offsetMs":3000,"totalMs":4000}
        self.start();self.both(3000);self.both(4500)
        bed=lambda t:self.game.state(t)["takeBed"]["activeMs"]
        self.assertEqual((bed(self.t),bed(self.v)),(7500,7500))
        self.send(self.v,"pause",value=True);self.both(750)
        self.assertEqual(bed(self.t),7500)
        self.send(self.v,"pause",value=False);self.both(200);self.vote(self.t,"a");self.vote(self.v,"a")
        self.assertEqual(bed(self.t),7700)
        self.both(1500);self.assertEqual(bed(self.v),7700)
        self.game=self.make();self.clock.now+=84000
        v=self.game.state(self.v);d=self.game.state(self.t)
        self.assertEqual(v["takeBed"],d["takeBed"]);self.assertEqual(v["takeBed"],{"id":"TEST.T","activeMs":7700})
        for t in (self.t,self.v): self.send(t,"loaded",rev=v["sceneRev"])
        self.both(560);self.assertEqual(bed(self.v),8260)
        self.both(440);self.assertNotIn("takeBed",self.game.state(self.t))
