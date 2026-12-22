"""Restored histories, prior and next physical marks, two independent roles, original mix and camera scopes."""
import json,sys,unittest,math
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R),str(R/'tools/qa')]
from checkpoint_preflight import _prefix
from server.campaign import Campaign
S='E09.S06';read=lambda p:json.loads(p.read_bytes())
def recipe(tag):
 return read(next(p for p in (R/f'story/tests/routes/{tag}.json',R/f'tools/qa/scene_recipes/{tag}.json') if p.exists()))
class ReturnLamp(unittest.TestCase):
 def test_both_existing_editions_and_six_replacements(self):
  c=Campaign.from_disk(R);u=read(R/'art/units/E09.json')['shots'];closure=0
  for tag in ['h1','h2','h3','returnvt','returnva','d','a','w701','w702','m2e09wv','m2e09wd']:
   for ext in (False,True):
    w,*_=_prefix(c,recipe(tag),S,extended_cut=ext);before,*_=_prefix(c,recipe(tag),'E09.S05',extended_cut=ext);choice=w['flags']['inside'];actor={'vera':'denis','denis':'vera'}[choice];ids=[]
    for seat in ('denis','vera'):
     proj=c.project(S,seat,w,{},lambda p:p);head,tail=proj['shots'];g=u[head['id']];ids.append(head['visual']['clipUrl']);n=int(head['id'][-2:])
     wound=tag in ('m2e09wv','m2e09wd');field='woundLampReturn' if wound else 'lossLampReturn'
     selected=(wound or tag in ('h1','h2','h3','returnvt','returnva','d')) and field in g
     self.assertEqual(ids[-1],g[field][choice] if selected else g['clip'])
     if not selected:continue
     closure+=1
     prev=c.project('E09.S05',seat,before,{},lambda p:p)['shots'][-1];a=read(R/prev['visual']['clipUrl']);b=read(R/ids[-1]);z=read(R/tail['visual']['clipUrl']);base=read(R/g['clip']);self.assertEqual(base['camera'],b['camera'])
     self.assertEqual({k:v for k,v in b['props'].items() if k!='p09_exit_lamp'},{k:v for k,v in base['props'].items() if k!='p09_exit_lamp'})
     self.assertNotIn(choice,b['actors']);self.assertIn(actor,{x['role']for x in head['visual']['cast']});self.assertNotIn(choice,{x['role']for x in head['visual']['cast']})
     for key in ['root','neck','spine','drop']:
      self.assertEqual(a['actors'][actor][key][-1][1:],b['actors'][actor][key][0][1:]);self.assertEqual(b['actors'][actor][key][-1][1:],z['actors'][actor].get(key,[[0,*([0]*len(b['actors'][actor][key][-1][1:]))]])[0][1:])
     for foot in ['l','r']:
      self.assertEqual(a['actors'][actor]['feet'][foot][-1][1:],b['actors'][actor]['feet'][foot][0][1:]);self.assertEqual(b['actors'][actor]['feet'][foot][-1][1:],z['actors'][actor]['feet'][foot][0][1:])
     self.assertEqual(a['props']['p09_exit_lamp']['transform'][-1][1:],b['props']['p09_exit_lamp']['transform'][0][1:]);self.assertEqual(b['props']['p09_exit_lamp']['transform'][-1][1:],z['props']['p09_exit_lamp']['transform'][0][1:])
     self.assertEqual(proj['durationMs'],32000)
     own=seat==choice;self.assertEqual(any(x.get('lineId') and x.get('atMs')==21500 for x in proj['cues']),wound or own)
    self.assertNotEqual(*ids)
  self.assertGreaterEqual(closure,16)
if __name__=='__main__':unittest.main()
