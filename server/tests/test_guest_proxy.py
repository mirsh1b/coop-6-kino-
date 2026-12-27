import hashlib
import http.cookiejar
import json
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

from launcher.proxy import GuestServer, parse_host_target
from server.campaign import Campaign
from server.game import Game
from server.main import LANServer
from server.store import SaveStore

ROOT = Path(__file__).resolve().parents[2]


class Client:
    def __init__(self, base):
        self.base = base
        self.jar = http.cookiejar.CookieJar()
        self.http = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.jar),
                                               urllib.request.ProxyHandler({}))

    def call(self, path, body=None, raw=False):
        headers = {}
        if body is not None:
            headers.update({"Content-Type": "application/json", "Origin": self.base})
        req = urllib.request.Request(self.base + path, data=None if body is None else json.dumps(
            body, ensure_ascii=False).encode(), headers=headers)
        try:
            resp = self.http.open(req, timeout=4)
        except urllib.error.HTTPError as e:
            resp = e
        with resp:
            status, data = resp.status, resp.read()
        return (status, data) if raw else (status, json.loads(data))

    def post(self, path, **body):
        code, data = self.call(path, body)
        if code != 200:
            raise AssertionError((code, data))
        return data


class GuestProxy(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        for folder in ("client", "assets/audio", "data", "story"):
            (self.root / folder).mkdir(parents=True)
        (self.root / "client/index.html").write_text("<!doctype html><title>Guest</title>", encoding="utf-8")
        audio = b"OggS-private-audio-fixture"
        (self.root / "assets/audio/test.ogg").write_bytes(audio)
        self.audio = audio
        fixture = json.loads((ROOT / "shared/example.json").read_text(encoding="utf-8"))
        campaign = Campaign(fixture, audio={"TEST.L01": {"url": "/assets/audio/test.ogg", "durationMs": 75,
                            "text": "private demo", "speaker": "denis", "bus": "speech"}})
        self.now = 12_000
        game = Game(campaign, SaveStore(self.root / "data"), self.root / "assets",
                    clock=lambda: self.now, wall=lambda: self.now)
        self.host = LANServer(("127.0.0.1", 0), self.root, game)
        self.host_thread = threading.Thread(target=lambda: self.host.serve_forever(poll_interval=.01), daemon=True)
        self.host_thread.start()
        self.guest = GuestServer(("127.0.0.1", 0), self.root, "127.0.0.1", self.host.server_port)
        self.guest_thread = threading.Thread(target=lambda: self.guest.serve_forever(poll_interval=.01), daemon=True)
        self.guest_thread.start()
        self.addCleanup(self.stop)
        self.host_base = "http://127.0.0.1:" + str(self.host.server_port)
        self.guest_base = "http://127.0.0.1:" + str(self.guest.server_port)

    def stop(self):
        self.guest.shutdown(); self.guest.server_close(); self.guest_thread.join(1)
        self.host.shutdown(); self.host.server_close(); self.host_thread.join(1)

    def test_parse_host_target(self):
        self.assertEqual(parse_host_target("26.1.2.3"), ("26.1.2.3", 3852))
        self.assertEqual(parse_host_target("http://26.1.2.3:4000/"), ("26.1.2.3", 4000))
        self.assertEqual(parse_host_target("127.0.0.1"), ("127.0.0.1", 3852))
        with self.assertRaises(ValueError):
            parse_host_target("0.0.0.0")

    def test_guest_reads_local_scene_and_keeps_role_scope(self):
        host_denis, host_vera = Client(self.host_base), Client(self.host_base)
        guest = Client(self.guest_base)
        self.assertEqual(guest.call("/", raw=True)[0], 200)
        self.assertEqual(guest.call("/api/lobby")[0], 200)
        guest.post("/api/join", protocol=1, nick="guest", role="denis")
        host_vera.post("/api/join", protocol=1, nick="vera", role="vera")
        guest.post("/api/action", type="ready", value=True)
        host_vera.post("/api/action", type="ready", value=True)
        state = guest.call("/api/state")[1]
        url = state["scene"]["cues"][0]["url"]
        ticket = url.rsplit("/", 1)[-1]
        grant = guest.call("/api/media-local/" + ticket)[1]
        self.assertEqual(grant["rel"], "audio/test.ogg")
        self.assertEqual(grant["bytes"], len(self.audio))
        self.assertEqual(grant["sha256"], hashlib.sha256(self.audio).hexdigest())
        code, data = guest.call(url, raw=True)
        self.assertEqual((code, data), (200, self.audio))
        self.assertEqual(host_vera.call(url)[0], 404)
        self.assertEqual(host_vera.call("/api/media-local/" + ticket)[0], 404)
        self.assertEqual(Client(self.guest_base).call("/api/media-local/" + ticket)[0], 401)
        # Direct host join still works for the old one-link path.
        self.assertEqual(host_denis.call("/api/lobby")[0], 200)
