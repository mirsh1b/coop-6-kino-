"""First ordinary E05 branch: actual authorized host path, plus physical continuity.
No assertion here closes motion/audio QA for either client."""
from pathlib import Path
import math,json,sys,unittest
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT),str(ROOT/'tools/art_units')]
from server.campaign import Campaign
from server.rules import initial_world
from server.media import MediaAccess
from e05_witness_perform import make,at
from e05_witness_set import INK,DRAW
def route(c,name,repl=None):
 w=initial_world();sid=c.start;choices=json.loads((ROOT/'story/tests/routes'/f'{name}.json').read_bytes());clock=0
 choices.update(repl or {})
 while sid!='E05.S03':
  w['visited'].append(sid);s=c.scenes[sid];old=dict(w['actors']);d=s.get('decision');a={}
  if d:
   a=choices[d['key']];first='vera' if d.get('order')=='veraFirst' else 'denis'
   for seat in ('denis','vera'):
    pending={first:a[first]} if d.get('order','parallel')!='parallel' and seat!=first else {}
    assert a[seat] in {q['id']for q in c.options(sid,seat,w,pending,lambda p:p)['options']}
  clock+=s['durationMs'];n=c.transition(sid,w,a)
  if d:w['history'][d['key']]={'scene':sid,'answers':a,'actors':old,'next':n,'atMs':clock}
  sid=n
 return w,clock
class Witness(unittest.TestCase):
 def test_legal_production_grants(self):
  c=Campaign.from_disk(ROOT);seen=set();sid='E05.S03'
  pairs=[{'denis':d,'vera':v} for d in ('D1','D2') for v in ('V1','V2')]
  for i,(before,after) in enumerate((a,b)for a in pairs for b in pairs):
   name='a';w,clock=route(c,name,{'E05.C01':before,'E05.C02':after});m=MediaAccess(ROOT/'assets')
   if name=='a':self.assertEqual(clock,1064000)
   for who,id in [('denis',1),('vera',2)]:
    other='vera' if who=='denis'else 'denis';m.begin(who,(name,sid,who));v=c.project(sid,who,w,{},lambda p:m.issue(who,p),lambda p:m.cache_key(who,p));s=[q for q in v['shots']if not q.get('alternate')];self.assertEqual([(t['atMs'],t['durationMs'])for t in s],[(0,17000),(17000,16000),(33000,13000)]);start=s[0];seen.add(start['id']);art=start.get('visual',{})
    if start['id']!='E05.S03.P%02d'%id:
     if 'dressing'in art:self.assertNotIn('e05_witness_',m.resolve(who,art['dressing']['modelUrl'].rsplit('/',1)[1]).name)
     continue
    for url,end in [(art['modelUrl'],'e05_reading.glb'),(art['dressing']['modelUrl'],'e05_witness_'+who[0]+'.glb'),(art['clipUrl'],'e05_witness_p%02d_r1.json'%id)]:
     key=url.rsplit('/',1)[1];z=m.resolve(who,key);self.assertIsNotNone(z);self.assertEqual(z.name,end);self.assertTrue(z.is_file());self.assertIsNone(m.resolve(other,key))
  self.assertEqual(len(seen),6,'all three legal productions, two distinct seats')
 def test_actual_props_glued_to_last_frame_and_signature_has_writing_tip(self):
  table,fold=make(ROOT);idx=json.loads((ROOT/'art/units/E05.json').read_bytes())['shots'];self.assertEqual(table['shots'],{k:idx[k]for k in table['shots']});pr=ROOT/'assets/visual/clips';p=None
  for path,d in fold.items():
   self.assertEqual(d,json.loads((ROOT/path).read_bytes()));p=d['props'];self.assertEqual(d['duration'],17)
   for prev in ('improv','suspect','clean','neutral'):
    o=json.loads((pr/('e05_ledger_end_'+prev+'_21.json')).read_bytes())
    for name in d['actors']:
     for k in ('root','neck','spine'):self.assertEqual(d['actors'][name][k][0][1:],o['actors'][name][k][-1][1:])
     for foot in ('l','r'):self.assertEqual(d['actors'][name]['feet'][foot][0][1:],o['actors'][name]['feet'][foot][-1][1:])
  dr,pp,pen=(p['witness_'+id]['transform']for id in ['drawer','original','pen'])
  for i in range(48):
   t=i/10;q=at(dr,t);v=at(pp,t);self.assertAlmostEqual(q[0]-.001,v[0],places=5);self.assertAlmostEqual(q[1]+.015,v[1],places=5)
  self.assertLess(at(dr,4.0)[1],DRAW[1]-.15);self.assertEqual(at(dr,8)[:3],list(DRAW))
  for i in range(9):
   t=p['witness_ink_%02d'%i]['transform'];begin,end=t[1][0],t[2][0];px,py=INK[i];qx,qy=INK[i+1]
   for ts in (begin,(begin+end)/2,end):
    n=at(pen,ts);mark=at(t,ts);self.assertLess(math.dist(n[:3],(mark[0]+(qx-px)*mark[6],mark[1]+(qy-py)*mark[6],mark[2])),.00001)
if __name__=='__main__':unittest.main()
