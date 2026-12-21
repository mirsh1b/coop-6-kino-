"""Earn legal alternate terminal viewpoints and re-open exactly the other actor's recorded cut."""
import copy,json,sys,unittest
from pathlib import Path
from server.campaign import Campaign
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'tools/qa'))
from checkpoint_preflight import _prefix
CHOSEN={'Nwound_Tsafe': ('k3b','D3','V1','D1','V1','ws'),
        'Nloss_Tsafe': ('k3b','D3','V2','D1','V1','ls'),
        'Nsafe_Twound': ('a','D1','V1','D2','V2','sw'),
        'Nwound_Twound': ('k3b','D3','V1','D2','V2','ww'),
        'Nloss_Twound': ('k3b','D3','V2','D2','V2','lw'),
        'Nsafe_Tloss': ('c','D1','V1','D2','V2','sl'),
        'Nwound_Tloss': ('d','D3','V1','D2','V2','wl'),
        'Nloss_Tloss': ('d','D3','V2','D2','V2','ll')}
def verify(test,c,variant):
 nm,d2,v2,d3,v3,suf=CHOSEN[variant]
 for d1,dk in [('D1','m'),('D2','k')]:
  for v1,vk in [('V1','r'),('V2','v')]:
   rec=json.loads((ROOT/f'story/tests/routes/{nm}.json').read_text())
   rec.update({k:dict(denis=d,vera=v) for k,d,v in [('E08.C01',d1,v1),('E08.C02',d2,v2),('E08.C03',d3,v3)]})
   passed={}
   for sid in ('E08.S04','E08.S05'):
    state,_,_=_prefix(c,rec,sid);state['visited'].append(sid)
    for role,local,remote in [('denis',dk,vk),('vera',vk,dk)]:
     accepted=[];dto=c.project(sid,role,state,{},lambda p:(accepted.append(p),p)[-1]);cut=next(x for x in dto['shots'] if x['id'].startswith('E08.T01.'))
     key=local if sid=='E08.S04' else remote;expected=f'assets/visual/clips/e08_t01_{key}_3{suf}.json'
     test.assertEqual((cut['variant'],cut['id'],cut['visual']['clipUrl']),(variant,'E08.T01.'+key.upper(),expected));test.assertEqual([x for x in accepted if '/clips/e08_t01_' in x],[expected]);test.assertTrue((ROOT/expected).is_file())
     if sid=='E08.S04':passed[local]=expected
     else:
      test.assertEqual((cut['sourceOffsetMs'],cut['durationMs'],expected),(109000,18000,passed[remote]))
      missing=copy.deepcopy(state);missing['visited']=[sid];out=c.project(sid,role,missing,{},lambda p:p)
      test.assertNotIn('visual',next(x for x in out['shots'] if x['id'].startswith('E08.T01.')))
class AltArchive(unittest.TestCase):
 def test_east_injured_no_future_performance(self):verify(self,Campaign.from_disk(ROOT),'Nwound_Tsafe')
 def test_east_settled_no_future_performance(self):verify(self,Campaign.from_disk(ROOT),'Nloss_Tsafe')
 def test_west_injured_safe_east(self):verify(self,Campaign.from_disk(ROOT),'Nsafe_Twound')
 def test_both_injuries_remain_witnessed(self):verify(self,Campaign.from_disk(ROOT),'Nwound_Twound')
 def test_west_injured_settled_east(self):verify(self,Campaign.from_disk(ROOT),'Nloss_Twound')
 def test_west_still_safe_east(self):verify(self,Campaign.from_disk(ROOT),'Nsafe_Tloss')
 def test_west_still_injured_east(self):verify(self,Campaign.from_disk(ROOT),'Nwound_Tloss')
 def test_independent_stopped_bodies_and_still_west_camera(self):verify(self,Campaign.from_disk(ROOT),'Nloss_Tloss')
