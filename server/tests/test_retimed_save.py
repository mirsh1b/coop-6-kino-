"""Existing v1 saves on a shortened cut. Protocol receipts, not an A/V review."""
import json
import tempfile
import unittest
from pathlib import Path

from server.campaign import Campaign
from server.game import Game
from server.store import SaveStore

ROOT = Path(__file__).resolve().parents[2]
ROLES = ("denis", "vera")


class RetimedSave(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name)
        self.now = 50000
        self.game = self.open(3000)
        self.tokens = {r: self.game.join({"protocol": 1, "role": r, "nick": r})[0] for r in ROLES}
        for role in ROLES:
            self.action(role, "ready", value=True)
        self.rev = self.state("denis")["sceneRev"]
        for role in ROLES:
            self.action(role, "loaded", rev=self.rev)

    def open(self, length):
        data = json.loads((ROOT / "shared/example.json").read_bytes())
        cut = data["scenes"][data["start"]]
        cut["durationMs"] = length
        for shot in cut["shots"]:
            shot["durationMs"] = length
        return Game(Campaign(data), SaveStore(self.directory), self.directory,
                    lambda: self.now, lambda: self.now)

    def action(self, role, op, **extra):
        return self.game.action(self.tokens[role], dict(type=op, **extra))

    def state(self, role, **extra):
        return self.game.state(self.tokens[role], **extra)

    def step(self, delta, d, v):
        self.now += delta
        for role, pos in zip(ROLES, (d, v)):
            self.state(role, frame=(self.rev, pos), supports_recovery=True)

    def test_removed_tail_of_saved_recovery_does_not_deadlock_either_seat(self):
        self.step(1000, 1000, 1000)
        self.step(1000, 2000, 1000)
        self.step(600, 2600, 1100)
        held = self.action("vera", "hold", value=True, reason="drift", rev=self.rev)
        self.assertEqual(held["self"]["recovery"]["toMs"], 2600)
        # Reopen the mirror only, just as on primary-file loss.
        (self.directory / "session.json").unlink()
        mirror = self.directory / "session.mirror.json"
        original = mirror.read_bytes()
        self.game = self.open(1500)
        self.assertEqual(mirror.read_bytes(), original)
        self.assertEqual(self.game.s["metrics"]["cinemaMs"], 2600)
        views = {r: self.state(r, fresh=True) for r in ROLES}
        self.assertEqual([v["elapsedMs"] for v in views.values()], [1500, 1500])
        self.assertEqual([v["self"]["role"] for v in views.values()], list(ROLES))
        self.assertIsNone(views["denis"]["self"]["recovery"])
        window = views["vera"]["self"]["recovery"]
        self.assertEqual((window["fromMs"], window["toMs"]), (1100, 1500))
        for r in ROLES:
            self.action(r, "loaded", rev=self.rev)
        self.assertEqual(self.state("denis")["phase"], "playing")
        self.step(0, 1500, 1500)
        self.assertEqual([self.state(r)["phase"] for r in ROLES], ["choice", "choice"])
        self.assertEqual(self.game.s["world"]["history"], {})
        self.action("denis", "choice", rev=self.rev, key="TEST.C01", option="a")
        self.action("vera", "choice", rev=self.rev, key="TEST.C01", option="b")
        self.assertEqual(list(self.game.s["world"]["history"]), ["TEST.C01"])

    def test_partial_ballot_survives_retiming_without_rewinding_or_recasting(self):
        for pos in (1000, 2000, 3000):
            self.step(1000, pos, pos)
        self.action("vera", "choice", rev=self.rev, key="TEST.C01", option="b")
        self.game = self.open(1500)
        for r in ROLES:
            self.action(r, "loaded", rev=self.rev)
        d, v = (self.state(r) for r in ROLES)
        self.assertEqual((d["phase"], v["phase"], d["elapsedMs"]), ("choice", "choice", 1500))
        self.assertFalse(d["self"]["submitted"])
        self.assertTrue(v["self"]["submitted"])
        self.assertIsNone(v["decision"])
        self.action("denis", "choice", rev=self.rev, key="TEST.C01", option="a")
        self.assertEqual(self.game.s["world"]["history"]["TEST.C01"]["answers"], {"denis": "a", "vera": "b"})


if __name__ == "__main__":
    unittest.main()
