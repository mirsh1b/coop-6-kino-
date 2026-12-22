"""Both roles earn separate posts through real C03 answers. Do not copy
computer-accessible staff paperwork from either room to the partner's media."""
from pathlib import Path
import json,sys,unittest
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT)]
from server.campaign import Campaign
from server.media import MediaAccess
from tools.qa.checkpoint_preflight import _prefix
class SplitPosts(unittest.TestCase):
 def setUp(self):
  self.c=Campaign.from_disk(ROOT);self.s='E06.S05'
 def test_reachable_both_posts_and_unchanged_common_cuts(self):
  for d,v,injured,variant,phones in [('D2','V2','denis','R1',(3,4)),('D3','V2','vera','R2',(5,6)),('D1','V1',None,'R3',(7,8))]:
   route=json.loads((ROOT/'story/tests/routes/a.json').read_bytes());route['E06.C03']={'denis':d,'vera':v};world,_,_=_prefix(self.c,route,self.s)
   self.assertEqual(world['flags'].get('med.first'),injured)
   access=MediaAccess(ROOT/'assets')
   for k,(role,num) in enumerate(zip(('denis','vera'),phones)):
    other='vera' if role=='denis'else 'denis';access.begin(role,(self.s,role))
    state=self.c.project(self.s,role,world,{},lambda p:access.issue(role,p),lambda p:access.cache_key(role,p))
    shots=[q for q in state['shots']if not q.get('alternate')]
    self.assertEqual([(q['atMs'],q['durationMs'])for q in shots],[(0,15000),(15000,19000),(34000,6000)])
    self.assertEqual([q['id'] for q in shots],[self.s+f'.P{k+1:02}',self.s+f'.P{num:02}',self.s+f'.P{k+9:02}'])
    a=shots[1]['visual'];url=a['clipUrl'];token=url.rsplit('/',1)[1]
    path=access.resolve(role,token);self.assertIsNone(access.resolve(other,token))
    if variant=='R3':self.assertEqual(path.name,f'e06_quay_p{num:02}_r3.json');continue
    self.assertEqual(path.name,f'e06_split_p{num:02}.json');clip=json.loads(path.read_bytes());self.assertNotIn(other,clip['actors'])
    # The field view uses the mounted service district (E06.S05.P04/P05);
    # the partner's private return room and its model ticket remain separate.
    ass=role==injured;expected=('e06_return_room_'+role[0]+'.glb' if ass else 'e06_shelter_district.glb')
    model_ticket=a['modelUrl'].rsplit('/',1)[1]
    self.assertEqual(access.resolve(role,model_ticket).name,expected)
    self.assertIsNone(access.resolve(other,model_ticket))
    self.assertEqual(access.resolve(role,a['dressing']['modelUrl'].rsplit('/',1)[1]).name,
                     'e06_return_'+(role[0] if ass else 'field')+'.glb')
    self.assertEqual(clip['duration'],19)
    if ass:
     prop=clip['props']['return_wrist_cuff' if role=='denis' else 'return_shoulder_wrap']['worn']
     self.assertEqual((prop['actor'],prop['bone']),(role,'lowerarm_r' if role=='denis'else 'upperarm_l'))
    else:self.assertEqual(set(clip['props']),{'relief_satchel'})
 def test_closed_variants(self):
  source=json.loads((ROOT/'tools/art_units/e06_split_map.json').read_bytes())['shots'];self.assertEqual(len(source),4)
  for n in range(3,7):
   s=source[self.s+f'.P{n:02}'];self.assertTrue(s['variantOnly']);self.assertEqual(set(s['performances']),{'R1' if n<5 else 'R2'})
   self.assertNotIn('clip',s);self.assertNotIn('lite',s)
if __name__=='__main__':unittest.main()
