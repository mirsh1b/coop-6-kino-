"""The last six seconds show only the approved edge on the correct projection."""
from pathlib import Path
import unittest,sys
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from server.campaign import Campaign
from server.rules import initial_world
class Departure(unittest.TestCase):
 def test_marked_unmarked_and_old_missing_world(self):
  c=Campaign.from_disk(ROOT)
  for state in (True,False,None):
   w=initial_world()
   if state is not None:w['flags']['map.checked']=state
   for seat,ok in (('denis','09' if state else '07'),('vera','08')):
    p=c.project('E03.S05',seat,w,{},lambda x:x);last=[s for s in p['shots'] if s['atMs']==29000]
    self.assertEqual(len(last),1);s=last[0];self.assertEqual((s['id'],s['durationMs']),('E03.S05.P'+ok,6000))
    self.assertEqual(s['visual']['dressing']['modelUrl'].endswith('_dm.glb'),seat=='denis' and state is True)
