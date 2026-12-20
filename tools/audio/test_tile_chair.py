"""One real set-down in both cameras. It must not be heard as another object falling."""
import json,os,sys,unittest
from pathlib import Path
root=Path(os.environ.get('PATROL_GAME_ROOT',str(Path(__file__).resolve().parents[2]))).resolve()
stage=Path(os.environ.get('PATROL_TILE_STAGE',str(root))).resolve();sys.path.insert(0,str(root));sys.path.insert(0,str(root/'tools/audio'))
from audio_master import rms,decode
from server.campaign import Campaign
from server.rules import initial_world
def f(p):
 a=stage/p;return a if a.is_file() else root/p
def load(p):return json.loads(f(p).read_bytes())
class TileContact(unittest.TestCase):
 def test_both_cameras_reach_rest_at_the_same_instant(self):
  c=Campaign.from_disk(root);c.scenes.update(load('story/episodes/E02.json')['scenes']);c.foley=load('audio/foley.json')
  for n,seat in [(1,'denis'),(2,'vera')]:
   v=c.project('E02.S04',seat,initial_world(),{},lambda p:p)
   self.assertEqual([(q['atMs'],q['url'])for q in v['cues'] if q.get('fxId')=='FX.35'],[(7000,c.foley['FX.35']['url'].lstrip('/'))])
   track=load(f'assets/visual/clips/ce02s04p0{n}.json')['props']['chair']['transform'];p={q[0]:q[1:] for q in track};self.assertAlmostEqual(p[6.75][2]-p[7.1][2],.18);self.assertEqual(p[7.1],p[18])
 def test_single_soft_onset_and_both_alternative_voice_masters(self):
  y=decode(f(load('audio/foley.json')['FX.35']['url'].lstrip('/')));a=rms(y[100*24:125*24]);self.assertGreater(a,.015);self.assertLess(rms(y[:80*24]),.00035);self.assertLess(rms(y[360*24:385*24]),a*.015)
  self.assertEqual(len(y),470*24);c=load('audio/catalog.json');s=load('story/episodes/E02.json')['scenes']['E02.S04']
  for key in ('E02.L029','E02.L030'):
   z=decode(f(c[key]['url'].lstrip('/')));at=next(q['atMs'] for q in s['cues'] if q.get('lineId')==key);dt=7100-at
   self.assertLess(a*.68*.40,rms(z[dt*24:(dt+25)*24])*.25)
if __name__=='__main__':unittest.main()
