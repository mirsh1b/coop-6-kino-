from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from presentation_receipts import ReceiptJournal,recover_journal
class JournalTest(unittest.TestCase):
 def test_durable_before_driver_exit_without_private_urls(self):
  with TemporaryDirectory() as name:
   p=Path(name)/'seat/observed-ACK.jsonl';j=ReceiptJournal(p)
   for e in [(4,10,101),(4,10,201),(4,10,1101),(4,350,1201),(None,400,1301)]:j.add(*e)
   self.assertEqual(recover_journal(p)['runs'],[[4,10,101,1101,2],[4,350,1201,1201,1]])
   j.close()
   with p.open('ab') as f:f.write(b'[4,400')
   self.assertEqual(len(recover_journal(p)['runs']),2)
if __name__=='__main__':unittest.main()
