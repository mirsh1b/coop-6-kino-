"""A continuous four-shot sequence per seat: movable board, single real metal item, releases and persistent state."""
import sys,json,unittest,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'tools/art_support'))
from e05_perform import M,Z,D,V,L,lookup,location,produce
from e05_s09 import score
class PhysicalReturn(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.rows,cls.clips=produce(9);cls.a,cls.p,_,_=score()
 def clip(self,i):return self.clips[self.rows[f'E05.S09.P{i:02}']['clip']]
 def test_published_eight_views_continuous_two_seats_and_no_swap(self):
  unit=json.loads((ROOT/'art/units/E05.json').read_text())['shots'];self.assertEqual(len(self.rows),8)
  for s,r in self.rows.items():self.assertEqual(unit[s],r);self.assertEqual(json.loads((ROOT/r['clip']).read_text()),self.clips[r['clip']])
  for i in (1,3,5,7):
   d,v=self.clip(i),self.clip(i+1);self.assertNotEqual(d['camera'],v['camera']);self.assertEqual(d['props'],v['props'])
   self.assertEqual(list(k for k in d['props'] if 'thimble' in k),['thimble'])
  self.assertEqual(sum(self.clip(i)['duration'] for i in (1,3,5,7)),60)
  self.assertEqual(self.clip(3)['duration'],12);self.assertGreaterEqual(len(self.clip(3)['camera']),6)
 def test_tilt_roll_palm_cloth_and_only_then_release_board(self):
  o=self.p['thimble'];board=self.p['box_insert']['transform'];chain=o['holdChain']
  self.assertEqual([(h['actor'],h['hand']) for h in chain],[(M,'r'),(Z,'l')])
  self.assertEqual(location(self.p,'thimble',0),(-.14,.155,.821));self.assertGreater(lookup(board,6.99)[3],65)
  self.assertLess(lookup(board,11)[3],20);self.assertGreater(location(self.p,'box_insert',11)[2],1.12)
  self.assertLess(location(self.p,'thimble',14.15)[1],0);self.assertEqual(lookup(chain[0]['weight'],14.5),[1])
  self.assertEqual(lookup(chain[0]['weight'],17.40),[0]);self.assertEqual(lookup(chain[1]['weight'],17.40),[0])
  self.assertLess(math.dist(location(self.p,'thimble',17.40),location(self.p,'napkin',17.40)),.025)
  self.assertGreater(lookup(board,17.4)[3],15);self.assertAlmostEqual(lookup(board,21.5)[3],0)
  for t in (0,15,21,28,44,60):self.assertEqual(location(self.p,'blue_thread',t),location(self.p,'blue_thread',0))
 def test_woman_alone_keeps_possession_and_chair_forward(self):
  seq=self.p['thimble']['holdChain'][1]['weight']
  self.assertEqual(lookup(seq,45),[0]);self.assertEqual(lookup(seq,47.2),[1]);self.assertEqual(lookup(seq,60),[1])
  old_rows,old=produce(8);last=old[old_rows['E05.S08.P08']['clip']]
  for role,row in last['actors'].items():self.assertEqual(row['root'][-1][1:],self.clip(1)['actors'][role]['root'][0][1:])
  for what in ('hall_chair','coat_chair','tea_cup','cloth_bag','card_vera'):
   self.assertEqual(last['props'][what]['transform'][-1][1:],self.clip(1)['props'][what]['transform'][0][1:])
  for foot in ('r','l'):
   self.assertEqual(last['actors'][M]['feet'][foot][-1][1:],self.clip(1)['actors'][M]['feet'][foot][0][1:]);self.assertEqual(lookup(self.a[M]['feet'][foot],2),lookup(self.a[M]['feet'][foot],0))
