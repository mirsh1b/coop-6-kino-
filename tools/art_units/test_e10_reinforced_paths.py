from pathlib import Path
import sys,unittest
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from server.campaign import Campaign
from server.rules import initial_world
class Reserve(unittest.TestCase):
 def test_only_real_deployment(self):
  c=Campaign.from_disk(ROOT)
  for verified,local in [(True,False),(False,True),(False,False)]:
   for seat,ix in [('denis',1),('vera',2)]:
    w=initial_world();w['flags'].update({'reserve.verified':verified,'final.reinforced':verified,'final.local':local})
    a=c.project('E10.S02',seat,w,{},lambda p:p)['shots'];v=[s.get('visual',{}) for s in a if s['atMs']==0]
    self.assertEqual(len([s for s in v if s.get('clipUrl','').endswith(f'ce10s02p0{ix}.json')]),int(verified))
if __name__=='__main__':unittest.main()
