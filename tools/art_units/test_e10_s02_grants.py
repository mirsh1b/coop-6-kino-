"""Actual host grants: three possible witness pages, no foreign screen, no invented live performer."""
from pathlib import Path
import sys,unittest
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from server.campaign import Campaign
from server.rules import initial_world
class TestCeremony(unittest.TestCase):
 def test_real_paths(self):
  c=Campaign.from_disk(ROOT)
  for tag in ('cell','lens','correction','unknown'):
   for reserve in (True,False):
    for seat in ('denis','vera'):
     w=initial_world(); w['flags'].update({'zolo.clip':tag,'reserve.verified':reserve,'final.reinforced':reserve,'final.local':False})
     shots=c.project('E10.S02',seat,w,{},lambda p:p)['shots'];v=[s.get('visual',{}) for s in shots]
     self.assertEqual(sum('e10_key_' in x.get('dressing',{}).get('modelUrl','') for x in v),int(reserve))
     e=next(x for x in v if 'ceremony_papers' in x.get('dressing',{}).get('modelUrl',''))
     actual={p['node']:Path(p['photoUrl']).name for p in e['portraits']}
     self.assertEqual(actual.get('ceremony_g06'),'e10_g06_official.webp')
     self.assertEqual(actual.get('ceremony_paper'),'e10_text_approved.webp' if seat=='denis'else ('e10_text_'+tag+'.webp' if tag!='unknown'else None))
     self.assertNotIn('g06',[p['role'] for p in e['cast']])
 def test_survivor(self):
  c=Campaign.from_disk(ROOT)
  for who in ('denis','vera'):
   w=initial_world();w['status'][who]='dead';w['flags']['zolo.clip']='cell'
   for seat in ('denis','vera'):
    ss=c.project('E10.S02',seat,w,{},lambda p:p)['shots'];e=next(s['visual'] for s in ss if 'ce10s02p1' in s.get('visual',{}).get('clipUrl',''));self.assertNotIn(who,[p['role'] for p in e['cast']])
if __name__=='__main__':unittest.main()
