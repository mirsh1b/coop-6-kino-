import json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from server.campaign import Campaign
from server.rules import initial_world
class Solo(unittest.TestCase):
 def test_no_phantom_and_old_saves(self):
  c=Campaign.from_disk(ROOT)
  for state,actor,carrier in [('healthy','denis','denis'),('wounded','denis','hall_receiver'),('dead','timur','timur'),('dead','asya','asya'),('dead','lida','lida')]:
   for vera in ('healthy','wounded','dead'):
    if state=='dead' and vera=='dead':continue
    for edition in ('old','standard'):
     for seat in ('denis','vera'):
      w=initial_world();w['status'].update(denis=state,vera=vera);w['actors']['denis']=actor
      if vera=='dead':w['actors']['vera']='lida'
      if edition=='standard':w['flags']['edition.standard50']=True
      before=json.dumps(w,sort_keys=True)
      def scene(v):return next(q for q in c.project('E10.S02',seat,v,{},lambda p:p)['shots'] if q['atMs']==0)
      shot=scene(w);self.assertEqual(scene(json.loads(before)),shot);self.assertEqual(json.dumps(w,sort_keys=True),before);self.assertEqual(shot['durationMs'],14000)
      vis=shot['visual'];self.assertTrue(vis['clipUrl'].endswith('solo_'+seat[0]+'.json'));cast=[q['role'] for q in vis['cast']];self.assertEqual(set(cast)&{'denis','hall_receiver','timur','asya','lida'},{carrier});self.assertEqual('adultb' in cast,carrier!='hall_receiver');self.assertEqual('vera' in cast,vera=='healthy');self.assertNotIn('reserve_lead',cast)
      self.assertEqual(len([q for q in vis['cast'] if q['modelUrl'].endswith('actor15.glb')]),1)
if __name__=='__main__':unittest.main()
