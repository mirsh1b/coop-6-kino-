import os,json,unittest,collections
from pathlib import Path
from route_oracle import *
from cue_compat import common
class MeasuredDialogue(unittest.TestCase):
 def setUp(self):
  self.m,self.sc=load();self.ed=json.loads((BASE/'authoring/timing-cut.json').read_text())
 def test_all_possible_coaudible_tracks_and_ends_fit(self):
  measurements={l:n for d in self.ed['measured'].values() for l,n in d.items()};count=0
  for s in self.sc.values():
   if s['chapter'] not in self.ed['measured']:continue
   voices=[q for q in s['cues'] if 'lineId'in q and q['lineId'] in measurements]
   for j,q in enumerate(voices):
    dur=measurements[q['lineId']];self.assertGreater(dur,0)
    self.assertLessEqual(q['atMs']+dur,s['durationMs'],(s['id'],q['lineId']))
    for other in voices[:j]:
     if q['atMs']>=other['atMs']+measurements[other['lineId']]or other['atMs']>=q['atMs']+dur:continue
     self.assertFalse(common(q,other),(s['id'],q['lineId'],other['lineId']))
    count+=1
  self.assertGreaterEqual(count,250)
 def test_recorded_lengths_match_available_media_and_every_override_used(self):
  real={}
  source=os.environ.get('PATROL_ALL_AUDIO_DIR')
  if source:
   for file in Path(source).glob('render-E*/audio/catalog.json'):real.update(json.loads(file.read_text()))
  else:
   p=BASE.parent/'audio/catalog.json'
   if p.is_file():real.update(json.loads(p.read_text()))
  for bucket in self.ed['measured'].values():
   for l,d in bucket.items():
    if l in real:self.assertEqual((l,d),(l,real[l]['durationMs']))
  for ep,d in self.ed['cuts'].items():
   assert_items={q['id']:(q.get('lineId'),q['atMs']) for s in self.sc.values() if s['chapter']==ep for q in s['cues']}
   for k,v in d.items():self.assertEqual(assert_items[k],(v['lineId'],v['atMs']))
if __name__=='__main__':unittest.main()
