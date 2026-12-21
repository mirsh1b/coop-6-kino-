"""Field / HQ role separation, prepared alternate assets and native projection."""
import sys,json,unittest
from pathlib import Path
from copy import deepcopy
OWN=Path(__file__).resolve().parents[2];SRC=Path(sys.argv.pop(1)).resolve() if len(sys.argv)>1 and not sys.argv[1].startswith('-') else OWN
sys.path[:0]=[str(SRC),str(SRC/'tools/qa'),str(OWN/'tools/release')]
import server
server.__path__=[str(OWN/'server'),str(SRC/'server')]
from server.campaign import Campaign
from server.rules import StoryError
from server.receipt_desk import field_desk
from checkpoint_preflight import _prefix
from candidate import published_visual_media
def load(path):return json.loads(path.read_bytes())
def sh(n):return f'E07.S04.P{n:02}'
class Field(unittest.TestCase):
 def setUp(self):
  self.c=Campaign.from_disk(SRC);self.book=load(OWN/'art/units/E07.json')['shots'];self.c.visual=dict(self.c.visual)
  self.c.visual.update({sh(n):self.book[sh(n)] for n in range(1,9)})
 def test_native(self):
  for recipe,n,remote in [('a',1,False),('c',3,False),('k4b',3,False),('h1',1,True),('d',3,True)]:
   w,_,_=_prefix(self.c,load(SRC/f'story/tests/routes/{recipe}.json'),'E07.S04')
   for role in ['denis','vera']:
    v=self.c.project('E07.S04',role,w,{},lambda x:x);self.assertNotIn('remoteDeskPartner',str(v))
    rows=[r for r in v['shots'] if r['cameraId']==role]
    if remote and role=='denis':
     self.assertFalse(rows);self.assertEqual(sum(r['durationMs'] for r in v['shots'] if r['cameraId']=='hq-timur'),v['durationMs']);continue
    for r,j in zip(rows,[n+(role=='vera'),5+(role=='vera'),7+(role=='vera')]):
     self.assertEqual(r['id'],sh(j));vis=r['visual'];self.assertEqual(vis['clipUrl'],f"assets/visual/clips/e07_receipt_{'solo' if remote else 'p'}{j:02}.json")
     self.assertEqual({a['role'] for a in vis['cast']},{role} if remote else {'denis','vera'})
    self.assertEqual(len(rows),3)
 def test_both_remote_directions_and_package(self):
  refs,_=published_visual_media({'shots':{sh(n):self.book[sh(n)] for n in range(1,9)}},[])
  for n in range(1,9):
   base=self.book[sh(n)];role='denis' if n%2 else 'vera';other='vera' if n%2 else 'denis'
   raw=next(x for x in self.c.scenes['E07.S04']['shots'] if x['id']==sh(n))
   b=self.c._performance(base,raw);p=base['remoteDeskPartner'];self.assertIn(p,refs)
   self.assertIs(field_desk(b,raw,{'status':{other:'healthy'}}),b)
   for state in ['dead','wounded']:
    alt=field_desk(b,raw,{'status':{other:state}});self.assertEqual(alt['clip'],p);self.assertEqual([x['role'] for x in alt['cast']],[role])
   fake={**b,'remoteDeskPartner':'assets/visual/clips/arbitrary.json'}
   with self.assertRaises(StoryError):field_desk(fake,raw,{})
   with self.assertRaises(ValueError):published_visual_media({'shots':{sh(n):fake}},[])
   c=load(OWN/p);self.assertEqual(set(c['actors']),{role});self.assertEqual({i[0] for i in [c['camera'][0],c['camera'][-1]]},{0,c['duration']})
   held='receipt_sleeve' if role=='denis' else 'receipt_pencil';self.assertEqual(len(set(tuple(r[1:]) for r in c['props'][held]['transform'])),1)
   for prop in c['props'].values():
    for k in ['held','worn']:
     if k in prop:self.assertIn(prop[k]['actor'],c['actors'])
    for h in prop.get('holdChain',[]):self.assertIn(h['actor'],c['actors'])
  for a,b in [(1,5),(2,6),(3,5),(4,6),(5,7),(6,8)]:
   left=load(OWN/self.book[sh(a)]['remoteDeskPartner']);right=load(OWN/self.book[sh(b)]['remoteDeskPartner'])
   self.assertEqual(left['camera'][-1][1:],right['camera'][0][1:])
if __name__=='__main__':unittest.main()
