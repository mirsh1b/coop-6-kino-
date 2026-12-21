"""Public-family archive remains scoped by experienced E01 outcome, original camera and session role."""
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
class ContestArchive(unittest.TestCase):
 def test_actual_ordinary_outcome_and_role(self):
  c=Campaign.from_disk(ROOT);near=[];previous=[]
  def view(s,w):
   if s['id']=='E10.S02':
    near.append(1)
    w0=initial_world();w0.update(flags=w.flag.copy(),status=w.status.copy(),actors=w.actor.copy(),visited=previous.copy()+[s['id']])
    for role,shot in [('denis','E10.S02.P07'),('vera','E10.S02.P08')]:
     q=c.project(s['id'],role,w0,{},lambda p:p)
     matching=next(x for x in q['shots'] if x['id']==shot)
     self.assertEqual((matching['frame'],matching['variant'],matching['atMs'],matching['durationMs']),('archive','cell',14000,10000))
     photos=matching['visual']['portraits']
     self.assertEqual(photos,[{'node':'contest_screen','photoUrl':f'assets/visual/portraits/e10_cell_{role[0]}.webp','atlas':{'cols':10,'rows':12,'frames':120,'fps':12}}])
     hide=initial_world();hide.update(flags=w.flag.copy(),status=w.status.copy(),actors=w.actor.copy(),visited=[s['id'],'E01.S04'])
     q=c.project(s['id'],role,hide,{},lambda p:p)
     self.assertNotIn('portraits',next(x for x in q['shots'] if x['id']==shot)['visual'])
     hide.update(visited=w0['visited']);hide['flags']['E01.C02.denis']='D3'
     q=c.project(s['id'],role,hide,{},lambda p:p)
     self.assertNotIn('portraits',next(x for x in q['shots'] if x['id']==shot)['visual'])
     hide['flags']['zolo.clip']='lens'
     q=c.project(s['id'],role,hide,{},lambda p:p)
     self.assertFalse(any('e10_cell_' in str(x) for x in q['shots']))
   previous.append(s['id'])
  play(ROUTE,snapshot=view)
  self.assertEqual(near,[1])
if __name__=='__main__':unittest.main()
