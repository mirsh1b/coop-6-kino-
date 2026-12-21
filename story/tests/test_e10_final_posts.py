"""Existing B/C/D: live legal reachability, actual file-ticket projection, and
editorial continuity; dead principals cannot reappear through cross-role models."""
import unittest,json,sys
from pathlib import Path
from copy import deepcopy
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT)]
from server.campaign import Campaign
from server.media import MediaAccess
from tools.qa.checkpoint_preflight import _prefix
class Finals(unittest.TestCase):
 def setUp(self):
  self.c=Campaign.from_disk(ROOT);self.g=json.loads((ROOT/'art/units/E10.json').read_bytes())['shots']
 def check(self,tag,recipe,mutated=False):
  key='E10.S06'+tag;route=json.loads((ROOT/f'story/tests/routes/{recipe}.json').read_bytes());w,*_=_prefix(self.c,route,key)
  if mutated:
   # Deliberately negative/safety fixture, *not* credited as a playable recipe.
   for r in ('major','marina'):w['status'][r]='dead'
  med=MediaAccess(ROOT/'assets')
  for i,role in [(1,'denis'),(2,'vera')]:
   other='denis'if role=='vera'else 'vera';med.begin(role,(key,role))
   rows=self.c.project(key,role,w,{},lambda p:med.issue(role,p),lambda p:med.cache_key(role,p));cuts=[q for q in rows['shots']if not q.get('alternate')]
   self.assertEqual(len(cuts),1);q=cuts[0];self.assertEqual((q['id'],q['atMs'],q['durationMs'],q['variant']),(key+f'.P0{i}',0,12000,tag));g=q['visual'];cast={u['role'] for u in g['cast']}
   for r in ('denis','vera','major','marina'):
    if w['status'][r]=='dead':self.assertNotIn(r,cast)
   if tag=='B':self.assertNotEqual('major'in cast,'worker'in cast)
   if tag=='D':self.assertNotEqual('marina'in cast,'portera'in cast)
   urls=[g['clipUrl'],g['modelUrl'],g['dressing']['modelUrl'],*[x['modelUrl'] for x in g['cast']]]
   for url in urls:
    k=url.rsplit('/',1)[1];self.assertTrue(med.resolve(role,k).is_file());self.assertIsNone(med.resolve(other,k))
   self.assertEqual(med.resolve(role,g['dressing']['modelUrl'].rsplit('/',1)[1]).name,f'e10_finals_{tag.lower()}.glb')
   self.assertEqual(med.resolve(role,g['clipUrl'].rsplit('/',1)[1]).name,f'e10_final_{tag.lower()}_p0{i}.json')
  self.assertEqual(self.c.transition(key,w,{}),'E10.S07')
 def test_live_recipes(self):
  for tag,rec in [('B','b'),('C','c'),('C','h1'),('D','d')]:self.check(tag,rec)
 def test_removed_actors_are_absent(self):
  for tag,rec in [('B','b'),('D','d')]:self.check(tag,rec,True)
 def test_walkers_do_not_pass_through_one_another(self):
  import itertools,math
  sys.path.insert(0,str(ROOT/'tools/art_units'));from e04_balance import vector
  for tag in 'BCD':
   ass=self.g['E10.S06'+tag+'.P01'];f=json.loads((ROOT/ass['performances'][tag]['clip']).read_bytes())['actors']
   for principal,mate in [('major','worker'),('marina','portera')]:
    if any(x['role']==mate and x.get('when',{}).get('eq') for x in ass['cast']):f.pop(mate)
   for (n,a),(m,b) in itertools.combinations(f.items(),2):
    minimum=min(math.dist(vector(a['root'],t/8)[:2],vector(b['root'],t/8)[:2]) for t in range(97))
    self.assertGreater(minimum,.38,(tag,n,m,minimum))
 def test_previous_cameras_paper_bodies_and_feet_retained_at_entry(self):
  for tag in 'BCD':
   for i in [1,2]:
    p0=self.g[f'E10.S05.P0{i+6}'];cur=self.g[f'E10.S06{tag}.P0{i}'];self.assertEqual(cur['model'],p0['model'])
    old=json.loads((ROOT/p0['clip']).read_bytes());new=json.loads((ROOT/cur['performances'][tag]['clip']).read_bytes())
    self.assertTrue(cur['variantOnly']);self.assertEqual(set(cur['performances']),{tag});self.assertNotIn('clip',cur)
    self.assertEqual(new['camera'][0][1:],old['camera'][-1][1:])
    for r,oldr in old['actors'].items():
     nr=new['actors'][r];self.assertEqual(nr.get('costume'),oldr.get('costume'))
     for k in ('root','neck','spine','drop'):
      if k in oldr:self.assertEqual(nr[k][0][1:],oldr[k][-1][1:])
     for s,foot in oldr['feet'].items():
      for pos1,pos2 in zip(foot[-1][1:],nr['feet'][s][0][1:]):self.assertAlmostEqual(pos1,pos2,places=4)
     for s,h in oldr.get('hands',{}).items():
      self.assertEqual(nr['hands'][s]['keys'][0][1:],h['keys'][-1][1:])
    for n,p in old['props'].items():self.assertEqual(new['props'][n]['transform'][0][1:],p['transform'][-1][1:])
    self.assertNotIn('contest_correction_leaf',new['props'])
if __name__=='__main__':unittest.main()
