"""One shared contact, not a duplicate scanner or an overpowering alarm."""
from pathlib import Path
import os,json,sys,unittest,hashlib
import numpy as np
root=Path(os.environ.get('PATROL_GAME_ROOT',str(Path(__file__).resolve().parents[2]))).resolve()
stage=Path(os.environ.get('PATROL_ARCHIVE_STAGE',str(root))).resolve()
sys.path.insert(0,str(root));sys.path.insert(0,str(root/'tools/audio'));from server.campaign import Campaign
from server.rules import initial_world
from audio_master import decode,rms
def get(path):
 for r in (stage,root):
  p=r/path
  if p.is_file():return p
 raise FileNotFoundError(path)
def obj(path):return json.loads(get(path).read_bytes())
class ArchiveCup(unittest.TestCase):
 def test_both_shared_contacts_do_not_reveal_the_private_neighbour(self):
  c=Campaign.from_disk(root);c.scenes.update(obj('story/episodes/E05.json')['scenes']);c.foley=obj('audio/foley.json');row=c.foley['FX.32']
  for seat in ('denis','vera'):
   v=c.project('E05.S01',seat,initial_world(),{},lambda p:p)
   self.assertEqual(v['durationMs'],48000);rows={q.get('fxId'):q for q in v['cues'] if q.get('fxId')}
   self.assertEqual([(k,rows[k]['atMs']) for k in rows if k=='FX.32'],[('FX.32',14250)])
   self.assertFalse(rows['FX.32'].get('loop'));self.assertEqual(rows['FX.32']['url'],row['url'].lstrip('/'))
   self.assertEqual('FX.16'in rows,seat=='vera');self.assertEqual(sum(q.get('fxId')=='FX.32' for q in v['cues']),1)
 def test_timing_quiet_tail_and_unobtrusive_contact_against_real_voice(self):
  c=obj('audio/foley.json')['FX.32'];f=get(c['url'].lstrip('/'));self.assertEqual(hashlib.sha256(f.read_bytes()).hexdigest(),c['sha256']);y=decode(f)
  active=rms(y[100*24:128*24]);self.assertGreater(active,.018);self.assertLess(active,.075)
  self.assertLess(rms(y[:80*24]),.0005);self.assertLess(rms(y[275*24:350*24]),active*.015)
  line=obj('audio/catalog.json')['E05.L002'];z=decode(get(line['url'].lstrip('/')));s=obj('story/episodes/E05.json')['scenes']['E05.S01']
  at=next(q['atMs'] for q in s['cues'] if q.get('lineId')=='E05.L002');ix=(14350-at)*24
  # The shipping default ambience gain (.68) and duck floor (.40) put this short contact
  # below speech even at the impact. This is measured off-line, not listening proof.
  self.assertLess(active*.68*.40,rms(z[ix:ix+28*24])*.16)
if __name__=='__main__':unittest.main()
