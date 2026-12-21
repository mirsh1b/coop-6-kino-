"""Representative E07.S04 path and physical continuity. No live A/V acceptance."""
import json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT)]
from server.campaign import Campaign
from server.media import MediaAccess
def route(c,s):
 w=__import__('server.rules',fromlist=['initial_world']).initial_world();p=c.start;choices=json.loads((ROOT/'story/tests/routes/a.json').read_bytes());clock=0
 while p!=s:
  w['visited'].append(p);q=c.scenes[p];old=dict(w['actors']);d=q.get('decision');a={}
  if d:
   first='vera'if d.get('order')=='veraFirst'else 'denis';a=choices[d['key']]
   for seat in ('denis','vera'):
    pending={first:a[first]}if d.get('order','parallel')!='parallel' and seat!=first else {}
    assert a[seat] in {v['id']for v in c.options(p,seat,w,pending,lambda z:z)['options']}
  clock+=q['durationMs'];n=c.transition(p,w,a)
  if d:w['history'][d['key']]={'scene':p,'answers':a,'actors':old,'next':n,'atMs':clock}
  p=n
 return w,clock
class Receipt(unittest.TestCase):
 def test_both_r1_projections(self):
  c=Campaign.from_disk(ROOT);s='E07.S04';w,t=route(c,s);self.assertEqual(t,1889000);med=MediaAccess(ROOT/'assets')
  for who,indices in [('denis',[1,5,7]),('vera',[2,6,8])]:
   med.begin(who,(s,who));rows=c.project(s,who,w,{},lambda p:med.issue(who,p),lambda p:med.cache_key(who,p));shots=[x for x in rows['shots']if x['cameraId']==who]
   self.assertEqual([(x['atMs'],x['durationMs'])for x in shots],[(0,24000),(24000,15000),(39000,14000)])
   for idx,x in zip(indices,shots):
    self.assertEqual(x['id'],f'E07.S04.P{idx:02}');self.assertEqual(x['frame'],'bodycam');v=x['visual']
    for url,n in [(v['modelUrl'],'e07_civic_link.glb'),(v['dressing']['modelUrl'],'e07_receipt_review.glb'),(v['clipUrl'],f'e07_receipt_p{idx:02}.json')]:
     tag=url.rsplit('/',1)[1];self.assertEqual(med.resolve(who,tag).name,n);self.assertIsNone(med.resolve('vera'if who=='denis'else 'denis',tag))
 def test_world_state_has_one_performance(self):
  def read(n):return json.loads((ROOT/f'assets/visual/clips/e07_receipt_p{n:02}.json').read_bytes())
  for i,j in [(1,2),(5,6),(7,8)]:
   l,r=read(i),read(j);self.assertNotEqual(l['camera'],r['camera']);self.assertEqual(l['actors'],r['actors']);self.assertEqual(l['props'],r['props'])
  for i,j in [(1,5),(2,6),(5,7),(6,8)]:
   b,e=read(i),read(j);self.assertEqual(b['camera'][-1][1:],e['camera'][0][1:])
   for name,v in b['actors'].items():
    k=e['actors'][name]
    for key in ('root','neck','spine','drop','elevation'):self.assertEqual(v[key][-1][1:],k[key][0][1:])
    for side in ('r','l'):
     self.assertEqual(v['feet'][side][-1][1:],k['feet'][side][0][1:])
     if side in v['hands']:
      for key in ('keys','grip'):self.assertEqual(v['hands'][side][key][-1][1:],k['hands'][side][key][0][1:])
   for name,v in b['props'].items():
    for key,j in v.items():self.assertEqual(j[-1][1:],e['props'][name][key][0][1:])
if __name__=='__main__':unittest.main()
