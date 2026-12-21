"""E05.S03 two role tickets on legal routes; frame/prop continuity, not motion or sound acceptance."""
from pathlib import Path
import math,json,sys,unittest
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT),str(ROOT/'tools/art_units')]
from story.tests.test_e05_witness_release import route
from server.campaign import Campaign
from server.media import MediaAccess
from e05_review_motion import make,at
class Review(unittest.TestCase):
 def test_private_grants(self):
  c=Campaign.from_disk(ROOT);pairs=[{'denis':d,'vera':v}for d in ('D1','D2')for v in ('V1','V2')];seen=set()
  for a in pairs:
   for b in pairs:
    w,t=route(c,'a',{'E05.C01':a,'E05.C02':b});med=MediaAccess(ROOT/'assets')
    for who,n in [('denis',7),('vera',8)]:
     med.begin(who,(str(a)+str(b),'E05.S03',who));shots=[x for x in c.project('E05.S03',who,w,{},lambda p:med.issue(who,p),lambda p:med.cache_key(who,p))['shots']if not x.get('alternate')]
     seen.add(shots[0]['id']);self.assertEqual([(x['atMs'],x['durationMs'])for x in shots[1:]],[(17000,16000),(33000,13000)])
     for q,i,phase in zip(shots[1:],[n,n+2],['cart','help']):
      self.assertEqual(q['id'],'E05.S03.P%02d'%i);v=q['visual']
      for url,end in [(v['clipUrl'],'e05_review_p%02d.json'%i),(v['dressing']['modelUrl'],'e05_review_%s_%s.glb'%(phase,who[0]))]:
       ticket=url.rsplit('/',1)[1];asset=med.resolve(who,ticket);self.assertEqual(asset.name,end);self.assertTrue(asset.is_file());self.assertIsNone(med.resolve('vera'if who=='denis'else 'denis',ticket))
  self.assertEqual(len(seen),6)
 def test_anchors_and_cart(self):
  tab,cs=make(ROOT);idx=json.loads((ROOT/'art/units/E05.json').read_bytes())['shots'];self.assertEqual(tab['shots'],{k:idx[k]for k in tab['shots']})
  for p,o in cs.items():self.assertEqual(o,json.loads((ROOT/p).read_bytes()))
  def clip(p):return json.loads((ROOT/'assets/visual/clips'/p).read_bytes())
  old=clip('e05_witness_p01_r1.json');x=[clip('e05_review_p%02d.json'%i)for i in [7,8,9,10]]
  for a,b in [(old,x[0]),(old,x[1]),(x[0],x[2]),(x[1],x[3])]:
   for name,h in a['actors'].items():
    for k in ('root','neck','spine','drop'):self.assertEqual(h[k][-1][1:],b['actors'][name][k][0][1:])
    for s in ('l','r'):self.assertEqual(h['feet'][s][-1][1:],b['actors'][name]['feet'][s][0][1:])
  for a,b in [(x[0],x[1]),(x[2],x[3])]:
   self.assertEqual(a['actors'],b['actors']);self.assertNotEqual(a['camera'],b['camera'])
   for i in range(a['duration']*12+1):
    t=i/12;p=a['props'];y=at(p['review_trolley']['transform'],t)[1]
    self.assertTrue(math.isclose(at(p['review_blue_case']['transform'],t)[1],y,abs_tol=1e-6));self.assertTrue(math.isclose(at(p['review_blue_lid']['transform'],t)[1],y+.12,abs_tol=1e-6))
    for j in range(4):self.assertTrue(math.isclose(math.radians(at(p['review_wheel_%d'%j]['transform'],t)[3])*.084,.30-y,abs_tol=2e-6))
  for who,v in {'denis':[3.24,-.22,-146],'vera':[2.31,-.56,59],'archivist':[3.61,.71,-128]}.items():self.assertEqual(x[-1]['actors'][who]['root'][-1][1:],v)
if __name__=='__main__':unittest.main()
