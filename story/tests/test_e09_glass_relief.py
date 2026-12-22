"""E09.S04 approved ordinary shooting score, grammar and distinct media tickets."""
from pathlib import Path
import json,sys,unittest
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT)]
from server.campaign import Campaign
from server.media import MediaAccess
from story.tests.test_e07_receipt_review import route
class Glass(unittest.TestCase):
 def test_a_current_camera_and_private_radio_unchanged(self):
  c=Campaign.from_disk(ROOT);s='E09.S04';w,t=route(c,s);self.assertEqual(t,2358000)
  for who,indices,code in [('denis',(1,5,15),'Q018'),('vera',(2,6,16),'Q019')]:
   med=MediaAccess(ROOT/'assets');med.begin(who,(s,who));p=c.project(s,who,w,{},lambda p:med.issue(who,p),lambda p:med.cache_key(who,p))
   self.assertEqual([(x['atMs'],x['durationMs'])for x in p['shots']],[(0,20000),(20000,16000),(36000,16000)])
   qs=[x for x in p['cues']if x['atMs']==23800];self.assertEqual([(x['id'].rsplit('.',1)[1],x['bus'])for x in qs],[(code,'radio')])
   for x,n,var in zip(p['shots'],indices,('ID','A','ID')):
    self.assertEqual(x['id'],f'E09.S04.P{n:02}');self.assertEqual(x['variant'],var);v=x['visual']
    clip_name='e09_glass_open_d.json' if n==1 else f'e09_glass_p{n:02}.json'
    for url,name in [(v['clipUrl'],clip_name),(v['dressing']['modelUrl'],f'e09_glass_relief_{who[0]}.glb')]:
     ticket=url.rsplit('/',1)[1];self.assertEqual(med.resolve(who,ticket).name,name);self.assertIsNone(med.resolve('vera'if who=='denis'else 'denis',ticket))
 def test_source_pose_and_issued_portrait(self):
  idx=json.loads((ROOT/'art/units/E09.json').read_bytes())['shots']
  def rd(p):return json.loads((ROOT/p).read_bytes())
  for i,q in [(1,9),(2,10)]:
   beginning=idx[f'E09.S04.P{i:02}'];previous=idx[f'E09.S03.P{q:02}'];a=rd(beginning['performances']['ID']['clip']);b=rd(previous['clip'])
   self.assertEqual(a['camera'][0][1:],b['camera'][-1][1:])
   self.assertEqual(beginning.get('portraits'),previous.get('portraits'))
   for who in ('denis','vera','older','adultb','archivist'):
    src=b['actors'][who];dst=a['actors'][who]
    for k in ('root','neck','spine','drop'):
     if k in src:self.assertEqual(dst[k][0][1:],src[k][-1][1:])
    for side,k in src['feet'].items():self.assertEqual(dst['feet'][side][0][1:],k[-1][1:])
   for name in ('transfer_folio','receipt_book','folded_pavel_note'):
    src=b['props'][name];dst=a['props'][name]
    for k in ('transform','visible'):
     if k in src:self.assertEqual(dst[k][0][1:],src[k][-1][1:])
   if i==1:self.assertNotIn('p09_timestamp_card',a['props'])
   if i==2:self.assertNotIn('p09_inside_book',a['props'])
 def test_world_state_seams_and_room_boundary(self):
  def read(n):return json.loads((ROOT/f'assets/visual/clips/e09_glass_p{n:02}.json').read_bytes())
  for n,m in [(1,5),(2,6),(5,15),(6,16)]:
   a,b=read(n),read(m);self.assertEqual(a['camera'][-1][1:],b['camera'][0][1:])
   for role,o in a['actors'].items():
    v=b['actors'][role]
    for k in ('root','neck','spine','drop'):self.assertEqual(o[k][-1][1:],v[k][0][1:])
    for side,track in o['feet'].items():self.assertEqual(track[-1][1:],v['feet'][side][0][1:])
   for k in ('press_relief_flap','folded_pavel_note','receipt_book','transfer_folio'):
    self.assertEqual(a['props'][k]['transform'][-1][1:],b['props'][k]['transform'][0][1:])
   for who in ('denis','adultb','older'):self.assertLess(max(v[2]for v in a['actors'][who]['root']),-1.23)
   self.assertGreater(min(v[2]for v in a['actors']['vera']['root']),-1.23)
if __name__=='__main__':unittest.main()
