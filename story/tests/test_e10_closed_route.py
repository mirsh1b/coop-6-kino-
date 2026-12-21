"""Existing W path in the real campaign; no live QA claim."""
from pathlib import Path
import json,sys,unittest
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT)]
from server.campaign import Campaign
from server.rules import initial_world
from server.media import MediaAccess
def path(c,checked):
 w=initial_world();sid=c.start;choices=json.loads((ROOT/'story/tests/routes'/('a.json' if checked else 'b.json')).read_bytes());total=0
 for n in range(90):
  if sid=='E10.S05':return w,total
  w['visited'].append(sid);s=c.scenes[sid];old=dict(w['actors']);d=s.get('decision');a={}
  if d:
   a=choices[d['key']];first='vera' if d.get('order')=='veraFirst' else 'denis'
   for seat in ('denis','vera'):
    pending={first:a[first]} if d.get('order','parallel')!='parallel' and seat!=first else {}
    assert a[seat] in {q['id']for q in c.options(sid,seat,w,pending,lambda p:p)['options']}
  total+=s['durationMs'];new=c.transition(sid,w,a)
  if d:w['history'][d['key']]={'scene':sid,'answers':a,'actors':old,'next':new,'atMs':total}
  sid=new
 raise AssertionError('E10.S05 unreachable')
class ClosedRoute(unittest.TestCase):
 def test_both_legal_views_and_scope(self):
  c=Campaign.from_disk(ROOT);s='E10.S05'
  for checked in [False,True]:
   w,t=path(c,checked);self.assertEqual(w['flags']['map.checked'],checked);self.assertEqual(t,2611500)
   for who,id in [('denis',5),('vera',6)]:
    med=MediaAccess(ROOT/'assets');other='vera'if who=='denis'else 'denis';med.begin(who,(s,who))
    p=c.project(s,who,w,{},lambda x:med.issue(who,x),lambda x:med.cache_key(who,x))
    self.assertEqual([(x['atMs'],x['durationMs'])for x in p['shots']],[(0,13000),(13000,9000),(22000,6500)])
    q=p['shots'][1];self.assertEqual(q['id'],f'E10.S05.P{id-(2 if checked else 0):02}')
    v=q['visual'];self.assertNotIn('portraits',v)
    key=v['clipUrl'].rsplit('/',1)[1]
    self.assertEqual(med.resolve(who,key).name,f'e10_clean_s05p{id-2:02}.json'if checked else f'e10_closed_p{id:02}.json')
    self.assertIsNone(med.resolve(other,key))
    if not checked:
     self.assertIn('adulta',{a['role']for a in v['cast']})
     d=v['dressing']['modelUrl'].rsplit('/',1)[1];self.assertEqual(med.resolve(who,d).name,'e10_closed_route.glb');self.assertIsNone(med.resolve(other,d))
 def test_exact_picture_and_prop_seams(self):
  def read(name):return json.loads((ROOT/'assets/visual/clips'/f'{name}.json').read_bytes())
  views=[read(f'e10_closed_p{n:02}')for n in (5,6)]
  self.assertNotEqual(views[0]['camera'],views[1]['camera'])
  for field in ('actors','props'):self.assertEqual(views[0][field],views[1][field])
  for i,q in enumerate(views):
   begin,end=(read(f'e10_clean_s05p{j+i:02}')for j in (1,7))
   for common,incoming in [(begin,True),(end,False)]:
    k,j=(-1,0)if incoming else(0,-1)
    self.assertEqual(common['camera'][k][1:],q['camera'][j][1:])
    for who,a in common['actors'].items():
     b=q['actors'][who]
     for f in ('root','neck','spine','drop'):self.assertEqual(a[f][k][1:],b[f][j][1:])
     for foot,track in a['feet'].items():self.assertEqual(track[k][1:],b['feet'][foot][j][1:])
     for side,h in a.get('hands',{}).items():
      for f in ('keys','grip'):self.assertEqual(h[f][k][1:],b['hands'][side][f][j][1:])
    for name,p in common['props'].items():self.assertEqual(p['transform'][k][1:],q['props'][name]['transform'][j][1:])
   self.assertNotIn('contest_correction_leaf',q['props'])
if __name__=='__main__':unittest.main()
