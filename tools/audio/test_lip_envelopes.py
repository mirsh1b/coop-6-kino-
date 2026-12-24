import unittest
import numpy as np
from check_lip_envelopes import compare, envelope

class TimedEnvelope(unittest.TestCase):
    def setUp(self):
        self.curve = np.array([3,5,21,80,40,1,7,110,24,1,95,2,70,30,1,87,7,3,44,1], float)

    def test_alignment_and_single_frame_delay(self):
        corr, err, lag, frames = compare(self.curve, self.curve)
        self.assertAlmostEqual(corr, 1.); self.assertEqual((err,lag,frames), (0.,0,len(self.curve)))
        self.assertEqual(compare(np.r_[0,self.curve[:-1]],self.curve)[2], 1)
        self.assertEqual(compare(self.curve,np.r_[0,self.curve[:-1]])[2], -1)

    def test_muted_nonfinite_and_bad_length_do_not_pass(self):
        for bad in (np.zeros(len(self.curve)), np.r_[np.nan,self.curve[1:]], self.curve[:-2]):
            with self.assertRaises(ValueError):
                compare(bad,self.curve)

    def test_radio_edges_are_not_speech(self):
        # Numeric test windows only; not an audio file or generated content.
        y = np.full(2400,.2)
        result = envelope(y, 24000, (40,80))
        self.assertEqual(len(result),3); self.assertEqual(result[0],0); self.assertGreater(result[1],200); self.assertEqual(result[2],0)

if __name__ == '__main__':
    unittest.main()
