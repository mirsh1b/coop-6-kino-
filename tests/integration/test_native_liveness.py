import sys,pathlib,threading,time,unittest
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
sys.path.insert(0,str(pathlib.Path(__file__).parent));from native_liveness import HostHeartbeat,ResponseLag
class NativeEvidence(unittest.TestCase):
 def test_does_not_send_game_state_or_cookie(self):
  seen=[]
  class H(BaseHTTPRequestHandler):
   def do_HEAD(self):seen.append((self.path,self.headers.get('Cookie')));self.send_response(200);self.end_headers()
   def log_message(self,*a):pass
  server=ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=server.serve_forever,daemon=True).start()
  try:
   with HostHeartbeat('http://127.0.0.1:'+str(server.server_port),.03) as h:time.sleep(.12)
   self.assertGreater(h.result()['responses']['n'],1);self.assertEqual(set(seen),{('/icon.svg',None)})
   with self.assertRaises(ValueError):HostHeartbeat('https://example.org')
  finally:server.shutdown();server.server_close()
 def test_event_timestamps_are_distinct(self):
  x=ResponseLag();x.observe(1000,1050,1240);x.observe(10000000,4,8);x.observe(None,7,9)
  self.assertEqual(x.result()['callbackMinusHostStamp']['p50Ms'],50);self.assertEqual(x.result()['bodyReadAfterCallback']['p50Ms'],190);self.assertEqual(x.result()['clockOutliers'],1)
