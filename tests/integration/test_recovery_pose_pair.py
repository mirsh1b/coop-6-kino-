"""Two independent client projections + real host recovery barrier; no graphics certification."""
import json,subprocess,tempfile,unittest
from pathlib import Path
from server.campaign import Campaign
from server.game import Game
from server.store import SaveStore

ROOT=Path(__file__).resolve().parents[2]

class PairedRecovery(unittest.TestCase):
 def test_only_a_second_visible_beat_after_actual_redraw_releases_host(self):
  with tempfile.TemporaryDirectory() as td:
   now=[1_000];game=Game(Campaign(json.loads((ROOT/'shared/example.json').read_text())),SaveStore(Path(td)),Path(td),lambda:now[0],lambda:now[0])
   users={r:game.join({'protocol':1,'role':r,'nick':r})[0] for r in ('denis','vera')}
   for who in users.values():game.action(who,{'type':'ready','value':True})
   rev=game.s['sceneRev']
   for who in users.values():game.action(who,{'type':'loaded','rev':rev})
   with subprocess.Popen(['node',str(ROOT/'tests/client/recovery_pair_driver.mjs')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as worker:
    def send(role,cmd,**cols):
     print(json.dumps(dict(role=role,cmd=cmd,**cols)),file=worker.stdin,flush=True)
     line=worker.stdout.readline();self.assertTrue(line,'client driver terminated');return json.loads(line)
    tags={r:game.state(w)['sceneTag'] for r,w in users.items()}
    def poll(role,observed):
     self.assertTrue(observed['scopeMatches'])
     return game.state(users[role],frame=(rev,observed['sentMs']),supports_recovery=True,ack_tag=tags[role])
    try:
     for r in users:send(r,'open',rev=rev,scope=tags[r]);poll(r,send(r,'draw',at=0))
     now[0]+=1926
     poll('denis',send('denis','draw',at=15));poll('vera',send('vera','draw',at=1926))
     game.action(users['denis'],{'type':'hold','reason':'drift','value':True,'rev':rev})
     game.action(users['denis'],{'type':'hold','reason':'drift','value':False,'rev':rev})
     slow=game.state(users['denis']);fast=game.state(users['vera'])
     rec=slow['self']['recovery'];self.assertEqual((rec['fromMs'],rec['toMs'],rec['ready']),(15,1926,True))
     self.assertIsNone(fast['self']['recovery']);self.assertTrue(fast['paused'])
     prior=send('denis','prepare-recovery',rec=rec)
     self.assertEqual(prior['sentMs'],15)
     first=send('denis','beat',now=2200)
     self.assertEqual((first['pendingMs'],first['sentMs'],first['submits']),(1926,15,prior['submits']+1))
     self.assertTrue(poll('denis',first)['paused'])
     second=send('denis','beat',now=2216)
     self.assertEqual(second['sentMs'],1926);self.assertEqual(second['submits'],first['submits'])
     self.assertFalse(poll('denis',second)['paused']);now[0]+=64
     self.assertEqual(game.state(users['vera'])['elapsedMs'],1990)
     self.assertEqual(game.s['world']['history'],{})
     # Another unconfirmed, already-submitted frame straddles the next recovery
     # response. Once witnessed on this visible beat, do not rewind below it.
     now[0]+=880;poll('vera',send('vera','draw',at=2870))
     game.action(users['denis'],{'type':'hold','reason':'drift','value':True,'rev':rev})
     game.action(users['denis'],{'type':'hold','reason':'drift','value':False,'rev':rev})
     rec=game.state(users['denis'])['self']['recovery']
     self.assertEqual((rec['fromMs'],rec['toMs']),(1926,2870))
     queued=send('denis','queue-visible',at=2600);self.assertEqual(queued['sentMs'],1926)
     send('denis','enter',rec=rec)
     beat=send('denis','beat',now=25)
     self.assertEqual((beat['sentMs'],beat['physicalMs']),(2600,2600))
     self.assertTrue(poll('denis',beat)['paused'])  # remaining suffix is still owed
     tail=send('denis','beat',now=295);self.assertEqual(tail['physicalMs'],2870)
     end=send('denis','beat',now=312);self.assertEqual(end['sentMs'],2870)
     self.assertFalse(poll('denis',end)['paused'])
    finally:worker.stdin.close()
