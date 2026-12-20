"""Actual restored host, two normal HTTP cookie jars, real issued file bytes.
Fixtures choose a reachable current scene, not a played or accepted film."""
import copy,json,tempfile,threading,unittest
from pathlib import Path
from server.campaign import Campaign
from server.game import Game
from server.main import LANServer
from server.store import SaveStore
from server.rules import StoryError
from server.tests.test_http import Client
from tools.release.candidate import published_visual_media
ROOT=Path(__file__).resolve().parents[2]
class ReturnedDesk(unittest.TestCase):
 def test_saved_outcomes_survive_native_store_and_select_only_current_seat_files(self):
  c=Campaign.from_disk(ROOT)
  with tempfile.TemporaryDirectory() as d:
   store=SaveStore(Path(d));base=Game(c,store,ROOT/'assets');http=LANServer(('127.0.0.1',0),ROOT,base);runner=threading.Thread(target=lambda:http.serve_forever(poll_interval=.01),daemon=True);runner.start()
   clients={r:Client('http://127.0.0.1:'+str(http.server_port)) for r in ['denis','vera']}
   try:
    for role,cl in clients.items():cl.post('/api/join',protocol=1,role=role,nick='archive QA '+role)
    base._enter('E05.S02');base.s['world']['flags']['unrelated.previous.choice']='retain';base.s['world']['knowledge']['denis']['old.card']='retained'
    fixture=copy.deepcopy(base.s)
    rows=[({'cover.tone':t},t) for t in ['clean','improv','suspect']]
    for p,t in {'11':'clean','22':'clean','33':'clean','12':'improv','23':'improv','32':'improv','13':'suspect','21':'suspect','31':'suspect'}.items():rows.append(({'cover.pair':p},t))
    rows += [({},'neutral'),({'cover.tone':[], 'cover.pair':'12'},'improv'),({'cover.tone':'unknown','cover.pair':['12']},'neutral'),({'cover.tone':'clean','cover.pair':'21'},'clean')]
    for flags,tone in rows:
     with self.subTest(flags=flags):
      state=copy.deepcopy(fixture);state['world']['flags'].update(flags);store.write(state);copydisk=SaveStore(Path(d));loaded=Game(c,copydisk,ROOT/'assets');http.game=loaded
      for i,(seat,cl) in enumerate(clients.items()):
       status,view=cl.call('/api/state?fresh=1');self.assertEqual(status,200);self.assertEqual(view['self']['role'],seat);self.assertEqual(view['scene']['id'],'E05.S02');self.assertEqual(view['sceneRev'],fixture['sceneRev'])
       s=next(x for x in view['scene']['shots'] if x['atMs']==41000);self.assertEqual(s['id'],f'E05.S02.P{21+i}');self.assertEqual(s['durationMs'],15000)
       self.assertNotIn('archiveToneCuts',str(view));self.assertNotIn('e05_ledger_end_',str(view));self.assertNotIn('cover.tone',str(s));v=s['visual']
       for url,path in [(v['clipUrl'],f'assets/visual/clips/e05_ledger_end_{tone}_{21+i}.json'),(v['dressing']['modelUrl'],f'assets/visual/e05_ledger_end_{tone}.glb')]:
        code,data,_=cl.call(url,raw=True);self.assertEqual(code,200);self.assertEqual(data,(ROOT/path).read_bytes());other=list(clients.values())[1-i];self.assertEqual(other.call(url,raw=True)[0],404)
      self.assertEqual(loaded.s['world'],state['world']);self.assertEqual(loaded.s['answers'],{})
   finally:http.shutdown();http.server_close();runner.join(1)
 def test_package_has_all_isolated_assets_but_no_arbitrary_injected_paths(self):
  art=json.loads((ROOT/'art/units/E05.json').read_text());one={k:v for k,v in art['shots'].items() if k in ['E05.S02.P21','E05.S02.P22']};self.assertEqual(len(one),2)
  packaged,_=published_visual_media({'shots':one},[])
  for t in ['neutral','clean','improv','suspect']:
   self.assertIn(f'assets/visual/e05_ledger_end_{t}.glb',packaged)
   for n in (21,22):self.assertIn(f'assets/visual/clips/e05_ledger_end_{t}_{n}.json',packaged)
  self.assertFalse(any('e05_ledger_11' in p or 'e05_ledger_12' in p for p in packaged))
  v=copy.deepcopy(one['E05.S02.P21']);v['archiveToneCuts']['improv']['clip']='assets/visual/clips/unrelated.json'
  with self.assertRaises(ValueError):published_visual_media({'shots':{'E05.S02.P21':v}},[])
  with self.assertRaises(StoryError):Campaign._closing_archive_desk(v,'E05.S02.P21',{'flags':{}})
  good=one['E05.S02.P21']
  with self.assertRaises(StoryError):Campaign._closing_archive_desk(good,'E05.S02.P01',{'flags':{}})
if __name__=='__main__':unittest.main()
