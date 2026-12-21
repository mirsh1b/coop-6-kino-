"""Existing recipe A reaches S02D; only its own external folio is ever granted."""
from pathlib import Path
import json,unittest
from server.campaign import Campaign
from server.rules import initial_world
ROOT=Path(__file__).resolve().parents[2]
class SeparateAccounts(unittest.TestCase):
 def setUp(self):self.c=Campaign.from_disk(ROOT)
 def test_ordinary_projection(self):
  c=self.c;w=initial_world();route=json.loads((ROOT/'story/tests/routes/a.json').read_bytes());sid=c.start;seen=set();clock=0
  while sid and sid!='E09.S02D':
   self.assertNotIn(sid,seen);seen.add(sid);w['visited'].append(sid);s=c.scenes[sid];decision=s.get('decision');old=dict(w['actors']);pair=route[decision['key']] if decision else {};clock+=s['durationMs'];target=c.transition(sid,w,pair)
   if decision:w['history'][decision['key']]={'scene':sid,'answers':dict(pair),'actors':old,'next':target,'atMs':clock}
   sid=target
  self.assertEqual(sid,'E09.S02D')
  for role,nums in [('denis',[1,3,5]),('vera',[2,4,6])]:
   x=c.project(sid,role,w,{},lambda p:p);self.assertEqual(sum(q['durationMs'] for q in x['shots']),47000);self.assertEqual([q['visual']['clipUrl'] for q in x['shots']],[f'assets/visual/clips/ce09s02dp{n:02}.json' for n in nums]);self.assertEqual(any(q.get('lineId')=='E09.L160' for q in x['cues']),role=='vera')
 def test_four_flag_combinations_x_two_seats_x_three_plans(self):
  for direct,kept,correct in [(True,False,False),(False,True,False),(False,False,True),(False,False,False)]:
   w=initial_world();w['flags'].update({'pap.release':direct,'pap.kept':kept,'pap.corrected':correct})
   for role in ['denis','vera']:
    shots=self.c.project('E09.S02D',role,w,{},lambda p:p)['shots']
    for ix,q in enumerate(shots):
     src='original' if ix==2 else 'sender'
     if not direct:src=('kept' if ix==2 else 'held') if kept or correct else ('fragment' if ix==2 else 'desk')
     imgs=[z['photoUrl'] for z in q['visual'].get('portraits',[])];self.assertEqual(imgs,[] if role=='denis' else [f'assets/visual/portraits/press_record_{src}.webp'])
if __name__=='__main__':unittest.main()
