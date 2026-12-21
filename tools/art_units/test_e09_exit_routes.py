"""Actual view and ambient cue authorization; untouched loss/wound plans remain outside the handoff."""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from server.campaign import Campaign
from server.rules import initial_world
from unittest import TestCase,main
class ExitRoutes(TestCase):
 def test_sound_and_role_tickets(self):
  a=Campaign.from_disk(ROOT)
  for s in ('denis','vera'):
   for outcome in ('safe','loss','wound'):
    with self.subTest(role=s,outcome=outcome):
     w=initial_world();w['flags'].update({'inside':'denis','lead.result':outcome,'E09.C04.denis':'STAY','E09.C04.vera':'HOLD'})
     p=a.project('E09.S05',s,w,{},lambda x:x);plans=[q['id'] for q in p['shots'] if 'e09_exit_' in q.get('visual',{}).get('clipUrl','')]
     both={'denis':['E09.S05.P01','E09.S05.P09'],'vera':['E09.S05.P02','E09.S05.P10']}[s]
     self.assertEqual(plans,both if outcome=='safe' else both[:1]);hits=[q for q in p['cues'] if q.get('fxId')=='FX.33'];self.assertEqual(len(hits),int(outcome=='safe'))
     self.assertIn('E09.S05.Q009',{q['id'] for q in p['cues'] if q.get('lineId')=='E09.L140'})
     for fx in hits:
      self.assertEqual(fx['atMs'],9640);self.assertLess(fx['atMs']+fx['durationMs'],10500);self.assertTrue((ROOT/fx['url']).is_file())
      self.assertLessEqual(max(q['atMs']+q['durationMs'] for q in p['cues'] if q.get('lineId') and q['atMs']<9640),9640)
     for q in p['shots']:
      g=q.get('visual',{});p=g.get('dressing',{}).get('modelUrl','')
      if 'e09_exit_' in p:self.assertTrue(p.endswith('_'+s[0]+'.glb') and not g.get('portraits'))
if __name__=='__main__':main()
