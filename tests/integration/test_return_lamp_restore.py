"""Reopen native saves and check distinct authorized material at the edited handoff."""
from pathlib import Path
import json,sys,threading,unittest
from http.client import HTTPConnection
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT),str(ROOT/'tools/qa')]
from checkpoint_preflight import prepare
from server.main import COOKIE,LANServer
from tools.release.candidate import published_visual_media
class SaveAndAssets(unittest.TestCase):
 def test_both_perspectives_in_ordinary_and_extended_saved_games(self):
  raw=json.loads((ROOT/'art/units/E09.json').read_bytes());refs,_=published_visual_media(raw,[])
  cases=[('d','e09_return_lamp_'),('h1','e09_return_lamp_'),('returnva','e09_return_lamp_'),('h2','e09_return_lamp_'),('m2e09wv','e09_return_wound_lamp_'),('m2e09wd','e09_return_wound_lamp_'),('w701','e09_return_care_'),('r7prhh','e09_return_care_'),('a','ce09s06')]
  for tag,stem in cases:
   for ext in (False,True):
    with self.subTest(tag=tag,extended=ext),prepare(ROOT,'E09.S06',tag,extended_cut=ext) as ready, LANServer(('127.0.0.1',0),ROOT,ready.game) as host:
     t=threading.Thread(target=host.serve_forever,args=(.01,),daemon=True);t.start()
     def get(seat,link):
      conn=HTTPConnection('127.0.0.1',host.server_address[1],timeout=5);conn.request('GET',link,headers={'Cookie':f'{COOKIE}={ready.credential_for(seat)}'});res=conn.getresponse();value=(res.status,res.read());conn.close();return value
     try:
      issued={};legs={}
      for seat in ('denis','vera'):
       code,payload=get(seat,'/api/state?fresh=1');self.assertEqual(code,200);dto=json.loads(payload)
       self.assertEqual((dto['self']['role'],dto['scene']['id'],dto['elapsedMs']),(seat,'E09.S06',0))
       visual=dto['scene']['shots'][0]['visual'];link=issued[seat]=visual['clipUrl'];code,cl=get(seat,link);self.assertEqual(code,200)
       # Resolve through the exact file bytes of a published member, not the opaque game URL.
       keys=[p for p in refs if p.startswith('assets/visual/clips/'+stem) and (ROOT/p).read_bytes()==cl]
       self.assertEqual(len(keys),1);legs[seat]=keys[0];self.assertEqual(json.loads(cl)['duration'],10)
       self.assertEqual(get(seat,visual['dressing']['modelUrl'])[1][:4],b'glTF')
       if tag in ('w701','r7prhh'):self.assertTrue({'denis','vera'}.isdisjoint(x['role']for x in visual['cast']))
      self.assertNotEqual(issued['denis'],issued['vera']);self.assertNotEqual(legs['denis'],legs['vera'])
      for seat,peer in [('denis','vera'),('vera','denis')]:self.assertIn(get(peer,issued[seat])[0],(403,404))
     finally:host.shutdown();t.join(2)
if __name__=='__main__':unittest.main()
