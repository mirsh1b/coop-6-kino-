"""Both native seat reservations, re-opened via the real loopback handler.
No browsers or frames are implied by this preliminary test.
"""
import json
import os
from pathlib import Path
import sys
import threading
import unittest
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
ROOT = Path(os.getenv("P52_PREFLIGHT_ROOT", HERE.parents[1])).resolve()
sys.path[:0] = [str(HERE), str(ROOT / "tools/qa"), str(ROOT)]
from checkpoint_pair import private_profiles
from checkpoint_preflight import prepare
from server.main import LANServer, COOKIE


class PairCheckpoint(unittest.TestCase):
    def test_isolated_roles_resume_over_http_and_private_profiles_expire(self):
        target = "E10.S08"
        with prepare(ROOT, target, "a") as ready:
            with LANServer(("127.0.0.1", 0), ROOT, ready.game) as http:
                t = threading.Thread(target=http.serve_forever, daemon=True)
                t.start()
                try:
                    origin = f"http://127.0.0.1:{http.server_port}"
                    with private_profiles(ready, origin, "test-revision", target) as profiles:
                        metadata = json.loads((profiles / "checkpoint.json").read_text())
                        self.assertEqual(metadata["retailReopenAtMs"], [0, 0])
                        for seat in ("denis", "vera"):
                            state = json.loads((profiles / (seat + ".json")).read_text())
                            cookie, = state["cookies"]
                            self.assertEqual(cookie["name"], COOKIE)
                            self.assertEqual(cookie["domain"], "127.0.0.1")
                            self.assertTrue(cookie["httpOnly"])
                            req = Request(origin + "/api/state?fresh=1", headers={
                                "Cookie": cookie["name"] + "=" + cookie["value"]})
                            with urlopen(req, timeout=5) as response:
                                data = json.load(response)
                            self.assertEqual(data["self"]["role"], seat)
                            self.assertEqual(data["scene"]["id"], target)
                            self.assertEqual(data["elapsedMs"], 0)
                    self.assertFalse(profiles.exists())
                finally:
                    http.shutdown()
                    t.join(5)


if __name__ == "__main__":
    unittest.main()
