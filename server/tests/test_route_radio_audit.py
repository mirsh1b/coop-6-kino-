"""Mutation tests for the independent route checker; never call the game audio editor."""
import copy,itertools,json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT),str(ROOT/'server/tests'),str(ROOT/'story/tests'),str(ROOT/'tools/qa')]
from route_audit import training_sheet
from checkpoint_preflight import _prefix
from server.campaign import Campaign

class RadioAudit(unittest.TestCase):
 def setUp(self):
  c=Campaign.from_disk(ROOT);scene='E07.S01';sid=c.scenes[scene]
  route=json.loads((ROOT/'story/tests/routes/a.json').read_bytes());w,*_=_prefix(c,route,scene)
  self.audio=c.audio;self.observed=c.project(scene,'denis',w,{},lambda x:'test-ticket/'+x)['cues']
  ids={q['id'] for q in self.observed}; self.rows=[row for row in sid['cues'] if row['id'] in ids];self.edit=sid['soundEdit']
 def test_edition_score_and_mutations(self):
  self.assertEqual(len(training_sheet(self.rows,self.observed,self.audio,self.edit)),len(self.observed))
  for key in ('missing','extra','private','time','offset','duration','file','bus','subtitles','envelope','text'):
   packet=copy.deepcopy(self.observed);q=next(row for row in packet if row['id'].endswith('.return'))
   if key=='missing':packet.remove(q)
   elif key=='extra':packet.append(dict(q))
   elif key=='private':packet.append(dict(q,id='unscheduled'))
   elif key=='time':q['atMs']+=1
   elif key=='offset':q['sampleOffsetMs']-=1
   elif key=='duration':q['durationMs']+=1
   elif key=='file':q['url']+='wrong'
   elif key=='bus':q['bus']='speech'
   elif key=='subtitles':q['segments'][0]['atMs']+=1
   elif key=='envelope':q['envelope'].pop()
   elif key=='text':q['text']+='?'
   with self.subTest(key=key),self.assertRaises(AssertionError):training_sheet(self.rows,packet,self.audio,self.edit)
if __name__=='__main__':unittest.main()
