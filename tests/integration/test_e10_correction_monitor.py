"""Both real correction exports, their own old source, and precisely one private role grant."""
from pathlib import Path
import json,unittest,sys
from server.campaign import Campaign
from server.rules import initial_world
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'tools/art_units'))
from e10_s02_archive_exports import check
class Correction(unittest.TestCase):
 def test_material_identity(self):
  received=set();source=set();c=Campaign.from_disk(ROOT)
  for off,seat in enumerate(('denis','vera')):
   w=initial_world();w['visited']=['E01.S03','E01.S04','E10.S02'];w['flags'].update({'E01.C02.denis':'D3','zolo.clip':'correction'});w['history']['E01.C02']={'scene':'E01.S03','answers':{'denis':'D3','vera':'V1'}}
   def q(w):return next(s for s in c.project('E10.S02',seat,w,{},lambda p:p)['shots'] if s['atMs']==14000)
   sh=q(json.loads(json.dumps(w)));self.assertEqual((sh['id'],sh['durationMs']),('E10.S02.P'+('11','12')[off],10000));p=sh['visual']['portraits'];self.assertEqual(len(p),1);self.assertEqual(p[0]['node'],'contest_screen');self.assertEqual(p[0]['photoUrl'],f'assets/visual/portraits/e10_correction_{seat[0]}.webp');self.assertEqual(p[0]['atlas'],{'cols':10,'rows':12,'fps':12,'frames':120});n,m,sha=check(ROOT/p[0]['photoUrl']);self.assertEqual(n,120);self.assertGreaterEqual(m,100);received.add(sha)
   first=next(s for s in c.project('E01.S04',seat,w,{},lambda p:p)['shots'] if s['id']==f'E01.S04.P0{off+5}');self.assertEqual(first['variant'],'D3');self.assertNotIn('portraits',first['visual']);source.add(first['visual']['clipUrl']);self.assertNotIn('portraits',q({**w,'visited':['E10.S02','E01.S04']})['visual']);w['history']['E01.C02']['answers']['denis']='D1';self.assertNotIn('portraits',q(w)['visual'])
  self.assertEqual(len(received),2);self.assertEqual(len(source),2)
if __name__=='__main__':unittest.main()
