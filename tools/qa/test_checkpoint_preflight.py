"""Offline positive and negative checks of the paired checkpoint preparation."""
import copy
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

HERE = Path(__file__).resolve().parent
PROJECT = Path(os.environ.get("P52_PREFLIGHT_ROOT", HERE.parents[1]))
sys.path.insert(0, str(HERE))

from checkpoint_preflight import PreflightError, _verify, prepare
from server.campaign import Campaign
from server.game import Game, Reject
from server.rules import ROLES
from server.store import SaveStore

TARGET = "E09.S06"


class NativeCheckpointPreflight(unittest.TestCase):
    def test_mixed_runtime_is_refused_before_any_save(self):
        with TemporaryDirectory(prefix="p52-preflight-mixed-") as work:
            folder = Path(work)
            (folder / "server").mkdir()
            (folder / "server/game.py").write_text("# wrong runtime\n")
            with self.assertRaisesRegex(PreflightError, "exact selected build"):
                with prepare(folder, TARGET):
                    self.fail("unexpected mixed build")
            self.assertFalse((folder / "save").exists())

    def test_registered_roles_resume_and_three_stored_copies_agree(self):
        with prepare(PROJECT, TARGET, "a") as ready:
            room = ready.game
            path = room.store.directory
            data = ready.evidence
            self.assertEqual(data["nativeReturn"], {"denis": True, "vera": True})
            self.assertTrue(all(data[k] for k in ("primaryVerified", "mirrorVerified", "chapterVerified")))
            self.assertEqual((data["scene"], data["chapter"], data["displayedFrames"]), (TARGET, "E09", 0))
            self.assertFalse(data["playbackStarted"])
            self.assertEqual(room.s["elapsedMs"], 0)
            self.assertEqual(room.s["phase"], "loading")
            self.assertEqual(room.seen, dict.fromkeys(ROLES))
            for role in ROLES:
                cookie = ready.credential_for(role)
                self.assertEqual(room.require(cookie), role)
                self.assertNotIn(cookie, repr(ready))
                self.assertNotIn(cookie, str(data))
                for file in ("session.json", "session.mirror.json", "chapters/E09.json"):
                    self.assertNotIn(cookie.encode(), (path / file).read_bytes())
        self.assertFalse(path.exists())

    def test_route_and_all_copies_match_the_requested_edition(self):
        shelf = [f"E05.S{i:02}" for i in range(6, 11)]
        target = "E06.S01"
        prefixes = {}
        for extended in (False, True):
            with prepare(PROJECT, target, extended_cut=extended) as ready:
                room, data = ready.game, ready.evidence
                self.assertEqual(data["edition"], "extended" if extended else "standard50")
                self.assertEqual(room.new_extended_cut, extended)
                prefixes[extended] = data
                for file in ("session.json", "session.mirror.json", "chapters/E06.json"):
                    stored = SaveStore._valid(room.store.directory / file)["state"]
                    actual = stored["world"]
                    self.assertEqual(actual["flags"].get("edition.standard50"), None if extended else True)
                    self.assertEqual([s for s in actual["visited"] if s in shelf], shelf if extended else [])
                self.assertEqual(room.s["elapsedMs"], 0)
                for role in ROLES:
                    snap = room.state(ready.credential_for(role), fresh=True)
                    self.assertEqual((snap["self"]["role"], snap["scene"]["id"]), (role, target))
        self.assertEqual(prefixes[True]["validatedTransitions"] - prefixes[False]["validatedTransitions"], 5)
        self.assertEqual(prefixes[True]["prefixAuthoredMs"] - prefixes[False]["prefixAuthoredMs"], 300000)
        with self.assertRaisesRegex(PreflightError, "target not reached"):
            with prepare(PROJECT, shelf[0]):
                self.fail("archival scene unexpectedly present in standard edition")
        with prepare(PROJECT, shelf[2], extended_cut=True) as ready:
            self.assertEqual(ready.evidence["scene"], shelf[2])

    def test_unoccupied_loaded_checkpoint_cannot_pass_preflight(self):
        campaign = Campaign.from_disk(PROJECT)
        with TemporaryDirectory(prefix="p52-preflight-case-") as work:
            folder = Path(work)
            game = Game(campaign, SaveStore(folder), PROJECT / "assets")
            game._enter(TARGET)
            game._save("E09")
            loaded = Game(campaign, SaveStore(folder), PROJECT / "assets")
            with self.assertRaises(Reject):
                loaded.join({"protocol": Game.VERSION, "nick": "QA", "role": "denis"})
            with self.assertRaisesRegex(PreflightError, "not reserved"):
                _verify(campaign, folder, PROJECT / "assets", TARGET,
                        {"denis": "temporary-test-a", "vera": "temporary-test-b"})

    def test_swapped_roles_or_stale_chapter_checkpoint_rejected(self):
        with prepare(PROJECT, TARGET) as ready:
            game = ready.game
            folder = game.store.directory
            tokens = {role: ready.credential_for(role) for role in ROLES}
            switched = {"denis": tokens["vera"], "vera": tokens["denis"]}
            with self.assertRaisesRegex(PreflightError, "wrong role"):
                _verify(game.c, folder, PROJECT / "assets", TARGET, switched)
            game.store.write(copy.deepcopy(game.s))  # deliberately leaves the chapter copy stale
            with self.assertRaisesRegex(PreflightError, "chapter checkpoint differs"):
                _verify(game.c, folder, PROJECT / "assets", TARGET, tokens)


if __name__ == "__main__":
    unittest.main()
