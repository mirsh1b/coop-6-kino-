"""Cheap source regression, separate from a real two-client motion/audio pass."""
from pathlib import Path
import unittest
import numpy as np
from e05_fringe_contact import check, geometry

ROOT=Path(__file__).resolve().parents[2]

class FringeContact(unittest.TestCase):
    def test_existing_faces_and_strands_stay_outside_the_measured_scalp(self):
        asset=ROOT/'assets/visual/actor22.glb'
        p,f,cards,_,_,_=geometry(asset)
        self.assertEqual(len(p),1849,'the repair must not pad the hair asset')
        self.assertEqual(len(f),2563)
        self.assertEqual(cards.shape,(240,3))
        self.assertTrue(np.all(np.isfinite(p)))
        got=check(asset)
        self.assertEqual((got['fixedProbes'],got['unseenProbes']),(1680,5760))
        self.assertEqual((got['fixedInside'],got['unseenInside']),(0,0))
        self.assertGreater(got['minUnseenMm'],.25)

if __name__=='__main__':unittest.main()
