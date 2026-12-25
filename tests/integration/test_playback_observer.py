import unittest
from playback_observer import WaitRuns, wait_kind


class PlaybackObserverTest(unittest.TestCase):
    def test_separates_human_waits_from_terminal_transport(self):
        base = dict(phase='choice', paused=False, self={'submitted': True}, decision=None)
        self.assertEqual(wait_kind(base), 'partnerDecision')
        self.assertEqual(wait_kind(dict(base, pauseReasons=['drift', 'manual'])), 'manual')
        self.assertEqual(wait_kind(dict(base, self={}, decision={'waitPeerAudio': True})), 'partnerAudio')
        self.assertIsNone(wait_kind(dict(base, self={}, decision={'options': ['private']})))
        self.assertEqual(wait_kind(dict(base, phase='playing', endBarrier=True)), 'terminalAck')

    def test_does_not_invent_durations_between_scenes_or_during_disconnect_test(self):
        tracker = WaitRuns()
        def sample(t, rev=2, reasons=('drift',)):
            tracker.observe(dict(serverTimeMs=t, sceneRev=rev, phase='playing',
                                 pauseReasons=reasons, decision={'secret': 'private'}))
        sample(100); sample(210); sample(180)  # old response ignored
        sample(510, rev=3); sample(540, rev=3)
        tracker.cut(); sample(30540, rev=3); sample(30580, rev=3)
        sample(30800, rev=3, reasons=()); sample(31000, rev=3)
        r = tracker.result()
        self.assertEqual(r['byKind']['drift'], {'runs': 4, 'observedMs': 180, 'longestMs': 110})
        self.assertEqual(r['samples'], 8); self.assertEqual(r['maxSampleGapMs'], 300)
        self.assertNotIn('private', str(r))

    def test_absence_of_observations_is_not_a_pass(self):
        tracker = WaitRuns(); tracker.observe({'serverTimeMs': None, 'phase': 'playing'})
        self.assertEqual(tracker.result(), {'samples': 0, 'maxSampleGapMs': 0, 'byKind': {}})
