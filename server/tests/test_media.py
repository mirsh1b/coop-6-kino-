import tempfile
import unittest
from pathlib import Path

from server.media import MediaAccess, single_range


class RoleBoundMedia(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / "clip.ogg").write_bytes(b"test")
        self.access = MediaAccess(self.root)
        for s in ("denis", "vera"):
            self.access.begin(s, (1, "original"))

    def test_right_held_by_one_seat_only(self):
        url = self.access.issue("denis", "assets/clip.ogg")
        token = url.rsplit("/", 1)[-1]
        self.assertNotIn("clip", url)
        self.assertEqual(self.access.issue("denis", "clip.ogg"), url)
        self.assertEqual(self.access.resolve("denis", token), self.root / "clip.ogg")
        self.assertIsNone(self.access.resolve("vera", token))

    def test_reassignment_and_next_cut_revoke_old_access(self):
        old = self.access.issue("vera", "clip.ogg").rsplit("/", 1)[-1]
        self.access.begin("vera", (1, "replacement"))
        self.assertIsNone(self.access.resolve("vera", old))
        fresh = self.access.issue("vera", "clip.ogg").rsplit("/", 1)[-1]
        self.assertNotEqual(old, fresh)
        self.access.begin("vera", (2, "replacement"))
        self.assertIsNone(self.access.resolve("vera", fresh))

    def test_only_local_media(self):
        for p in ("../secret.txt", "/hidden.ogg", "x/../y.mp4", ".draft/hidden.ogg", "C:\\media.mp4",
                  "https://example.invalid/a.mp4", "save/session.json", "x//file.ogg"):
            with self.subTest(p=p), self.assertRaises(ValueError):
                self.access.issue("denis", p)

    def test_ranges_are_inclusive_and_bounded(self):
        self.assertEqual(single_range(None, 0), (0, -1, False))
        self.assertEqual(single_range("bytes=0-1", 10), (0, 1, True))
        self.assertEqual(single_range("bytes=7-", 10), (7, 9, True))
        self.assertEqual(single_range("bytes=-12", 10), (0, 9, True))
        for bad in ("bytes=4-2", "bytes=-0", "bytes=10-", "items=0-1", "bytes=", "bytes=0-1,4-5"):
            self.assertIsNone(single_range(bad, 10))
