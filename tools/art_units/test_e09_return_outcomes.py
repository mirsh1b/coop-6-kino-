"""Check real legal decisions and the authorized cameras; no visual acceptance."""
import json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; sys.path[:0]=[str(ROOT),str(ROOT/'tools/qa'),str(Path(__file__).resolve().parent)]
from checkpoint_preflight import _prefix
from server.campaign import Campaign
from e04_reels import at
from math import dist
class ReturnOutcomes(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.c=Campaign.from_disk(ROOT)
 def visit(self,kind):
  recipe='a' if kind=='wound' else 'h3';r=json.loads((ROOT/f'story/tests/routes/{recipe}.json').read_bytes())
  if kind=='wound':r['E09.C04']['vera']='MOVE'
  return _prefix(self.c,r,'E09.S06')[0]
 def check(self,kind):
  w=self.visit(kind);self.assertEqual(w['status']['asya'],'wounded' if kind=='wound' else 'dead');lenses=[]
  for i,s in enumerate(('denis','vera')):
   v=self.c.project('E09.S06',s,w,{},lambda p:p);sh=v['shots'][0];n=(3 if kind=='wound' else 5)+i;visual=sh['visual'];g=json.loads((ROOT/'art/units/E09.json').read_bytes())['shots'][sh['id']];expected=g['clip'];expected=g.get('lossLampReturn',{}).get(w['flags']['inside'],expected) if w['flags'].get('lead.result')=='loss' else expected;self.assertEqual(visual['clipUrl'],expected);q=json.loads((ROOT/visual['clipUrl']).read_bytes());lenses.append(q['camera']);self.assertEqual((q['duration'],sh['atMs'],sh['durationMs']),(10,0,10000));self.assertFalse(any(c.get('speaker')=='asya' and not c.get('archive') for c in v['cues']));cast={a['role']for a in visual['cast']};self.assertEqual('asya' in cast,kind=='wound');self.assertIn('care_worker',cast);self.assertFalse(visual.get('portraits'));self.assertFalse(cast & {who for who,state in w['status'].items() if state=='dead'});
   self.assertTrue((ROOT/visual['dressing']['modelUrl']).is_file());self.assertEqual(q['props']['field_recorder']['transform'][0][1:],q['props']['field_recorder']['transform'][-1][1:]);owner='older' if kind=='wound' else 'care_worker';kp=q['actors'][owner]['hands']['r']['keys'];p=q['props']['record_pouch']['transform'];self.assertTrue(all(dist(a[1:4],b[1:4])<.044 for a,b in zip(kp,p) if a[4]>=.98));self.assertEqual(kp[0][4],1);self.assertEqual(kp[-1][4],0)
   if kind=='wound':self.assertEqual(q['props']['r7_shoulder_throw']['worn']['actor'],'asya');self.assertTrue(all(-.24<=v[1]<=-.20 for v in q['actors']['asya']['drop']));self.assertTrue(all(len({tuple(z[1:]) for z in foot})==1 for foot in q['actors']['asya']['feet'].values()));self.assertTrue(all(h['pad']=='palm_locked' for h in q['actors']['asya']['hands'].values()));self.assertEqual(q['actors']['care_worker']['hands']['r']['keys'][-1][-1],0)
   else:self.assertNotIn('asya',q['actors']);self.assertFalse(any(v[1] for v in q['props']['r7_shoulder_throw']['visible']))
  self.assertGreater(dist(lenses[0][0][1:4],lenses[1][0][1:4]),1.5)
 def test_wound(self):self.check('wound')
 def test_loss(self):self.check("loss")
if __name__=='__main__':unittest.main()
