import json,tempfile,unittest
from pathlib import Path
from compare_capture import capture_origin,capture_bounds

class PartialEvidence(unittest.TestCase):
    def test_strict_reads(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)
            with self.assertRaises(ValueError): capture_origin(p)
            (p/'technical.json').write_text(json.dumps({'build':'abcd1234'}))
            self.assertEqual(capture_origin(p)[1:],('abcd1234',True))
            with self.assertRaises(ValueError): capture_origin(p,'e'*40)

    def test_explicit_partial(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)
            with self.assertRaises(ValueError): capture_origin(p,'abc1234')
            self.assertEqual(capture_origin(p,'a'*40),({},'a'*40,False))
            self.assertFalse((p/'technical.json').exists())

    def test_no_invented_end(self):
        events=[{'kind':'start','t0EpochMs':501}]
        with self.assertRaises(ValueError): capture_bounds(events,False)
        self.assertEqual(capture_bounds(events,True),(501,None))
        self.assertEqual(capture_bounds([*events,{'kind':'stop','observedEpochMs':991}],False),(501,991))
        for bad in [events*2,[],[*events,{'kind':'stop','observedEpochMs':200}]]:
            with self.assertRaises(ValueError): capture_bounds(bad,True)

if __name__=='__main__':unittest.main()
