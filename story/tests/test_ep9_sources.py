import unittest
from route_oracle import *
class Sources(unittest.TestCase):
 def setUp(self):self.m,self.s=load()
 def test_full_real_last_transmission_not_a_new_dead_voice(self):
  tape=self.s['E08.S03'];original=next(q for q in tape['cues'] if q.get('lineId')=='E08.L027')
  for alternate in ('safe','wound','loss'):
   for seat in SEATS:
    with self.subTest(alternate=alternate, seat=seat):
     w=World(status={'timur':'dead'},flag={'take.denis':'denis','take.vera':'asya','dark.nina':alternate})
     s=self.s['E09.S01'];sh=next(q for q in s['shots'] if q.get('frame')=='archive' and visible(q,w,seat));q=next(q for q in s['cues'] if q.get('lineId')=='E08.L027' and visible(q,w,seat))
     self.assertTrue(q['archive']);self.assertEqual(sh['sourceOffsetMs']+q['atMs']-sh['atMs'],tape['take']['offsetMs']+original['atMs'])
     self.assertTrue(sh['sourceOffsetMs']+sh['durationMs']<=90000)
     w.status['timur']='wounded';self.assertFalse(any(q for q in s['shots'] if q.get('frame')=='archive' and visible(q,w,seat)));self.assertTrue(any(q.get('speaker')=='timur' and not q.get('archive') and visible(q,w,seat) for q in s['cues']))
 def test_private_invitation_and_relay_when_its_recipient_is_inside(self):
  for original in SEATS:
   other=SEATS[1-SEATS.index(original)];w=World(flag={'pap.release':True,'pap.defender':original});s=self.s['E09.S01']
   q=[q for q in s['cues'] if q.get('lineId')=='E09.L003'];self.assertEqual(sum(visible(x,w,original) for x in q),1);self.assertEqual(sum(visible(x,w,other) for x in q),0)
   s=self.s['E09.S02'+('D' if original=='denis' else 'V')];at=[q for q in s['cues'] if q.get('speaker')=='g02' and q['atMs']==35000];self.assertEqual(sum(visible(x,w,original) for x in at),0);self.assertEqual(sum(visible(x,w,other) for x in at),1)
 def test_second_job_does_not_depend_on_the_captive_or_a_dead_colleague(self):
  for t in ('healthy','wounded','dead'):
   w=World(status={'timur':t},flag={'inside':'denis','outside':'vera','pap.release':True})
   advance(self.s['E09.S03'],w,dict(denis='SIGN',vera='TWO'));self.assertEqual(w.flag['teams.secondWorker'],'timur' if t=='healthy' else 'lida');self.assertTrue(w.flag['screenshot.verified'])
   q=[c for c in self.s['E09.S04']['cues'] if c.get('lineId') in ('E09.L111','E09.L167') and visible(c,w,'vera')];self.assertEqual(len(q),1);self.assertFalse(visible(q[0],w,'denis'))
if __name__=='__main__':unittest.main()
