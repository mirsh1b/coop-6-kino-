"""Observe only the positive public scene branch; no audio or resource grant without it."""
from pathlib import Path
import os,sys,json,unittest,hashlib,itertools
import numpy as np
root=Path(os.environ.get('PATROL_GAME_ROOT',str(Path(__file__).resolve().parents[2]))).resolve()
stage=Path(os.environ.get('PATROL_CUPS_STAGE',str(root))).resolve();sys.path.insert(0,str(root));sys.path.insert(0,str(root/'tools/audio'))
from audio_master import decode,rms
from server.campaign import Campaign
from server.rules import initial_world
def f(k):
 p=stage/k;return p if p.is_file() else root/k
def load(k):return json.loads(f(k).read_bytes())
class RoofCups(unittest.TestCase):
 def test_both_shared_in_mutual_route_only(self):
  c=Campaign.from_disk(root);c.foley=load('audio/foley.json');c.scenes.update(load('story/episodes/E03.json')['scenes'])
  path=c.foley['FX.43']['url'].lstrip('/')
  for both,seat in itertools.product((False,True,None),('denis','vera')):
   w=initial_world();g=[]
   if both is not None:w['flags']['bond.mutual']=both
   def grant(k):g.append(k);return k
   scene=c.project('E03.S05',seat,w,{},grant);cu=[v for v in scene['cues'] if v.get('fxId')=='FX.43']
   self.assertEqual([(v['atMs'],v['url'])for v in cu],[(19200,path)] if both is True else [])
   self.assertEqual(path in g,both is True)
   if both is not True:self.assertNotIn(path,json.dumps(scene))
 def test_two_distinct_impulses_separated_by_stillness(self):
  m=load('audio/foley.json')['FX.43'];p=f(m['url'].lstrip('/'))
  self.assertEqual(m['sha256'],hashlib.sha256(p.read_bytes()).hexdigest());y=decode(p)
  self.assertEqual(len(y),3540*24);a=y[:120*24];b=y[3200*24:3320*24]
  self.assertGreater(rms(a[:960]),.005);self.assertGreater(rms(b[:960]),.005)
  self.assertLess(rms(y[500*24:3100*24]),.00005);self.assertLess(max(abs(y)),.07)
  self.assertLess(abs(float(np.corrcoef(a,b)[0,1])),.55)
 def test_both_contact_centres_behind_dialogue_at_default_mix(self):
  y=decode(f(load('audio/foley.json')['FX.43']['url'].lstrip('/')))
  cat=load('audio/catalog.json');scene=load('story/episodes/E03.json')['scenes']['E03.S05']
  for id,at,local in [('E03.L044',19200,0),('E03.L045',22400,3200)]:
   line=next(q for q in scene['cues'] if q.get('lineId')==id);voice=decode(f(cat[id]['url'].lstrip('/')))
   pos=at-line['atMs'];d=rms(voice[max(0,pos-100)*24:(pos+180)*24]);fx=rms(y[local*24:(local+100)*24])*.68*.40
   self.assertGreater(d,fx*3.16)
if __name__=='__main__':unittest.main()
