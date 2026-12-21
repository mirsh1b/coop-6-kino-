"""Role-owned terminal live and private other archive share the same reached media."""
import copy,json,sys,unittest
from pathlib import Path
from server.campaign import Campaign
from server.rules import initial_world
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'story/tests'))
from route_oracle import play
class OwnArchive(unittest.TestCase):
 def test_both_lenses_live_then_witnessed_archive(self):
  c=Campaign.from_disk(ROOT);route=json.loads((ROOT/'story/tests/routes/a.json').read_text())
  for d,l in [('D1','m'),('D2','k')]:
   for v,r in [('V1','r'),('V2','v')]:
    with self.subTest(d=d,v=v):
     rec=copy.deepcopy(route);rec['E08.C01']={'denis':d,'vera':v};seen=[];actual={}
     def snap(scene,w):
      sid=scene['id'];seen.append(sid)
      if sid not in ('E08.S04','E08.S05'):return
      state=initial_world();state.update(flags=w.flag.copy(),status=w.status.copy(),actors=w.actor.copy(),visited=seen.copy())
      for role,live,other in [('denis',l,r),('vera',r,l)]:
       q=c.project(sid,role,state,{},lambda p:p);cut=next(x for x in q['shots'] if x['id'].startswith('E08.T01.'));key=live if sid=='E08.S04' else other
       self.assertEqual((cut['id'],cut['visual']['clipUrl']),('E08.T01.'+key.upper(),'assets/visual/clips/e08_t01_'+key+'_3.json'))
       if sid=='E08.S04':actual[key]=cut['visual']['clipUrl']
       else:
        self.assertEqual((cut['sourceOffsetMs'],cut['durationMs'],cut['visual']['clipUrl']),(109000,18000,actual[key]))
        unordered=copy.deepcopy(state);unordered['visited']=['E08.S05'];no=c.project(sid,role,unordered,{},lambda p:p)
        self.assertNotIn('visual',next(x for x in no['shots'] if x['id'].startswith('E08.T01.')))
     play(rec,snapshot=snap);self.assertEqual(set(actual),{l,r})
