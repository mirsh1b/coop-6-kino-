"""One shared branch-specific and one single-role observation; an omitted cue must request no private resource."""
from pathlib import Path
import itertools,json,sys,os,unittest
root=Path(os.environ.get('PATROL_GAME_ROOT',str(Path(__file__).resolve().parents[2]))).resolve()
stage=Path(os.environ.get('PATROL_CONDITIONAL_STAGE',str(root))).resolve();sys.path.insert(0,str(root));sys.path.insert(0,str(root/'tools/audio'))
from audio_master import decode,rms
from server.campaign import Campaign
from server.rules import initial_world
def f(k):
 p=stage/k;return p if p.is_file() else root/k
def load(k):return json.loads(f(k).read_bytes())
class ConditionalPracticals(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.c=Campaign.from_disk(root);cls.c.foley=load('audio/foley.json')
  for ep in ('E03','E05'):cls.c.scenes.update(load('story/episodes/'+ep+'.json')['scenes'])
 def check(self,sid,seat,flags,k,at,expected):
  w=initial_world();w['flags'].update(flags);grants=[]
  def grant(p):grants.append(p);return p
  s=self.c.project(sid,seat,w,{},grant);key=self.c.foley[k]['url'].lstrip('/')
  self.assertEqual([(q['atMs'],q['url'])for q in s['cues'] if q.get('fxId')==k],[(at,key)]if expected else [])
  self.assertEqual(key in grants,expected)
  if not expected:self.assertNotIn(key,json.dumps(s))
 def test_nine_joint_pairs_two_seats(self):
  for (d,v),seat in itertools.product(itertools.product('123',repeat=2),('denis','vera')):
   pair=d+v;self.check('E05.S02',seat,{'cover.pair':pair},'FX.39',17020,pair=='11')
 def test_private_single_seat_two_states_and_old_absent_flag(self):
  for flag,seat in itertools.product([True,False,None],['denis','vera']):
   self.check('E03.S04',seat,{} if flag is None else {'map.checked':flag},'FX.40',13400,flag is True and seat=='vera')
 def test_two_graphite_strokes_have_quiet_separation_and_no_click(self):
  y=decode(f(self.c.foley['FX.40']['url'].lstrip('/')));self.assertEqual(len(y),1720*24)
  for a,b in [(100,450),(1450,1650)]:self.assertGreater(rms(y[a*24:b*24]),.002)
  self.assertLess(rms(y[830*24:1370*24]),.0001);self.assertLess(max(abs(y)),.07)
  b=decode(f(self.c.foley['FX.39']['url'].lstrip('/')));self.assertGreater(rms(b[:150*24]),.004);self.assertLess(max(abs(b)),.06);self.assertLess(rms(b[300*24:]),.0002)
if __name__=='__main__':unittest.main()
