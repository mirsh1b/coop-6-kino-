"""Both regular clients keep their own visual grants on the true entry to E04."""
import json,unittest
from pathlib import Path
from server.campaign import Campaign
from server.rules import initial_world
ROOT=Path(__file__).resolve().parents[2]
class WheelGrant(unittest.TestCase):
 def test_only_the_driver_gets_this_scored_hand(self):
  c=Campaign.from_disk(ROOT)
  for route in ['a','b','c']:
   w=initial_world();sid=c.start;tm=0;seen=set()
   route=json.loads((ROOT/'story/tests/routes'/(route+'.json')).read_bytes())
   while sid and sid!='E04.S01':
    self.assertNotIn(sid,seen);seen.add(sid);w['visited'].append(sid)
    s=c.scenes[sid];decision=s.get('decision');old=dict(w['actors']);pair=route[decision['key']] if decision else {}
    tm+=s['durationMs'];nxt=c.transition(sid,w,pair)
    if decision:w['history'][decision['key']]={'scene':sid,'answers':dict(pair),'actors':old,'next':nxt,'atMs':tm}
    sid=nxt
   self.assertEqual(sid,'E04.S01')
   for role,suffix in [('denis',[1,3,5]),('vera',[2,4,6])]:
    requested=[];slate=c.project(sid,role,w,{},lambda p:requested.append(p) or p)['shots']
    self.assertEqual([q['id'] for q in slate],['E04.S01.P%02d'%i for i in suffix])
    self.assertEqual(sum(q['durationMs'] for q in slate),46000)
    for q in slate:
     clip=q['visual']['clipUrl'];self.assertIn(clip,requested);actors=json.loads((ROOT/clip).read_bytes())['actors']
     self.assertEqual(any('digitPose' in h for a in actors.values() for h in a.get('hands',{}).values()),role=='denis')
     if role=='denis':self.assertEqual(set(actors),{'denis'});self.assertEqual(set(actors['denis']['hands']['l']['digitPose']['joints']),{'thumb_01','thumb_02','index_02','middle_01','ring_01','pinky_01'})
    for i in ({1,2,3,4,5,6}-set(suffix)):self.assertNotIn('assets/visual/clips/e04_e04_s01_p%02d.json'%i,requested)
if __name__=='__main__':unittest.main()
