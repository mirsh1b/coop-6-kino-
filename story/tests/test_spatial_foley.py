import unittest
from route_oracle import *
class SpatialAudio(unittest.TestCase):
 def test_effects_come_from_physical_place_not_the_other_microphone(self):
  _,sc=load()
  items=[('E02.S01','FX.13',2800,'both'),('E03.S01','FX.14',15100,'both'),('E04.S01','FX.20',0,'vera'),('E04.S01','FX.15',16900,'denis'),('E05.S01','FX.16',19500,'vera'),('E06.S01','FX.09',4700,'both')]
  for sid,fx,t,seat in items:
   q=[c for c in sc[sid]['cues'] if c.get('fxId')==fx and c['atMs']==t];self.assertEqual(len(q),1);self.assertEqual(q[0]['visibility'],seat)
   if fx not in ('FX.20',):self.assertFalse(q[0].get('loop',False))
 def test_personal_plans_are_private_and_precede_risk(self):
  _,sc=load();s=sc['E03.S05']
  for seat,lid in zip(SEATS,('E03.L048','E03.L049')):
   c=next(c for c in s['cues'] if c.get('lineId')==lid);self.assertTrue(visible(c,World(),seat));self.assertFalse(visible(c,World(),SEATS[1-SEATS.index(seat)]))
if __name__=='__main__':unittest.main()
