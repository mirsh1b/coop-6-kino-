"""Existing reachable decisions -> exact 27 s local files, bounded distinct audio; no material across the connection."""
import json,sys,unittest
from pathlib import Path
from copy import deepcopy
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT),str(ROOT/'story/tests')]
from test_e06_quay_route import route_to
from server.campaign import Campaign
from server.media import MediaAccess
class RampCompany(unittest.TestCase):
 def setUp(self):self.c=Campaign.from_disk(ROOT)
 def test_three_reachable_worlds_and_ticket_privacy(self):
  c=self.c;s='E06.S03';p='E06.S02';med=MediaAccess(ROOT/'assets')
  w,clock=route_to(c,p,'c');self.assertFalse(w['flags']['brace.checked'])
  for dv,vv,out,n0,reply in [('D2','V2','wound',3,'E06.L023'),('D2','V1','loss',5,'E06.L024'),('D1','V3','safe',1,'E06.L022')]:
   with self.subTest(out):
    world=deepcopy(w);answers={'denis':dv,'vera':vv};self.assertIn(dv,{q['id']for q in c.options(p,'denis',world,{},lambda p:p)['options']});self.assertIn(vv,{q['id']for q in c.options(p,'vera',world,{'denis':dv},lambda p:p)['options']})
    world['visited'].append(p);self.assertEqual(c.transition(p,world,answers),s);self.assertEqual(world['flags']['ramp.result'],out)
    world['history']['E06.C02']={'scene':p,'answers':answers,'actors':dict(world['actors']),'next':s,'atMs':clock+56000}
    for i,seat in enumerate(('denis','vera')):
     med.begin(seat,(s,seat,out));picks=c.project(s,seat,world,{},lambda p:med.issue(seat,p),lambda p:med.cache_key(seat,p));actual=[h for h in picks['shots']if h.get('cameraId')==seat]
     self.assertEqual([x['id']for x in actual],[f'E06.S03.P{n0+i:02}',f'E06.S03.P{7+i:02}',f'E06.S03.P{9+i:02}'])
     self.assertEqual([h['durationMs']for h in actual],[27000,15000,11000]);vis=actual[0]['visual']
     cp=vis['clipUrl'].split('/')[-1];gp=vis['dressing']['modelUrl'].split('/')[-1];opp='denis'if i else 'vera'
     self.assertIsNone(med.resolve(opp,cp));self.assertIsNone(med.resolve(opp,gp))
     if out!='safe':
      self.assertEqual(med.resolve(seat,gp).name,'e06_company_'+('d','v')[i]+'.glb');self.assertEqual(med.resolve(seat,cp).name,f'e06_s03_p{n0+i:02}_company.json')
     local=json.loads(med.resolve(seat,cp).read_bytes());self.assertEqual(local['duration'],27)
     self.assertEqual('d_call_card' in local['props'],i==0);self.assertEqual('v_private_return' in local['props'],i==1)
     self.assertEqual('freezeAt' in local['actors']['anton'],out=='loss')
     cues=picks['cues']
     for cue in cues:
      if cue.get('bus') not in ('radio','speech'):continue
      token=cue['url'].split('/')[-1];file=med.resolve(seat,token);self.assertEqual(file.read_bytes()[:4],b'OggS');self.assertIsNone(med.resolve(opp,token));self.assertGreater(cue['durationMs'],0)
     self.assertIn(reply,[x['lineId'] for x in cues]);self.assertEqual(any(x.get('speaker')=='anton' for x in cues),out=='safe')
 def test_source_timelines_and_cues_unchanged(self):
  for seat,x,y in [('denis',3,5),('vera',4,6)]:
   shots=self.c.scenes['E06.S03']['shots'];items=[r for r in shots if r['id']in [f'E06.S03.P{x:02}',f'E06.S03.P{y:02}']]
   self.assertEqual([(r['atMs'],r['durationMs'],r['visibility'],r['cameraId'])for r in items],[(0,27000,seat,seat)]*2);self.assertNotEqual(items[0]['when'],items[1]['when'])
if __name__=='__main__':unittest.main()
