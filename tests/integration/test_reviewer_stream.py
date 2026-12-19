"""Real Matroska packet-copy positive/negative controls, not a screening."""
import asyncio,csv,hashlib,importlib.util,pathlib,shutil,subprocess,tempfile,unittest
here=pathlib.Path(__file__).resolve().parents[2];s=importlib.util.spec_from_file_location('review_stream',here/'tools/qa/reviewer_stream.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
@unittest.skipUnless(shutil.which('ffmpeg'),'FFmpeg unavailable')
class OneSeat(unittest.IsolatedAsyncioTestCase):
 async def test_real_closed_segments_contain_only_the_requested_seat(self):
  with tempfile.TemporaryDirectory() as loc:
   d=pathlib.Path(loc);a=d/'denis';a.mkdir();b=d/'vera';b.mkdir();(b/'game-mix.webm').write_bytes(b'other seat must never be copied')
   src=[('page@unit.webm','color=c=red:s=64x36:r=8',['-c:v','libvpx','-g','8']),('game-mix.webm','sine=frequency=600:sample_rate=48000',['-c:a','libopus'])]
   for name,filt,codec in src:subprocess.run(['ffmpeg','-nostdin','-v','error','-f','lavfi','-i',filt,'-t','2.3',*codec,'-threads','1',str(a/name)],check=True)
   before={p.name:hashlib.sha256(p.read_bytes()).digest() for p in a.iterdir()};stop=asyncio.Event();stop.set()
   r=await m.follow(d,'denis',stop,1);self.assertTrue(r['available'],r);self.assertFalse((d/'role-inputs'/'vera').exists());self.assertEqual(before,{p.name:hashlib.sha256(p.read_bytes()).digest() for p in a.iterdir()})
   for k in ('viewport','game-mix'):
    directory=d/'role-inputs'/'denis'/'view'/k
    with (directory/'closed.csv').open() as f:segments=list(csv.reader(f))
    self.assertGreaterEqual(len(segments),2)
    for name,start,end in segments:
     self.assertGreater(float(end),float(start));subprocess.run(['ffmpeg','-nostdin','-v','error','-i',str(directory/name),'-f','null','-'],check=True)
