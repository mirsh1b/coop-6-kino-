import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from server.store import SaveError, SaveStore


class SaveJournal(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / "сохранения с пробелами"
        self.store = SaveStore(self.root)

    def test_roundtrip_unique_generation_and_checkpoint(self):
        self.assertIsNone(self.store.load())
        self.store.write({"stage": "one"}, "E01")
        self.store.write({"stage": "two"})
        self.assertEqual(self.store.generation, 2)
        self.assertEqual(SaveStore(self.root).load(), {"stage": "two"})
        self.assertEqual(SaveStore._valid(self.root / "chapters" / "E01.json")["state"]["stage"], "one")
        self.assertEqual(sorted(p.name for p in self.root.iterdir()), ["chapters", "session.json", "session.mirror.json"])

    def test_corrupt_primary_recovers_same_decision_not_previous(self):
        self.store.write({"choice": None})
        self.store.write({"choice": "locked"})
        (self.root / "session.json").write_text("truncated")
        self.assertEqual(SaveStore(self.root).load(), {"choice": "locked"})

    def test_checksum_mismatch_or_unreadable_never_restarts(self):
        self.store.write({"flag": True})
        for name in ("session.json", "session.mirror.json"):
            path = self.root / name
            data = json.loads(path.read_text())
            data["state"]["flag"] = False
            path.write_text(json.dumps(data))
        with self.assertRaises(SaveError):
            SaveStore(self.root).load()

    def test_disk_failure_keeps_previous_generation_and_cleans_temp(self):
        self.store.write({"choice": "old"})
        with patch("server.store.os.replace", side_effect=OSError("test")):
            with self.assertRaises(SaveError):
                self.store.write({"choice": "new"})
        self.assertEqual(self.store.generation, 1)
        self.assertEqual(SaveStore(self.root).load(), {"choice": "old"})
        self.assertFalse(any(p.name.startswith(".pending-") for p in self.root.iterdir()))

    def test_size_limit_in_bytes_preserves_both_replicas_and_checkpoint(self):
        state = {"name": "a"}
        self.store.write(state, "E01")
        limit = (self.root / "session.json").stat().st_size
        with patch.object(SaveStore, "MAX_BYTES", limit):
            # One-digit generations keep the envelope length constant.
            self.store.write(state, "E01")
            self.assertEqual(SaveStore(self.root).load(), state)
            files = [self.root / "session.json", self.root / "session.mirror.json",
                     self.root / "chapters/E01.json"]
            before = [p.read_bytes() for p in files]
            # One character again, but exactly one extra UTF-8 byte.
            with self.assertRaises(SaveError):
                self.store.write({"name": "я"}, "E01")
            self.assertEqual(self.store.generation, 2)
            self.assertEqual([p.read_bytes() for p in files], before)
            self.assertEqual(SaveStore(self.root).load(), state)

    def test_missing_current_copies_must_not_overwrite_remaining_chapter(self):
        self.store.write({"choice": "saved"}, "E10")
        cp = self.root / "chapters/E10.json"
        original = cp.read_bytes()
        for name in ("session.json", "session.mirror.json"):
            (self.root / name).unlink()
        with self.assertRaisesRegex(SaveError, "копия главы"):
            SaveStore(self.root).load()
        self.assertEqual(cp.read_bytes(), original)
        self.assertEqual([p.name for p in self.root.iterdir()], ["chapters"])

    def test_empty_or_unrelated_chapter_folder_is_not_an_occupied_slot(self):
        folder = self.root / "chapters"
        folder.mkdir()
        self.assertIsNone(self.store.load())
        (folder / "notes.txt").write_text("test")
        self.assertIsNone(self.store.load())

    def test_equal_generation_divergent_replicas_do_not_select_a_winner(self):
        other = SaveStore(Path(self.tmp.name) / "other")
        self.store.write({"choice": "one"})
        other.write({"choice": "two"})
        primary = self.root / "session.json"
        mirror = self.root / "session.mirror.json"
        mirror.write_bytes((other.directory / "session.mirror.json").read_bytes())
        before = (primary.read_bytes(), mirror.read_bytes())
        with self.assertRaisesRegex(SaveError, "разный прогресс"):
            SaveStore(self.root).load()
        self.assertEqual((primary.read_bytes(), mirror.read_bytes()), before)

    def test_older_valid_replica_still_loses_to_newer_regardless_of_filename(self):
        self.store.write({"choice": None})
        older = (self.root / "session.json").read_bytes()
        self.store.write({"choice": "sealed"})
        newer = (self.root / "session.json").read_bytes()
        for primary, mirror in ((older, newer), (newer, older)):
            (self.root / "session.json").write_bytes(primary)
            (self.root / "session.mirror.json").write_bytes(mirror)
            loaded = SaveStore(self.root)
            self.assertEqual(loaded.load(), {"choice": "sealed"})
            self.assertEqual(loaded.generation, 2)

    def test_checkpoint_names_not_accepted_from_arbitrary_paths(self):
        with self.assertRaises(ValueError):
            self.store.write({}, "../outside")
        self.assertIsNone(self.store.load())
