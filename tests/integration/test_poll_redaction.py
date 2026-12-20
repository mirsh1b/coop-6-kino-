import unittest,sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from native_liveness import sanitized_poll_health
class PollRedaction(unittest.TestCase):
 def test_bounded_filtered(self):
  raw={'recent':[{'n':n,'secret':'do-not-copy','outcome':'text','rev':-1,'playedMs':24000,'fresh':False} for n in range(24)],'display':{'phase':'playing','ack':23833,'hold':'do-not-copy','offline':False},'pending':{'ms':37,'url':'do-not-copy'}}
  got=sanitized_poll_health(raw);self.assertEqual(len(got['recent']),16);self.assertEqual(got['recent'][0],{'n':8,'playedMs':24000,'fresh':False});self.assertEqual(got['display'],{'phase':'playing','ack':23833,'offline':False});self.assertNotIn('do-not-copy',str(got));self.assertEqual(got['pending'],{'ms':37})
 def test_final_recovery_clocks_are_independent_bounded_numbers(self):
  raw={'display':{'catchUpMs':123,'catchUpEndMs':1926,'stageSubmitMs':0,'preflightWitnessMs':-1,'secret':'do-not-copy','ack':15}}
  self.assertEqual(sanitized_poll_health(raw)['display'],{'catchUpMs':123,'catchUpEndMs':1926,'stageSubmitMs':0,'ack':15})
 def test_unavailable(self):
  self.assertFalse(sanitized_poll_health(None)['available']);self.assertEqual(sanitized_poll_health({'recent':1})['recent'],[])
