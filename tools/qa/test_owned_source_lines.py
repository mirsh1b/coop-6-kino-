"""Inclusion/exclusion and physical-line convention for owned code, not artwork."""
import unittest

from tools.qa.owned_source_lines import authored, lines


class OwnedSources(unittest.TestCase):
    def test_authored_game_tools_tests_and_ci_are_in_scope(self):
        for file in ("server/game.py", "tools/art_units/hand.py", "tools/build/assemble.py",
                     "story/authoring/stage.mjs", "tests/integration/duo.py", "assets/visual/light.mjs",
                     ".github/workflows/smoke.yml", "windows/CHECK.ps1", "client/ui.css", "START.bat"):
            with self.subTest(file=file):
                self.assertTrue(authored(file))

    def test_data_vendor_and_generated_trees_are_not_source(self):
        for file in ("assets/visual/vendor/three.mjs", "tools/generated/hand.py", "third_party/tool.js",
                     "data/scene.json", "docs/API.md", "assets/scene.glb", "qa/SCENES.tsv", "config/input.yml"):
            with self.subTest(file=file):
                self.assertFalse(authored(file))

    def test_physical_lines_including_missing_final_newline(self):
        self.assertEqual(lines(b""), 0)
        self.assertEqual(lines(b"one"), 1)
        self.assertEqual(lines(b"one\n"), 1)
        self.assertEqual(lines(b"one\r\n\r\nthree"), 3)
        self.assertEqual(lines(b"x\n" * 500), 500)
        self.assertEqual(lines(b"x\n" * 500 + b"x"), 501)
