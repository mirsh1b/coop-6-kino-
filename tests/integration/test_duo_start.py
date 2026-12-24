"""Regression: Windows WARP delivers batches of playing/hold callbacks between harness wakeups."""
import unittest
from duo_start import PairedStarts
SEATS=('denis','vera')
def state(sid='scene-A',rev=2,phase='playing',paused=False,tick=1):
 return dict(scene={'id':sid},sceneRev=rev,phase=phase,paused=paused,serverTimeMs=tick)
class StartEvidence(unittest.TestCase):
 def setUp(self):self.track=PairedStarts();self.last={}
 def record(self,seat,v):self.last[seat]=v;self.track.observe(seat,v)
 def pair(self,**kw):return self.track.common(SEATS,self.last,**kw)
 def test_windows_queued_journal_never_simultaneous_at_probe(self):
  # Each network response is genuine. The probe only runs at the end of each batch.
  old=lambda:all(s in self.last and self.last[s]['phase']=='playing' and not self.last[s]['paused'] for s in SEATS)
  for s in SEATS:
   self.record(s,state(tick=22401));self.record(s,state(tick=22402,paused=True))
   self.assertFalse(old())
  for s in SEATS:self.record(s,state(tick=24000,phase='choice'))
  self.assertFalse(old());self.assertEqual(self.pair(),('scene-A',2))
 def test_choice_and_hold_without_play_are_not_start_proof(self):
  self.record('denis',state());self.record('vera',state(paused=True))
  self.record('vera',state(phase='choice'));self.assertIsNone(self.pair())
 def test_views_must_still_match(self):
  for s in SEATS:self.record(s,state())
  self.record('vera',state('scene-B',3));self.assertIsNone(self.pair())
 def test_reused_scene_id_new_generation_cannot_borrow_old_witness(self):
  for s in SEATS:self.record(s,state())
  self.record('denis',state(rev=3));self.record('vera',state(rev=3,phase='choice'))
  self.assertIsNone(self.pair())
 def test_outcome_new_common_scene_higher_revision(self):
  for sid,rev,exp in [('scene-A',4,None),('scene-B',2,None),('scene-B',5,('scene-B',5))]:
   for s in SEATS:self.record(s,state(sid,rev))
   self.assertEqual(self.pair(after=('scene-A',3)),exp)
 def test_reconnect_needs_fresh_actual_play_for_each_player(self):
  for s in SEATS:self.record(s,state(tick=100))
  baseline={'denis':100,'vera':100}
  self.record('denis',state(tick=101));self.record('vera',state(phase='choice',tick=102))
  self.assertIsNone(self.pair(minimum=baseline))
  self.record('vera',state(tick=103));self.assertEqual(self.pair(minimum=baseline),('scene-A',2))
 def test_finished_and_lobby_do_not_count(self):
  for s in SEATS:self.record(s,state())
  for phase in ('finished','lobby'):
   self.record('vera',state(phase=phase));self.assertIsNone(self.pair())
