"""Approved, route-scoped sound edit; 4 archive records x 2 editions x 2 seats."""
import itertools,json,sys,unittest
from copy import deepcopy
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT),str(ROOT/'tools/qa')]
from checkpoint_preflight import _prefix
from server.campaign import Campaign
from server.media import MediaAccess

class TestTrainingRoom(unittest.TestCase):
 def test_original_choices_and_frozen_source_and_authorised_recording(self):
  c=Campaign.from_disk(ROOT);sid='E07.S01';source=c.audio['E07.L002'];pristine=deepcopy(source)
  counts=0;edits=set()
  for extended,d,v in itertools.product((False,True),(1,2),(1,2)):
   route=json.loads((ROOT/'story/tests/routes/a.json').read_text());route['E01.C01']={'denis':f'D{d}','vera':f'V{v}'}
   w,rev,clock=_prefix(c,route,sid,extended_cut=extended);nextclock=_prefix(c,route,'E07.S02',extended_cut=extended)[2]
   self.assertEqual(nextclock-clock,42000)
   for role,peer in [('denis','vera'),('vera','denis')]:
    grants=MediaAccess(ROOT/'assets');grants.begin(role,(rev,sid));render=lambda:c.project(sid,role,w,{},lambda p:grants.issue(role,p))
    with self.subTest(role=role,d=d,v=v,ext=extended):
     p=render();edit=c.scenes[sid].pop('soundEdit')
     try:old=render()
     finally:c.scenes[sid]['soundEdit']=edit
     self.assertEqual(p['shots'],old['shots']);self.assertEqual({k:v for k,v in p.items() if k!='cues'},{k:v for k,v in old.items() if k!='cues'})
     previous={q['id']:q for q in old['cues']};new=p['cues']
     freeze=next(sh for sh in p['shots'] if sh['id'].startswith('E07.S01.P3'));self.assertEqual((freeze['variant'],freeze['atMs']),(w['flags']['opening.publicClip'],13600))
     archive=[q for q in new if q.get('archive')];self.assertEqual([q['id'] for q in archive], [q['id'] for q in old['cues'] if q.get('archive')]);self.assertTrue(all(q==previous[q['id']] for q in archive))
     sh=[q for q in new if not q.get('archive') and q.get('lineId')];self.assertEqual([(q['lineId'],q['atMs']) for q in sh],[('E07.L002',10073),('E07.L001',15773),('E07.L002',28095),('E07.L003',33274)])
     left,reply,right,last=sh;self.assertEqual(reply['atMs']-freeze['atMs'],2173);self.assertEqual(last,previous[last['id']])
     self.assertEqual((left.get('sampleOffsetMs',0),left['durationMs'],right['sampleOffsetMs'],right['durationMs']),(0,5600,5600,5099));self.assertEqual(left['url'],right['url']);self.assertEqual(left['url'],previous[left['id']]['url'])
     ticket=right['url'].rsplit('/',1)[1];self.assertEqual(grants.resolve(role,ticket),ROOT/source['url'].lstrip('/'));self.assertIsNone(grants.resolve(peer,ticket))
     self.assertEqual(left['envelope']+right['envelope'],source['envelope']);self.assertEqual(left['text']+' '+right['text'],source['text'])
     restored=left['segments']+[{**s,'atMs':s['atMs']+5600,'endMs':s['endMs']+5600} for s in right['segments']]
     self.assertEqual(restored,source['segments']);self.assertEqual(reply['segments'],c.audio['E07.L001']['segments'])
     self.assertTrue(all(a['atMs']+a['durationMs']<=b['atMs'] for a,b in zip(new,new[1:])))
     edits.add(w['flags']['opening.publicClip']);counts+=1
  self.assertEqual(counts,16);self.assertEqual(edits,set('ABCD'));self.assertEqual(c.audio['E07.L002'],pristine)
 def test_edit_cannot_recreate_absent_speaker_or_change_archive(self):
  from server.training_radio import edit_training
  c=Campaign.from_disk(ROOT);edit=c.scenes['E07.S01']['soundEdit'];frag={'id':'archiveOnly','lineId':'E01.L006','archive':True,'atMs':500,'durationMs':940}
  self.assertEqual(edit_training([frag],edit),[frag])
 def test_old_inflight_slots_keep_original_order_and_new_slots_keep_new_cut(self):
  from tempfile import TemporaryDirectory
  from server.game import Game
  from server.store import SaveStore
  sid='E07.S01';c=Campaign.from_disk(ROOT);route=json.loads((ROOT/'story/tests/routes/d.json').read_text())
  for extended,current in itertools.product((False,True),repeat=2):
   # Booleans identify two real authored histories, not a save-schema migration:
   # the older transfer did not set a sound-edit marker.
   old=deepcopy(c)
   if not current:
    old.scenes['E06.S05']['outcomes'][0]['effects']={}
    old.scenes[sid].pop('soundEdit')
   world,steps,base=_prefix(old,route,sid,extended_cut=extended)
   for ms in (12000,17900,30200):
    with self.subTest(legacy=not current,ms=ms,extended=extended),TemporaryDirectory() as loc:
     store=SaveStore(Path(loc));game=Game(old,store,ROOT/'assets',extended_cut=extended)
     tokens={r:game.join({'protocol':Game.VERSION,'nick':'QA '+r,'role':r})[0] for r in ('denis','vera')}
     game.s['world']=deepcopy(world);game.s['sceneRev']=steps+1;game._enter(sid);game.s.update(phase='playing',elapsedMs=ms);game.s['metrics']['cinemaMs']=base+ms;game._save('E07')
     restored=Game(c,SaveStore(Path(loc)),ROOT/'assets',extended_cut=not extended)
     self.assertEqual(restored.s['world'],game.s['world']);self.assertEqual(restored.s['elapsedMs'],ms)
     self.assertEqual(restored.s['metrics']['cinemaMs'],base+ms)
     for r,key in tokens.items():
      p=restored.state(key,fresh=True);self.assertEqual((p['elapsedMs'],p['scene']['id']),(ms,sid))
      rows=[(v['lineId'],v['atMs'],v.get('sampleOffsetMs',0))for v in p['scene']['cues'] if v.get('lineId','').startswith('E07.')]
      self.assertEqual(rows,[('E07.L002',10073,0),('E07.L001',15773,0),('E07.L002',28095,5600),('E07.L003',33274,0)] if current else [('E07.L001',10073,0),('E07.L002',22445,0),('E07.L003',33274,0)])
