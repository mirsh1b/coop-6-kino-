"""The same sleeve closure must not encode which of the two canon outcomes is present."""
import json,os,sys,unittest
from pathlib import Path
root=Path(os.environ.get('PATROL_GAME_ROOT',str(Path(__file__).resolve().parents[2]))).resolve()
stage=Path(os.environ.get('PATROL_SLEEVE_STAGE',str(root))).resolve();sys.path.insert(0,str(root));sys.path.insert(0,str(root/'tools/audio'))
from audio_master import rms,decode
from server.campaign import Campaign
from server.rules import initial_world
def f(k):
 p=stage/k;return p if p.is_file() else root/k
def load(k):return json.loads(f(k).read_bytes())
class SleeveClosure(unittest.TestCase):
 def test_both_actors_both_states_identical_handle_timing_no_outcome_leak(self):
  c=Campaign.from_disk(root);c.scenes.update(load('story/episodes/E03.json')['scenes']);c.foley=load('audio/foley.json');ident=set()
  for flag in (True,False):
   for seat in ('denis','vera'):
    w=initial_world();w['flags']['trophy.real']=flag;s=c.project('E03.S03',seat,w,{},lambda p:p)
    q=[q for q in s['cues'] if q.get('fxId')=='FX.36'];self.assertEqual(len(q),1);ident.add(json.dumps(q[0],sort_keys=True));self.assertEqual(q[0]['atMs'],8080);self.assertEqual(s['durationMs'],55000)
  self.assertEqual(len(ident),1)
 def test_actual_sleeve_stroke_has_no_long_decay_or_dominant_voice_mask(self):
  y=decode(f(load('audio/foley.json')['FX.36']['url'].lstrip('/')));self.assertEqual(len(y),790*24);a=rms(y[620*24:645*24]);self.assertGreater(a,.006);self.assertGreater(rms(y[325*24:350*24]),.006);self.assertLess(rms(y[740*24:765*24]),a*.025)
  s=load('story/episodes/E03.json')['scenes']['E03.S03'];cat=load('audio/catalog.json')
  for k in ('E03.L019','E03.L020'):
   z=decode(f(cat[k]['url'].lstrip('/')));at=next(q['atMs'] for q in s['cues'] if q.get('lineId')==k);dt=8700-at;self.assertLess(a*.68*.40,rms(z[dt*24:(dt+25)*24])*.08)
if __name__=='__main__':unittest.main()
