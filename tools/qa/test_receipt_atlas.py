import unittest
from presentation_receipts import ReceiptRuns
from receipt_atlas import pick
class ReceiptTest(unittest.TestCase):
    def test_runs_are_per_rev_bounded_and_do_not_claim_pts(self):
        r=ReceiptRuns(3)
        for row in [(1,1000,100000),(1,1000,100100),(None,1000,100120),(1,1120,100200),(2,0,100300),(2,310,100400)]:r.add(*row)
        self.assertEqual(len(r.rows),3);self.assertEqual(r.rows[0],[1,1000,100000,100100,2]);self.assertEqual(r.dropped,1)
        v=pick(r.rows,[(7,.25,240),(9,.5,498)],1,1020,99800);self.assertEqual((v['sourceVideoFrame'],v['reportedPositionMs'],v['outsideReceiptIntervalMs']),(7,1000,0))
        for rev,t,frames in [(2,1000,[(1,.25,240)]),(1,2000,[(1,0.,0)]),(1,1000,[(1,10,10000)])]:
            with self.assertRaises(ValueError):pick(r.rows,frames,rev,t,99800)
if __name__=='__main__':unittest.main()
