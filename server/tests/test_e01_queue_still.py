"""Denis's queue monitor is live only on the correct side of the folding booth."""
import json
from pathlib import Path
import threading
import unittest
from urllib.request import Request, urlopen
from urllib.error import HTTPError

from server.main import LANServer, COOKIE
from tools.qa.checkpoint_preflight import prepare

ROOT=Path(__file__).resolve().parents[2]


class QueueStill(unittest.TestCase):
    def test_scoped_http_still_and_actual_sheet(self):
        image = (ROOT / 'assets/visual/portraits/e01_queue.webp').read_bytes()
        self.assertEqual(image[8:12], b'WEBP')
        with prepare(ROOT, 'E01.S03', 'a') as ready, LANServer(('127.0.0.1', 0), ROOT, ready.game) as srv:
            th=threading.Thread(target=srv.serve_forever, daemon=True); th.start()
            base='http://127.0.0.1:'+str(srv.server_port)
            def get(role, path):
                with urlopen(Request(base+path, headers={'Cookie':COOKIE+'='+ready.credential_for(role)}), timeout=5) as response:
                    return response.read()
            try:
                ds=json.loads(get('denis', '/api/state?fresh=1'))['scene']['shots']
                vs=json.loads(get('vera', '/api/state?fresh=1'))['scene']['shots']
                mats=[(sh['id'],p) for sh in ds for p in sh.get('visual',{}).get('portraits',[])]
                self.assertEqual([(sid,m['node']) for sid,m in mats],[('E01.S03.P03','monitor_face')])
                self.assertFalse(any(s.get('visual',{}).get('portraits') for s in vs))
                ticket=mats[0][1]['photoUrl']; self.assertEqual(get('denis',ticket),image)
                with self.assertRaises(HTTPError) as denied: get('vera',ticket)
                self.assertIn(denied.exception.code,(403,404))
            finally:
                srv.shutdown(); th.join(timeout=2)
