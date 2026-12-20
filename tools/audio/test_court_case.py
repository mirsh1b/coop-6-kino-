"""Both role cameras drive one common new rolling case; existing paper must not be doubled."""
import unittest,os,sys,json
from pathlib import Path
root=Path(os.environ.get('PATROL_GAME_ROOT',str(Path(__file__).resolve().parents[2]))).resolve()
stage=Path(os.environ.get('PATROL_CASE_STAGE',str(root))).resolve()
sys.path.insert(0,str(root));sys.path.insert(0,str(root/'tools/audio'));from audio_master import rms,decode
from build_court_case import source_motion
from server.campaign import Campaign
from server.rules import initial_world
def f(p):
 a=stage/p;return a if a.is_file() else root/p
def load(p):return json.loads(f(p).read_bytes())
class CourtCase(unittest.TestCase):
 def test_baked_distance_and_soft_contact(self):
  start,end,t,d=source_motion(root);self.assertEqual((start,end),(2.05,4.78));self.assertTrue(1.09<d[-1]<1.12)
  row=load('audio/foley.json')['FX.34'];y=decode(f(row['url'].lstrip('/')))
  self.assertEqual(len(y),3020*24);self.assertGreater(rms(y[500*24:900*24]),.007)
  self.assertGreater(rms(y[2730*24:2760*24]),.011);self.assertLess(rms(y[2940*24:]),.00045)
 def test_granted_once_without_doubling_paper(self):
  c=Campaign.from_disk(root);c.scenes.update(load('story/episodes/E03.json')['scenes']);c.foley=load('audio/foley.json')
  for seat in ('denis','vera'):
   v=c.project('E03.S01',seat,initial_world(),{},lambda p:p)
   self.assertEqual(v['durationMs'],42000)
   self.assertEqual([x['atMs'] for x in v['cues'] if x.get('fxId')=='FX.14'],[15100])
   self.assertEqual([x['atMs'] for x in v['cues'] if x.get('fxId')=='FX.34'],[16050])
if __name__=='__main__':unittest.main()
