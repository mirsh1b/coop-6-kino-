"""Role-isolated inspection surfaces and no injured on-site silhouette."""
from pathlib import Path
import unittest
from server.campaign import Campaign
from server.rules import initial_world
ROOT=Path(__file__).resolve().parents[2]
class E07Garage(unittest.TestCase):
 def test_dressing_and_non_duped_remote_film(self):
  c=Campaign.from_disk(ROOT)
  for wounded in (None,'denis','vera'):
   w=initial_world();w['visited']=['E01.S01','E01.S02A','E07.S01'];w['flags']['opening.publicClip']='A'
   if wounded:w['status'][wounded]='wounded'
   for role,sid in (('denis','E07.S01.P17'),('vera','E07.S01.P18')):
    with self.subTest(wounded=wounded,role=role):
     q=c.project('E07.S01',role,w,{},lambda p:p)
     see=next(x['visual'] for x in q['shots'] if x['id']==sid)
     self.assertEqual(see['dressing']['modelUrl'],f'assets/visual/e07_garage_{role[0]}_local.glb')
     cast={a['role'] for a in see['cast']}
     self.assertEqual(cast,{'denis','vera','gleb','driver'}-{wounded})
if __name__=='__main__':unittest.main()
