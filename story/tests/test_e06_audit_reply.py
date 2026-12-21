"""Measure the authored cut and actual host media for both legal views, not the audio performance."""
from pathlib import Path
import json,sys,unittest
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT)]
from server.campaign import Campaign
from server.media import MediaAccess
from story.tests.test_e06_quay_route import route_to
class Reply(unittest.TestCase):
 def test_story_media_inherited_and_private(self):
  c=Campaign.from_disk(ROOT);med=MediaAccess(ROOT/'assets');s='E06.S05';w,_=route_to(c,s,'a')
  for who,i in [('denis',1),('vera',2)]:
   med.begin(who,(s,who));rows=c.project(s,who,w,{},lambda p:med.issue(who,p),lambda p:med.cache_key(who,p))
   q=next(q for q in rows['shots']if not q.get('alternate')and q['atMs']==0);v=q['visual']
   self.assertEqual(q['id'],f'E06.S05.P{i:02}');self.assertEqual(q['durationMs'],15000)
   self.assertEqual(med.resolve(who,v['modelUrl'].rsplit('/',1)[1]).name,f'e06_inquiry_{who[0]}.glb')
   self.assertEqual(med.resolve(who,v['clipUrl'].rsplit('/',1)[1]).name,f'e06_audit_p{i:02}.json')
   marks=v['portraits'];self.assertEqual(len(marks),1)
   p=marks[0]['photoUrl'].rsplit('/',1)[1];asset=med.resolve(who,p)
   self.assertIn(asset.name,('e06_record_stop.webp','e06_record_continue.webp') if i==1 else ('e06_record_v.webp',))
   self.assertIsNone(med.resolve('vera' if who=='denis'else 'denis',p))
 def test_exact_outgoing_pose_and_lens(self):
  idx=json.loads((ROOT/'art/units/E06.json').read_bytes())['shots'];prev=lambda e:json.loads((ROOT/e['clip']).read_bytes())
  for i in [1,2]:
   e=idx[f'E06.S04.P{i+8:02}'];n=idx[f'E06.S05.P{i:02}'];o,a=prev(e),prev(n)
   self.assertEqual(a['camera'][0][1:],o['camera'][-1][1:])
   self.assertEqual(n['portraits'],e['portraits']);self.assertEqual(n['cast'],e['cast']);self.assertEqual(n['model'],e['model'])
   for who,a0 in o['actors'].items():
    b=a['actors'][who]
    for k in ('root','neck','spine','drop'):
     if k in a0:self.assertEqual(a0[k][-1][1:],b[k][0][1:])
    for s,foot in a0['feet'].items():self.assertEqual(foot[-1][1:],b['feet'][s][0][1:])
    for s,h in a0.get('hands',{}).items():
     for k in ('keys','grip'):self.assertEqual(h[k][-1][1:],b['hands'][s][k][0][1:])
if __name__=='__main__':unittest.main()
