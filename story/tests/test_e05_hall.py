"""Authored route, camera and dialogue contracts; not a pair of A/V acceptance passes."""
import csv,importlib,re,sys,tempfile,unittest
from route_oracle import *
from make_routes import recipes

EXTRA = [f'E05.S{i:02}' for i in range(6,11)]

class ReadingHall(unittest.TestCase):
 def setUp(self):self.m,self.sc=load()
 def test_append_precedes_e06_entirely_on_every_old_route(self):
  for label,route in recipes().items():
   w,t=play(route,world=World())  # unmarked saves retain their five full hall scenes
   self.assertEqual(t[t.index('E05.S05'):t.index('E06.S01')+1],['E05.S05',*EXTRA,'E06.S01'],label)
   self.assertEqual(w.choices,route,label)
   self.assertEqual(sum(self.sc[k]['durationMs'] for k in EXTRA),300000)
   self.assertEqual(sum(self.sc[k]['durationMs'] for k in t),2700000,label)
  self.assertEqual(len(self.m['episodes']),10)
  self.assertEqual((len({re.match(r'^E\d+\.S\d+',k)[0] for k in self.sc}),len(self.sc)),(61,70))
 def test_each_local_camera_complete_different_and_property_does_not_change_archive_results(self):
  for start in ({'archive.source':'official','tape.shared':True},{'archive.source':'duplicate','tape.full':False},{'archive.source':'witness','tape.full':True}):
   w=World(flag=start.copy())
   for sid in EXTRA:
    s=self.sc[sid];left,right=[active_timeline(s,w,r) for r in SEATS]
    self.assertEqual([(a,b) for a,b,k in left],[(0,12000),(12000,24000),(24000,38000),(38000,60000)])
    self.assertEqual([(a,b) for a,b,k in left],[(a,b) for a,b,k in right])
    self.assertTrue(set(x[2] for x in left).isdisjoint(x[2] for x in right))
    self.assertNotIn('decision',s);advance(s,w,{})
   self.assertEqual(w.flag,start);self.assertEqual(w.events,{})
 def test_local_whispers_and_dialogue_manifest_not_swapped_or_public(self):
  expected={'E05.S06':{'denis':'E05.L055','vera':'E05.L056'},'E05.S08':{'denis':'E05.L065','vera':'E05.L066'}}
  for sid,pair in expected.items():
   for seat in SEATS:
    q=[q for q in self.sc[sid]['cues'] if q['visibility']!='both' and visible(q,World(),seat)]
    self.assertEqual([x['lineId'] for x in q],[pair[seat]])
  with (BASE/'production'/'lines-E05.tsv').open(encoding='utf8',newline='') as f:
   lines={r['id']:r for r in csv.DictReader(f,delimiter='\t') if r['scene'] in EXTRA}
  self.assertEqual(len(lines),25)
  cast=json.loads((BASE/'cast.json').read_text(encoding='utf8'))
  with (BASE/'production'/'cast.tsv').open(encoding='utf8',newline='') as f:
   crew={r['id']:r for r in csv.DictReader(f,delimiter='\t')}
  for r in ('hall_lev','hall_miron','hall_zoya'):
   self.assertEqual(cast[r],crew[r]['name']);self.assertEqual(crew[r]['role'],'episodic')
  for sid in EXTRA:
   for q in self.sc[sid]['cues']:
    if 'lineId' not in q:continue
    row=lines.pop(q['lineId'])
    self.assertEqual((row['text'],row['audience'],row['speaker']),(q['text'],q['visibility'],q['speaker']))
    self.assertIn(q['speaker'],cast)
  self.assertFalse(lines)
 def test_one_shared_room_bed_and_single_synchronized_sounds_of_visible_contacts(self):
  contacts={'E05.S06':('FX.24',1100),'E05.S07':('FX.25',41000),'E05.S09':('FX.26',17400)}
  for sid in EXTRA:
   s=self.sc[sid];fx=[c for c in s['cues'] if 'fxId' in c]
   for seat in SEATS:
    heard=[c for c in fx if visible(c,World(),seat)]
    self.assertEqual(len([c for c in heard if c.get('loop')]),1)
    bed=next(c for c in heard if c.get('loop'))
    self.assertEqual((bed['fxId'],bed['atMs'],bed['durationMs']),('FX.23',0,60000))
    self.assertEqual([(c['fxId'],c['atMs']) for c in heard if not c.get('loop')],
                     [contacts[sid]] if sid in contacts else [])
 def test_checked_in_art_and_audio_requests_rebuild_exactly(self):
  path=str(BASE/'authoring');sys.path.insert(0,path)
  try:
   ep=importlib.import_module('E05')
   with tempfile.TemporaryDirectory() as d:
    ep.build().write(d)
    for target in ['episodes/E05.json','production/staging-E05.tsv','production/lines-E05.tsv']:
     self.assertEqual((Path(d)/target).read_bytes(),(BASE/target).read_bytes())
  finally:sys.path.remove(path)
