"""One real ending stays A, others remain independent; no death is undone by an authored clip."""
from pathlib import Path
from copy import deepcopy
import json,sys,unittest
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT)]
from server.campaign import Campaign
from server.media import MediaAccess
from story.tests.test_e07_receipt_review import route
class EndTest(unittest.TestCase):
 def test_a_ordinary_pair_and_actual_outcomes(self):
  c=Campaign.from_disk(ROOT);s='E10.S05';w,t=route(c,s);self.assertEqual(t,2611500)
  next=c.transition(s,w,{'denis':'D2','vera':'V1'});self.assertEqual(next,'E10.S06A')
  end,time=route(c,'E10.S07');self.assertEqual(time,2652000);self.assertEqual(end['visited'][-1],next);self.assertEqual(end['flags']['ending'],'A')
  for who,indices,picks in [('denis',(1,3,7),1),('vera',(2,4,8),2)]:
   med=MediaAccess(ROOT/'assets')
   for scene,field,expected,g in [(s,'s05',[(0,13000),(13000,9000),(22000,6500)],indices),(next,'s06a',[(0,12000)],(picks,))]:
    med.begin(who,(scene,who));p=c.project(scene,who,w,{},lambda p:med.issue(who,p),lambda p:med.cache_key(who,p));self.assertEqual([(x['atMs'],x['durationMs'])for x in p['shots']],expected)
    for x,n in zip(p['shots'],g):
     self.assertIn(x['id'],[f'{scene}.P{n:02}']);v=x['visual'];self.assertNotIn('portraits',v);tok=v['clipUrl'].rsplit('/',1)[1]
     self.assertEqual(med.resolve(who,tok).name,f'e10_clean_{field}p{n:02}.json');self.assertIsNone(med.resolve('vera' if who=='denis'else 'denis',tok))
  cat=json.loads((ROOT/'tools/art_units/e10_clean_layer_map.json').read_bytes())['shots'];self.assertFalse(any(k.startswith(('E10.S06B','E10.S06C','E10.S06D','E10.PR'))for k in cat))
 def test_actual_death_reassignment_excluded_from_stage(self):
  c=Campaign.from_disk(ROOT);w,_=route(c,'E10.S05');w=deepcopy(w);self.assertEqual(c.transition('E10.S05',w,{'denis':'D2','vera':'V1'}),'E10.S06A');w['status']['denis']='dead';w['actors']['denis']='timur'
  p=c.project('E10.S06A','vera',w,{},lambda p:p,lambda p:p)
  self.assertNotIn('denis',{q.get('speaker')for q in p['cues']});self.assertIn('timur',{q.get('speaker')for q in p['cues']})
  self.assertNotIn('denis',{q['role']for q in p['shots'][0]['visual']['cast']})
 def test_visual_continuity_and_non_destructive_approval(self):
  def read(scene,n):return json.loads((ROOT/f'assets/visual/clips/e10_clean_{scene}p{n:02}.json').read_bytes())
  for i,j in [(1,3),(2,4),(3,7),(4,8),(7,1),(8,2)]:
   a=read('s05',i);b=read('s05'if i<7 else 's06a',j);self.assertEqual(a['camera'][-1][1:],b['camera'][0][1:])
   self.assertNotIn('contest_correction_leaf',a['props'])
   for role,o in a['actors'].items():
    p=b['actors'][role]
    for k in ('root','neck','spine','drop'):self.assertEqual(o[k][-1][1:],p[k][0][1:])
    for s,foot in o['feet'].items():self.assertEqual(foot[-1][1:],p['feet'][s][0][1:])
   for key,q in a['props'].items():self.assertEqual(q['transform'][-1][1:],b['props'][key]['transform'][0][1:])
  idx=json.loads((ROOT/'art/units/E10.json').read_bytes())['shots']
  for i,q in [(1,5),(2,6)]:
   prior=idx.get(f'E10.S04.P{q:02}')
   if not prior:continue
   source=json.loads((ROOT/prior['clip']).read_bytes());entry=read('s05',i)
   for who in ('denis','vera','major'):
    before,after=source['actors'][who],entry['actors'][who]
    self.assertEqual(before['root'][-1][1:],after['root'][0][1:])
    for side,k in before['feet'].items():
     for x,y in zip(k[-1][1:],after['feet'][side][0][1:]):self.assertLess(abs(x-y),.000011)
   archivist=entry['actors']['archivist']
   prev=source['actors']['archivist']['root'][-1][1:]
   if prev[0]>1.0:
    self.assertLess(abs(archivist['root'][0][1]+.42),.001)
    for h in archivist.get('hands',{}).values():self.assertLess(abs(h['keys'][0][1]+.42),.4)
  a=read('s06a',1)
  self.assertEqual(a['props']['contest_source_leaf']['transform'][0][1:],a['props']['contest_source_leaf']['transform'][-1][1:])
  self.assertNotEqual(a['props']['contest_correction_leaf']['transform'][0][1:],a['props']['contest_correction_leaf']['transform'][-1][1:])
if __name__=='__main__':unittest.main()
