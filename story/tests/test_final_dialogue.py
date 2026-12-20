"""Late montage: data cue timing, not artistic listening or visual acceptance."""
import json,unittest
from route_oracle import *
from make_routes import recipes
from cue_compat import common

class FinalDialogue(unittest.TestCase):
 def setUp(self):
  _,self.sc=load()
  with (BASE.parent/'audio/catalog.json').open(encoding='utf8') as f:self.media=json.load(f)
  self.edit=json.loads((BASE/'authoring/timing-cut.json').read_bytes())['measured']
 def test_every_late_spoken_cue_is_measured_including_archival_sources(self):
  for ep in ('E09','E10'):
   used={q['lineId'] for s in self.sc.values() if s['chapter']==ep for q in s['cues'] if 'lineId'in q}
   self.assertEqual(used,set(self.edit[ep]))
   self.assertEqual(self.edit[ep],{lid:self.media[lid]['durationMs'] for lid in used})
 def test_reachable_choices_have_no_overlapping_lines_and_keep_timed_credits(self):
  for name,recipe in recipes().items():
   walked=[]
   def snapshot(s,w):
    if s['chapter'] not in ('E09','E10'):return
    walked.append(s)
    for seat in SEATS:
     issues,missing=audio_overlap(s,w,seat,self.media)
     self.assertFalse(issues,(name,s['id'],seat,issues));self.assertFalse(missing,(name,s['id'],seat,missing))
   play(recipe,snapshot=snapshot)
   last=[s for s in walked if s['chapter']=='E10']
   self.assertEqual(sum(s['durationMs'] for s in last),240000)
   self.assertEqual(last[-2]['durationMs'],20000);self.assertEqual(last[-1]['durationMs'],28000)
 def test_telephone_connection_has_a_clear_window_after_selected_answers(self):
  s=self.sc['E10.S04'];fx=next(q for q in s['cues'] if q.get('fxId')=='FX.18')
  foley=json.loads((BASE.parent/'audio/foley.json').read_bytes())
  t=fx['atMs'];end=t+foley['FX.18']['durationMs'];self.assertGreater(end,t)
  for q in s['cues']:
   if 'lineId' not in q:continue
   start=q['atMs'];duration=self.media[q['lineId']]['durationMs']
   self.assertTrue(start>=end or start+duration<=t,(q['lineId'],start,duration,t,end))
 def test_unavailable_outside_voice_is_not_granted_to_an_ambiguous_role(self):
  # All normal paths set inside and outside oppositely. An inconsistent/migrating state
  # must never cause both parallel lines to be exposed on the same seat.
  s=self.sc['E09.S04']
  for seat in SEATS:
   for flag,worker in ((True,'lida'),(True,'timur'),(False,'timur')):
    for verified in (True,False):
     w=World(flag={'inside':seat,'outside':seat,'teams.double':flag,'teams.secondWorker':worker,'screenshot.verified':verified})
     cues=[q for q in s['cues'] if q.get('lineId') and q['atMs']==23800 and visible(q,w,seat)]
     self.assertEqual(len(cues),1)
     self.assertIn(cues[0]['lineId'],('E09.L165','E09.L166'))
