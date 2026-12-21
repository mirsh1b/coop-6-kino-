"""Real campaign authorizations for continuous E08 take; not a wall-clock run."""
from pathlib import Path
import json
import sys
import unittest
from server.campaign import Campaign
from server.rules import initial_world
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'story/tests'))
from route_oracle import play
ROUTE=json.loads((ROOT/'story/tests/routes/a.json').read_text())
class OrdinaryTake(unittest.TestCase):
 def test_share_only_the_already_experienced_offset(self):
  camp=Campaign.from_disk(ROOT)
  previous=[]
  signed={}
  def live(scene,world):
   sid=scene['id']
   if sid not in ('E08.S02','E08.S03','E08.S04','E08.S05'):previous.append(sid);return
   world_dict=initial_world();world_dict.update(flags=world.flag.copy(),status=world.status.copy(),actors=world.actor.copy(),visited=previous.copy()+[sid])
   for seat,live,other in (('denis','M','R'),('vera','R','M')):
    q=camp.project(sid,seat,world_dict,{},lambda p:p)
    segment=next(x for x in q['shots'] if x['id'].startswith('E08.T01.'))
    if sid=='E08.S05':
     self.assertEqual((segment['id'],segment['sourceOffsetMs'],segment['durationMs']),('E08.T01.'+other,109000,18000))
     self.assertEqual(segment['visual']['clipUrl'],signed[other])
     world_dict['visited']=['E08.S05']
     r=camp.project(sid,seat,world_dict,{},lambda p:p)
     missing=next(x for x in r['shots'] if x['id'].startswith('E08.T01.'))
     self.assertNotIn('sourceTakeId',missing)
     self.assertNotIn('visual',missing)
     world_dict['visited']=previous.copy()+[sid]
    else:
     i=int(sid[-2:])-1
     self.assertEqual(segment['id'],'E08.T01.'+live)
     url=segment['visual']['clipUrl']
     self.assertIn(f'e08_t01_{live.lower()}_{i}.json',url)
     fp=json.loads((ROOT/url).read_text())
     self.assertEqual((fp['clock'],fp['duration']),('take',135))
     self.assertEqual((fp['camera'][0][0],fp['camera'][-1][0]),((i-1)*45,i*45))
     if i==3:signed[live]=url
   previous.append(sid)
  play(ROUTE,snapshot=live)
  self.assertEqual(set(signed),{'M','R'})
 def test_unstaged_variants_never_fall_back_to_ordinary(self):
  camp=Campaign.from_disk(ROOT)
  variants=['Nwound_Tpre','Nloss_Tpre','Nwound_Tloss','Nloss_Tsafe','Nsafe_Twound']
  for v in variants:
   for q in 'MR':
    self.assertIsNone(camp._performance(camp.visual['E08.T01.'+q],{'variant':v}))
if __name__=='__main__':unittest.main()
