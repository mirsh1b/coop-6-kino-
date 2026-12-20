"""The new transport-box cue remains one shared physical event, plus only the chosen previous material."""
import hashlib,json,os,sys,unittest
from pathlib import Path
root=Path(os.environ.get('PATROL_GAME_ROOT',str(Path(__file__).resolve().parents[2]))).resolve()
stage=Path(os.environ.get('PATROL_SLIDE_STAGE',str(root))).resolve()
sys.path.insert(0,str(root));sys.path.insert(0,str(root/'tools/audio'));from server.campaign import Campaign
from server.rules import initial_world
from audio_master import rms,decode
def file(k):
 p=stage/k
 return p if p.is_file() else root/k
def load(k):return json.loads(file(k).read_bytes())
class CourtSlide(unittest.TestCase):
 def test_both_roles_both_prior_branches_one_final_common_contact(self):
  c=Campaign.from_disk(root);c.scenes.update(load('story/episodes/E03.json')['scenes']);c.foley=load('audio/foley.json')
  for seat in ('denis','vera'):
   for flag,prior in [(False,'FX.31'),(True,'FX.30')]:
    w=initial_world();w['flags']['brace.checked']=flag;s=c.project('E03.S02',seat,w,{},lambda p:p)
    q=[a for a in s['cues'] if a.get('fxId')=='FX.33'];self.assertEqual(len(q),1);self.assertEqual(q[0]['atMs'],45880)
    self.assertFalse(q[0].get('loop'));self.assertEqual(q[0]['url'],c.foley['FX.33']['url'].lstrip('/'))
    self.assertEqual([a['fxId'] for a in s['cues'] if a.get('fxId') in {'FX.30','FX.31'}],[prior])
    self.assertEqual(s['durationMs'],55000)
 def test_impact_follows_scrape_and_sits_behind_both_possible_actors(self):
  f=load('audio/foley.json')['FX.33'];p=file(f['url'].lstrip('/'));self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),f['sha256'])
  y=decode(p);self.assertEqual(len(y),720*24);a=rms(y[320*24:350*24]);self.assertGreater(rms(y[130*24:280*24]),.002)
  self.assertGreater(a,4*rms(y[130*24:280*24]));self.assertLess(rms(y[590*24:]),.015*a)
  scene=load('story/episodes/E03.json')['scenes']['E03.S02'];cat=load('audio/catalog.json')
  for key in ('E03.L015','E03.L016'):
   row=cat[key];z=decode(file(row['url'].lstrip('/')));dt=46200-next(q['atMs'] for q in scene['cues'] if q.get('lineId')==key)
   self.assertLess(a*.68*.40,rms(z[dt*24:(dt+30)*24]),key)
if __name__=='__main__':unittest.main()
