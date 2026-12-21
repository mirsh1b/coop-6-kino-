"""Small test of the actual Campaign projection. Ordinary grants never fill alternate/HQ placeholders."""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from server.campaign import Campaign
from server.rules import initial_world
from unittest import TestCase,main
class CivicRoutes(TestCase):
 def test_both_primary_seats_and_no_hq_projection(self):
  a=Campaign.from_disk(ROOT)
  for mode in ('R1','R2','HQ'):
   for seat in ('denis','vera'):
    with self.subTest(mode=mode,seat=seat):
     w=initial_world();w['flags']['car.cleared']=mode!='R2'
     if mode=='HQ':w['status'][seat]='wounded'
     p=a.project('E07.S02',seat,w,{},lambda u:u);prefix='ce07s02p'
     usable=[x for x in p['shots'] if x.get('visual',{}).get('clipUrl') and x.get('cameraId')==seat]
     shots=[int(x['id'].rsplit('.P',1)[1]) for x in usable]
     self.assertEqual(shots,{'R1':{'denis':[1,5,7],'vera':[2,6,8]},'R2':{'denis':[3,5,7],'vera':[4,6,8]},'HQ':{'denis':[],'vera':[]}}[mode][seat])
     # The local hero is not physically present for the other seat if the
     # source state says they are attending from headquarters.
     other='vera' if seat=='denis' else 'denis'
     if mode=='HQ':
      q=a.project('E07.S02',other,w,{},lambda u:u)
      for shot in q['shots']:
       if shot.get('visual'):self.assertNotIn(seat,{x['role'] for x in shot['visual']['cast']})
     cues=[x for x in p['cues'] if x.get('fxId')=='FX.26'];self.assertEqual(len(cues),int(mode=='R1'))
     for c in cues:
      self.assertEqual((c['atMs'],c['bus']),(5860,'ambience'));self.assertTrue((ROOT/c['url']).is_file())
if __name__=='__main__':main()
