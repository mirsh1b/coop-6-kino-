"""One practical per action in two separate new cuts; no doubled private event and no heavy impacts."""
import os,sys,json,unittest,math
from pathlib import Path
root=Path(os.environ.get('PATROL_GAME_ROOT',str(Path(__file__).resolve().parents[2]))).resolve()
stage=Path(os.environ.get('PATROL_PAPER_STAGE',str(root))).resolve()
sys.path.insert(0,str(root));sys.path.insert(0,str(root/'tools/audio'));from audio_master import decode,rms
from server.campaign import Campaign
from server.rules import initial_world
def f(k):
 p=stage/k;return p if p.is_file() else root/k
def load(k):return json.loads(f(k).read_bytes())
class PaperContacts(unittest.TestCase):
 def test_both_shared_rows_private_feed_unchanged(self):
  c=Campaign.from_disk(root);c.foley=load('audio/foley.json')
  for sid,k,at in [('E02.S04','FX.38',28900),('E05.S01','FX.37',37060)]:
   c.scenes.update(load('story/episodes/'+sid[:3]+'.json')['scenes'])
   for seat in ('denis','vera'):
    v=c.project(sid,seat,initial_world(),{},lambda p:p);rows=[q for q in v['cues'] if q.get('fxId')==k];self.assertEqual(len(rows),1);self.assertEqual(rows[0]['atMs'],at)
    if sid=='E05.S01':self.assertEqual(any(q.get('fxId')=='FX.16' for q in v['cues']),seat=='vera')
 def test_actual_docket_keys_and_clear_gap(self):
  for n in (3,4):
   p=load(f'assets/visual/clips/ce02s04p0{n}.json')['props']
   a,b=({q[0]:q[1:4] for q in p[l]['transform']} for l in ('room_docket','room_clipboard'))
   for t,pred in [(10.8,lambda x:x<.005),(11.55,lambda x:x>.14)]:self.assertTrue(pred(math.dist(a[t],b[t])))
  scene=load('story/episodes/E02.json')['scenes']['E02.S04'];first=min(q['atMs'] for q in scene['cues'] if q.get('lineId') and q['atMs']>28900)
  self.assertEqual(first-(28900+450),950)
 def test_two_different_original_quiet_takes(self):
  cat=load('audio/foley.json');self.assertNotEqual(cat['FX.37']['sha256'],cat['FX.38']['sha256'])
  for id,ms in [('FX.37',470),('FX.38',450)]:
   y=decode(f(cat[id]['url'].lstrip('/')));self.assertEqual(len(y),ms*24);self.assertGreater(rms(y),.003);self.assertLess(max(abs(y)),.07)
if __name__=='__main__':unittest.main()
