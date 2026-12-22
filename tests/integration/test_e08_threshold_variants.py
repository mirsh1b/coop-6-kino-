"""Private host tickets and actual reachable decision histories, not viewer sign-off."""
from pathlib import Path
from copy import deepcopy
import json,sys,unittest
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT)]
from server.campaign import Campaign
from server.media import MediaAccess
from story.tests.test_e07_receipt_review import route
def data(path):return json.loads((ROOT/path).read_bytes())
class Threshold(unittest.TestCase):
 def test_both_real_seats_across_four_actual_decision_histories(self):
  c=Campaign.from_disk(ROOT);s='E08.S06';old='E08.S05';w,_=route(c,old)
  for d,v,first,person in [('D2','V1',1,'denis'),('D1','V2',3,'vera'),('D1','V1',5,None),('D2','V2',5,None)]:
   state=deepcopy(w);answers={'denis':d,'vera':v}
   for r in answers:self.assertIn(answers[r],{o['id']for o in c.options(old,r,state,{},lambda p:p)['options']})
   self.assertEqual(c.transition(old,state,answers),s)
   if person:self.assertEqual(state['status'][person],'wounded')
   for role,n,tail in [('denis',first,7),('vera',first+1,8)]:
    md=MediaAccess(ROOT/'assets');md.begin(role,(s,role,first));paths=[]
    def ticket(p):
     paths.append(p);return md.issue(role,p)
    dto=c.project(s,role,state,{},ticket,lambda p:md.cache_key(role,p));rows=dto['shots'];self.assertEqual([(i['atMs'],i['durationMs'])for i in rows],[(0,20000),(20000,10000)])
    self.assertEqual([x['id']for x in rows],[f'{s}.P{n:02}',f'{s}.P{tail:02}'])
    a,b=[i['visual']for i in rows];self.assertEqual(set(o['role']for o in a['cast']),{'denis','vera','adulta','adultb'});other='vera' if role=='denis'else'denis'
    for field,want in [(a['clipUrl'],f'e08_threshold_p{n:02}.json' if person else f'e08_canopy_s06p{n:02}.json'),(a['dressing']['modelUrl'],f'e08_threshold_r{(first+1)//2}.glb' if person else 'e08_canopy_exit.glb'),(b['clipUrl'],f'e08_exit_wrap_r{(first+1)//2}p{tail:02}.json' if person else f'e08_canopy_s06p{tail:02}.json'),(b['dressing']['modelUrl'],f'e08_threshold_r{(first+1)//2}.glb' if person else 'e08_canopy_exit.glb')]:
     key=field.rsplit('/',1)[1];self.assertEqual(md.resolve(role,key).name,want);self.assertIsNone(md.resolve(other,key))
    self.assertEqual(len([p for p in paths if '/clips/e08_threshold_' in p]),int(bool(person)));self.assertFalse(any('/lod/'in p for p in paths))
 def test_exact_common_camera_skeletal_and_property_entry_exit(self):
  for i in [1,2,3,4]:
   side=(i-1)%2;n=5+side;n2=7+side;out=data(f'assets/visual/clips/e08_threshold_p{i:02}.json')
   prev=data(f'assets/visual/clips/e08_canopy_s05p{n:02}.json');nxt=data(f'assets/visual/clips/e08_canopy_s06p{n2:02}.json')
   for left,right in [(prev,out),(out,nxt)]:
    self.assertEqual(left['camera'][-1][1:],right['camera'][0][1:])
    for r,a in left['actors'].items():
     b=right['actors'][r]
     for fld in ['root','neck','spine','drop']:
      if fld in a and fld in b:self.assertEqual(a[fld][-1][1:],b[fld][0][1:])
     for s in 'lr':self.assertEqual(a['feet'][s][-1][1:],b['feet'][s][0][1:])
    for nm in left['props'].keys() & right['props'].keys():
     for k in ('transform','visible'):
      if k in left['props'][nm] and k in right['props'][nm]:self.assertEqual(left['props'][nm][k][-1][1:],right['props'][nm][k][0][1:])
   self.assertTrue(all(abs(v)<1e-10 for v in out['props']['night_wet_cover']['transform'][-1][1:7]))
 def test_isolated_grants_preserve_the_other_six_clips_and_scene_text(self):
  row=data('tools/art_units/e08_threshold_variants_map.json')['shots'];self.assertEqual(set(row),{f'E08.S06.P{i:02}'for i in range(1,5)})
  for n in range(1,5):
   x=row[f'E08.S06.P{n:02}'];self.assertTrue(x['variantOnly']);self.assertEqual(list(x['performances']),['R1' if n<3 else 'R2'])
   c=data(next(iter(x['performances'].values()))['clip']);self.assertEqual(c['clock'],'shot');self.assertEqual(c['duration'],20);self.assertEqual(c['props']['thresh_wrap']['worn']['actor'],'denis' if n<3 else 'vera')
   self.assertEqual('thresh_receiver' in c['props'],n<3)
if __name__=='__main__':unittest.main()
