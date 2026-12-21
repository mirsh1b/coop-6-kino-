"""Role-limited 15–34s lenses, authorized route only, continuity to live-independent insert."""
from pathlib import Path
import json,sys,unittest
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT),str(ROOT/'tools/art_units')]
from server.campaign import Campaign
from server.rules import initial_world
from server.media import MediaAccess
def route_to(c,stop,recipe):
 w=initial_world();sid=c.start;choices=json.loads((ROOT/'story/tests/routes'/f'{recipe}.json').read_bytes());clock=0
 while sid!=stop:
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
class Quay(unittest.TestCase):
 def test_both_ordinary_grants(self):
  c=Campaign.from_disk(ROOT);s='E06.S05';med=MediaAccess(ROOT/'assets');w,_=route_to(c,s,'a')
  for who,i in [('denis',7),('vera',8)]:
   med.begin(who,(s,who));rows=c.project(s,who,w,{},lambda p:med.issue(who,p),lambda p:med.cache_key(who,p))
   shots=[q for q in rows['shots']if not q.get('alternate')]
   self.assertEqual([(q['atMs'],q['durationMs'])for q in shots],[(0,15000),(15000,19000),(34000,6000)])
   self.assertEqual(shots[1]['id'],f'E06.S05.P{i:02}')
   self.assertEqual(shots[2]['id'],f'E06.S05.P{i+2:02}')
   art=shots[1]['visual'];url=art['clipUrl'];key=url.rsplit('/',1)[1]
   self.assertEqual(med.resolve(who,key).name,f'e06_quay_p{i:02}_r3.json');self.assertIsNone(med.resolve('vera' if who=='denis'else 'denis',key))
   self.assertEqual(med.resolve(who,art['dressing']['modelUrl'].rsplit('/',1)[1]).name,'e06_quay_outbox.glb')
 def test_end_to_latest_insert_without_visible_reset(self):
  for i in [7,8]:
   def read(p):return json.loads((ROOT/'assets/visual/clips'/p).read_bytes())
   before=read(f'e06_quay_p{i:02}_r3.json');after=read(f'e06_s05_p{i+2:02}_transit.json')
   for role,b in after['actors'].items():
    a=before['actors'][role]
    for k in ('root','neck','spine','elevation'):
     if k in b:self.assertEqual(a[k][-1][1:],b[k][0][1:])
    for side in ['r','l']:
     self.assertEqual(a['feet'][side][-1][1:],b['feet'][side][0][1:])
     for k in ('keys','grip'):self.assertEqual(a['hands'][side][k][-1][1:],b['hands'][side][k][0][1:])
   self.assertEqual(before['props']['municipal_launch']['transform'][-1][1:],after['props']['municipal_launch']['transform'][0][1:])
   for a,b in zip(before['props']['folded_blanket']['holdChain'],after['props']['folded_blanket']['holdChain']):
    self.assertEqual(a['weight'][-1][1:],b['weight'][0][1:]);self.assertEqual(a['offset'],b['offset'])
if __name__=='__main__':unittest.main()
