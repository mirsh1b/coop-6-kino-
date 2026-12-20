"""Transport is a cinematic event, not a control/decision or a change to the route budget."""
import csv, unittest
from route_oracle import *
class Transit(unittest.TestCase):
 def test_both_perspectives_have_the_same_event_and_one_shared_sound(self):
  _,sc=load()
  for ep,event,begin,end,term,following in [
      ('E06','FX.21',34000,40000,'лодк','E07.S01'),
      ('E07','FX.22',30600,37400,'самолёт','E08.S01')]:
   s=sc[ep+'.S05'];self.assertNotIn('decision',s)
   self.assertEqual(len([c for other in sc.values() for c in other['cues'] if c.get('fxId')==event]),1)
   q=next(c for c in s['cues'] if c.get('fxId')==event)
   self.assertEqual((q['atMs'],q['visibility'],q['bus']),(begin,'both','ambience'))
   rows={r['id']:r for r in csv.DictReader((BASE/'production'/('staging-'+ep+'.tsv')).read_text().splitlines(),delimiter='\t')}
   for who in SEATS:
    for prior in (None,'denis','vera'):
     w=World(flag={'med.first':prior or 'none'},status={prior:'wounded'} if prior else {})
     clips=active_timeline(s,w,who);cover=[k for a,z,k in clips if a<=begin and end<=z]
     self.assertEqual(cover,[s['id']+('.P09' if who=='denis' else '.P10')])
     self.assertIn(term,rows[cover[0]]['blocking'])
     self.assertEqual(advance(s,w,{}),following)
