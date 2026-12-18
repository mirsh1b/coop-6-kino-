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

    def test_checkpoint_names_not_accepted_from_arbitrary_paths(self):
        with self.assertRaises(ValueError):
            self.store.write({}, "../outside")
        self.assertIsNone(self.store.load())
