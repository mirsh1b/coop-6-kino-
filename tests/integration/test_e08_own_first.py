"""Both lawful own body cameras match the previously rendered 0–45s take."""
import copy,json,sys,unittest
from pathlib import Path
from server.campaign import Campaign
from server.rules import initial_world
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'story/tests'))
from route_oracle import play
ROUTE=json.loads((ROOT/'story/tests/routes/a.json').read_text())
class OwnFirstTake(unittest.TestCase):
 def test_both_own_and_already_shipped_live_routes(self):
  c=Campaign.from_disk(ROOT)
  for own in (False,True):
   route=copy.deepcopy(ROUTE);met=[]
   if own:route['E08.C01']={'denis':'D2','vera':'V2'}
   def scope(s,w):
    if s['id'] not in ('E08.S02','E08.S03'):return
    state=initial_world();state.update(flags=w.flag.copy(),status=w.status.copy(),actors=w.actor.copy())
    sid=s['id'];met.append(sid)
    for r,key in zip(('denis','vera'),'KV' if own else 'MR'):
     visited=[]
     def grant(p):visited.append(p);return p
     dto=c.project(sid,r,state,{},grant)
     take=[x for x in dto['shots'] if x['id'].startswith('E08.T01.')]
     self.assertEqual(len(take),1);q=take[0];self.assertEqual(q['id'],'E08.T01.'+key)
     selected=[p for p in visited if '/clips/e08_t01_' in p]
     if sid=='E08.S02':
      self.assertEqual((q['atMs'],q['durationMs'],q['variant']),(0,45000,'Npre_Tpre'))
      self.assertEqual(selected,[f'assets/visual/clips/e08_t01_{key.lower()}_1.json'])
     elif own:
      self.assertEqual(q['variant'],'Nsafe_Tpre')
      self.assertEqual(selected,[f'assets/visual/clips/e08_t01_{key.lower()}_2.json'])
   play(route,snapshot=scope)
   self.assertEqual(met,['E08.S02','E08.S03'])
 def test_selected_file_contains_only_present_geometry_and_scene_time(self):
  for key in 'KV':
   fn=ROOT/f'assets/visual/clips/e08_t01_{key.lower()}_1.json'
   clip=json.loads(fn.read_text())
   def inspect(node):
    if isinstance(node,dict):
     for v in node.values():inspect(v)
    elif isinstance(node,list) and node and isinstance(node[0],list):
     for sample in node:self.assertGreaterEqual(sample[0],0);self.assertLessEqual(sample[0],45)
   for key in ['camera','props','actors']:inspect(clip[key])
if __name__=='__main__':unittest.main()
