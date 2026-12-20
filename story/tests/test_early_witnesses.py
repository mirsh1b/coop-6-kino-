"""Prove targeted QA inputs reachable on ordinary rules. No camera/audio playback claim."""
import itertools,json,unittest
from route_oracle import *
import make_early_witnesses as early
class EarlyCases(unittest.TestCase):
 def test_missing_eight_covers_are_replayable_without_inventing_a_flag_or_migrating_actors(self):
  m,sc=load();st,vo,pairs=early.baseline(m,sc);initial=(len(st),len(vo));files=sorted(early.ROOT.glob('pair-*.json'))
  self.assertEqual(len(files),8);branches=set();sources=set();tapes=set()
  for f in files:
   r=json.loads(f.read_text(encoding='utf8'))
   self.assertTrue(all(k.startswith(('E01','E02','E03','E04','E05')) for k in r))
   (a,b),chosen,sequence=early.witness(m,sc,r)
   self.assertEqual(chosen,r);st.update(a);vo.update(b)
   w=World();sid=m['start']
   while sc[sid]['chapter']<='E05':
    s=sc[sid];d=s.get('decision')
    if sid=='E04.S02':
     branches.add(w.flag['stop.match'])
     for seat in SEATS:active_timeline(s,w,seat)
    if sid=='E05.S02':
     pair=tuple(r['E05.C01'][x] for x in SEATS)
     self.assertNotIn(pair,pairs);pairs.add(pair)
     for seat in SEATS:
      active_timeline(s,w,seat)
      cues=[q for q in s['cues'] if q.get('speaker')=='archivist' and q.get('atMs')==13000 and visible(q,w,seat)]
      self.assertEqual(len(cues),1)
     self.assertEqual(''.join(i[1:] for i in pair),w.flag['cover.pair'])
    if sid=='E05.S05':
     sources.add(w.flag['archive.source']);tapes.add((w.flag['tape.full'],w.flag['tape.shared']))
    sid=advance(s,w,r[d['key']] if d else {})
   self.assertEqual(sid,'E06.S01')
  self.assertEqual(pairs,set(itertools.product(('D1','D2','D3'),('V1','V2','V3'))))
  self.assertEqual(branches,{True,False})
  self.assertEqual(sources,{'witness','official','duplicate'})
  self.assertEqual(tapes,{(True,True),(True,False),(False,False)})
  self.assertGreater(len(st),initial[0]);self.assertGreater(len(vo),initial[1])
