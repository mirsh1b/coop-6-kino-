"""New E03 physical tracks: baked contact times, strict branch grants and original masters."""
from pathlib import Path
import os,json,sys,hashlib,unittest
here=Path(__file__).resolve().parents[2];root=Path(os.environ.get('PATROL_GAME_ROOT',str(here))).resolve();overlay=Path(os.environ.get('PATROL_COURT_STAGE',str(root))).resolve()
sys.path.insert(0,str(root));sys.path.insert(0,str(root/'tools/audio'));from server.campaign import Campaign
from server.rules import initial_world
from audio_master import decode,rms
from check_audio import maximum_peak
import numpy as np
read=lambda p:json.loads(p.read_bytes())
def at(p):
 a=overlay/p
 return a if a.is_file() else root/p
class CourtFoley(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.c=Campaign.from_disk(root);cls.sc=read(at('story/episodes/E03.json'))['scenes'];cls.c.scenes.update(cls.sc);cls.cat=read(at('audio/foley.json'));cls.c.foley=cls.cat
 def view(self,s,seat,flag):
  w=initial_world();w['flags']['brace.checked']=flag
  return self.c.project(s,seat,w,{},lambda p:p)
 def test_opening_has_three_original_tracks_both_seats_and_no_extended_scene(self):
  for seat in ('denis','vera'):
   p=self.view('E03.S01',seat,False);d={q.get('fxId'):q for q in p['cues'] if q.get('fxId')}
   self.assertEqual(p['durationMs'],42000);self.assertEqual(d['FX.27']['atMs'],1200);self.assertEqual(d['FX.28']['atMs'],11360)
   self.assertTrue(d['FX.29']['loop']);self.assertEqual((d['FX.29']['atMs'],d['FX.29']['durationMs']),(0,42000))
   for k in ('FX.27','FX.28','FX.29'):self.assertEqual(d[k]['url'],self.cat[k]['url'].lstrip('/'))
   clip=read(at('assets/visual/clips/ce03s01p0%s.json'%('1' if seat=='denis' else '2')))
   track=clip['props']['court_bundle']['transform'];self.assertIn(1.24,[r[0] for r in track]);z={r[0]:r[3] for r in track}
   self.assertGreater(z[10.35],z[11.5]);self.assertLess(abs(z[11.5]-z[14]),.002)
 def test_exclusive_choice_reaches_exactly_one_sound_in_both_roles(self):
  for flagged in [False,True]:
   for seat in ['denis','vera']:
    v=self.view('E03.S02',seat,flagged);self.assertEqual(v['durationMs'],55000)
    chosen='FX.30' if flagged else 'FX.31';foreign='FX.31' if flagged else 'FX.30'
    rows=[q for q in v['cues'] if q.get('fxId') in [chosen,foreign]]
    self.assertEqual([(q['fxId'],q['atMs'],q['url']) for q in rows],[(chosen,4400,self.cat[chosen]['url'].lstrip('/'))])
    self.assertNotIn(self.cat[foreign]['url'].lstrip('/'),json.dumps(v))
 def test_actual_masters_and_contact_energy(self):
  paths=[];pcm={}
  for k in range(27,32):
   row=self.cat[f'FX.{k}'];f=at(row['url'].lstrip('/'));paths.append(f)
   self.assertEqual(hashlib.sha256(f.read_bytes()).hexdigest(),row['sha256']);y=decode(f);pcm[k]=y;self.assertAlmostEqual(len(y)/24,row['durationMs'],delta=1)
   self.assertLess(maximum_peak(f),.38);self.assertGreater(rms(y),.001)
  self.assertEqual(len(set(paths)),5)
  for n,a,b in [(28,140,175),(30,100,124),(31,100,124),(31,220,244)]:
   y=pcm[n];self.assertGreater(rms(y[a*24:b*24]),max(.008,2.4*rms(y[(a-24)*24:(a-3)*24])),(n,a))
  self.assertGreater(rms(pcm[31][100*24:124*24]),rms(pcm[31][220*24:244*24]))
  self.assertLess(rms(pcm[29]),.020)
if __name__=='__main__':unittest.main()
