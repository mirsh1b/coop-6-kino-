"""A QA replay must load the same split modules as its selected game tree."""
from pathlib import Path
import tempfile
import unittest

from tools.qa.checkpoint_preflight import _exact_runtime, PreflightError

ROOT = Path(__file__).resolve().parents[2]


class SplitSessionRuntime(unittest.TestCase):
    def test_exact_game_with_different_session_component_is_refused(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            (root/'server').mkdir()
            for source in (ROOT/'server').glob('*.py'):
                (root/'server'/source.name).write_bytes(source.read_bytes())
            _exact_runtime(root)
            for name in ('playback_clock.py', 'seat_projection.py', 'catalog_files.py'):
                with self.subTest(name=name):
                    component = root/'server'/name
                    original = component.read_bytes()
                    component.write_bytes(original+b'\n# another game build\n')
                    with self.assertRaises(PreflightError):
                        _exact_runtime(root)
                    component.write_bytes(original)
