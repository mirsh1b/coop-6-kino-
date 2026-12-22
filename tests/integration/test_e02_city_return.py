"""Restored local co-op: two neutral establishing shots retain the same public neighbourhood."""
import copy,json,sys,threading,unittest
from contextlib import ExitStack
from http.client import HTTPConnection
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
if str(ROOT)not in sys.path:sys.path.insert(0,str(ROOT))
from server.campaign import Campaign
from server.main import COOKIE,LANServer
from server.rules import ROLES
from tools.qa.checkpoint_preflight import _prefix,prepare
from tools.release.candidate import published_visual_media
SCENE='E02.S02';CITY='assets/visual/e02_s01_city_context.glb'
IDS={SCENE+'.P01', SCENE+'.P02'}

class ReturnToCourt(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.c=Campaign.from_disk(ROOT)
 def test_unchanged_portable_media_set_and_private_neighboring_shots(self):
  before=copy.deepcopy(self.c.visual)
  for key in IDS:self.assertEqual(before[key].pop('dressing'),{'model':CITY})
  eps=[json.loads(p.read_bytes())for p in (ROOT/'story/episodes').glob('E*.json')]
  self.assertEqual(published_visual_media({'shots':before},eps)[0],published_visual_media({'shots':self.c.visual},eps)[0])
  views=0;slots=set()
  for file in sorted([*(ROOT/'story/tests/routes').glob('*.json'),*(ROOT/'tools/qa/scene_recipes').glob('*.json')]):
   for extended in (False,True):
    world,*_=_prefix(self.c,json.loads(file.read_bytes()),SCENE,extended_cut=extended)
    for role in ROLES:
     proj=self.c.project(SCENE,role,world,{},lambda p:p);views+=1
     for shot in proj['shots']:
      sid=shot['id'];v=shot.get('visual',{});slots.add(sid)
      if sid in IDS:
       self.assertEqual(v['dressing']['modelUrl'],CITY)
       self.assertEqual(v['clipUrl'],before[sid]['clip'])
      else:self.assertEqual(v.get('dressing',{}).get('modelUrl'),before[sid].get('dressing',{}).get('model'))
  self.assertEqual(slots,{SCENE+f'.P0{i}'for i in range(1,7)});self.assertGreaterEqual(views,120)
 def test_restored_server_grants_both_seats_correct_media(self):
  for route in ['a','d']:
   for extended in [False,True]:
    with self.subTest(route=route,extended=extended),prepare(ROOT,SCENE,route,extended_cut=extended)as ck, LANServer(('127.0.0.1',0),ROOT,ck.game)as server,ExitStack()as stack:
     thread=threading.Thread(target=lambda:server.serve_forever(poll_interval=.015),daemon=True);thread.start()
     stack.callback(thread.join,2);stack.callback(server.shutdown)
     city_seats=set()
     for role in ROLES:
      con=HTTPConnection('127.0.0.1',server.server_port,timeout=8);stack.callback(con.close)
      def fetch(url):
       con.request('GET',url,headers={'Cookie':COOKIE+'='+ck.credential_for(role)});resp=con.getresponse();data=resp.read();self.assertEqual(resp.status,200);return data
      state=json.loads(fetch('/api/state?fresh=1'));self.assertEqual((state['self']['role'],state['scene']['id'],state['phase']),(role,SCENE,'loading'))
      for shot in state['scene']['shots']:
       sid=shot['id'];v=shot['visual']
       self.assertEqual(fetch(v['clipUrl']),(ROOT/self.c.visual[sid]['clip']).read_bytes())
       self.assertEqual(fetch(v['dressing']['modelUrl']),(ROOT/self.c.visual[sid]['dressing']['model']).read_bytes())
       if sid in IDS:city_seats.add(role)
     self.assertSetEqual(city_seats,set(ROLES))
if __name__=='__main__':unittest.main()
