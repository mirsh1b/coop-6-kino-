import importlib.util,pathlib,unittest
P=pathlib.Path(__file__).resolve().parents[2];s=importlib.util.spec_from_file_location('mux',P/'tools/qa/mux_capture.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
class SyncStamp(unittest.TestCase):
 def test_time_and_parity(self):
  for elapsed in (0,1,1234567,2**30-1):
   bits=list(map(int,format(elapsed,'030b')));row=[1,0,1,1]+bits+[sum(bits)%2,0,1,0];pixels=bytes(x*255 for x in row for _ in range(4))*8
   self.assertEqual(m.decode(pixels),elapsed)
   row[11]=1-row[11];wrong=bytes(x*255 for x in row for _ in range(4))*8;self.assertIsNone(m.decode(wrong))
 def test_unrelated_frames_are_not_timestamps(self):
  self.assertIsNone(m.decode(bytes([0])*(152*8)));self.assertIsNone(m.decode(b''))
