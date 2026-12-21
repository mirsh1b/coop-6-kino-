"""Actual host grants on two legal routes, plus interval/cast invariant and availability metadata.
These tests do not certify natural-speed visual or auditory quality."""
from pathlib import Path
import math,json,sys,unittest
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'tools/art_units'))
from server.campaign import Campaign
from server.rules import initial_world
from server.media import MediaAccess
from e02_carbon_insert import make,at
class SharedInsert(unittest.TestCase):
 def setUp(self):self.c=Campaign.from_disk(ROOT)
 def legal_cut(self,name):
  c=self.c;w=initial_world();sid=c.start;route=json.loads((ROOT/'story/tests/routes'/f'{name}.json').read_bytes());clock=0
  while sid!='E02.S05':
   w['visited'].append(sid);s=c.scenes[sid];old=dict(w['actors']);d=s.get('decision');a={}
   if d:
    a=route[d['key']];first='vera' if d.get('order')=='veraFirst' else 'denis'
    for seat in ('denis','vera'):
     pending={first:a[first]} if d.get('order','parallel')!='parallel' and seat!=first else {}
     self.assertIn(a[seat],{q['id'] for q in c.options(sid,seat,w,pending,lambda p:p)['options']})
   clock+=s['durationMs'];n=c.transition(sid,w,a)
   if d:w['history'][d['key']]={'scene':sid,'answers':a,'actors':old,'next':n,'atMs':clock}
   sid=n
  return w
 def test_two_real_paths_both_seats_only_their_ink(self):
  c=self.c
  for recipe,firsts in [('a',(1,2)),('k2b',(3,4))]:
   w=self.legal_cut(recipe);m=MediaAccess(ROOT/'assets')
   for role,index,first,other in [('denis',5,firsts[0],'vera'),('vera',6,firsts[1],'denis')]:
    m.begin(role,('E02','E02.S05',recipe,role));v=c.project('E02.S05',role,w,{},lambda p:m.issue(role,p),lambda p:m.cache_key(role,p));s=[q for q in v['shots'] if not q.get('alternate')]
    self.assertEqual([(t['id'],t['atMs'],t['durationMs'])for t in s],[('E02.S05.P0'+str(first),0,19000),('E02.S05.P0'+str(index),19000,8000)])
    out=s[-1]['visual'];self.assertNotIn('performances',out);self.assertEqual({q['role'] for q in out['cast']},{'denis','vera'})
    for url,end in [(out['modelUrl'],'e02_intake_bay.glb'),(out['dressing']['modelUrl'],'e02_s05_copy_'+role[0]+'.glb'),(out['clipUrl'],'e02_carbon_p0'+str(index)+'.json')]:
     tok=url.rsplit('/',1)[1];z=m.resolve(role,tok);self.assertIsNotNone(z);self.assertEqual(z.name,end);self.assertTrue(z.is_file());self.assertIsNone(m.resolve(other,tok))
 def test_actual_folder_carbon_and_pencil_support_and_reproducibility(self):
  table,re=make(ROOT);idx=json.loads((ROOT/'art/units/E02.json').read_bytes())['shots'];self.assertEqual(table['shots'],{k:idx[k] for k in table['shots']})
  for p,c in re.items():self.assertEqual(c,json.loads((ROOT/p).read_bytes()))
  c=next(iter(re.values()));p=c['props'];f=at(p['s05_folder']['transform'],8);s=at(p['s05_carbon']['transform'],8);height=s[2]-f[2];angle=math.radians(s[3]);bottom=height-.001
  # The left edge is flat; at its two y extremities the paper's underside contacts the cellulose and rounded pencil.
  self.assertLess(abs(bottom-.067*math.sin(angle)-.0095),.0004);self.assertLess(abs(bottom+.067*math.sin(angle)-.0165),.0004)
  self.assertLess(abs(f[2]-.0145-.9635),.0003)
  # Visible direction never jumps backward during release from the damp sleeve.
  q=p['s05_carbon']['transform'];ys=[at(q,n/100)[1] for n in range(192,390)]
  self.assertTrue(all(b<=a+.00015 for a,b in zip(ys,ys[1:])))
if __name__=='__main__':unittest.main()
