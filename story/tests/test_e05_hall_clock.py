"""The five-minute sequence is a separately auditable editorial timing contract.
Decode/catalog length checks support timing; they are not artistic listening or runtime-viewing acceptance."""
import json,unittest
from route_oracle import BASE,SEATS,World,visible,load
class HallClock(unittest.TestCase):
 def test_both_voices_clear_each_other_and_end_before_every_cut_to_next_scene(self):
  _,sc=load();duration=json.loads((BASE/'authoring/timing-cut.json').read_bytes())['measured']['E05']
  ids={f'E05.L{j:03}' for j in range(53,78)};self.assertTrue(ids<=set(duration))
  for seat in SEATS:
   grants=set();gaps=[];tails=[];speech=0
   for n in range(6,11):
    s=sc[f'E05.S{n:02}'];heard=sorted((q for q in s['cues'] if 'lineId'in q and visible(q,World(),seat)),key=lambda q:q['atMs'])
    end=0
    for q in heard:
     if end:gaps.append(q['atMs']-end)
     self.assertIn(q['lineId'],ids);grants.add(q['lineId'])
     d=duration[q['lineId']];end=q['atMs']+d;speech+=d
    tails.append(s['durationMs']-end)
   self.assertEqual(len(grants),23);self.assertGreaterEqual(min(gaps),1000);self.assertGreaterEqual(min(tails),1200)
   # These wide editorial bounds survive a natural re-performance, not a 0.1s placeholder,
   # a missing speaker, or a full minute of unrelated audio.
   self.assertTrue(135000<=speech<=165000)

