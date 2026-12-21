"""Role-local GLBs and stitched cart/performer physics on both legitimate cuts."""
from pathlib import Path
import json,unittest,sys,struct
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT)]
from server.campaign import Campaign
from server.media import MediaAccess
from tools.qa.checkpoint_preflight import _prefix
def load(p):return json.loads(Path(p).read_bytes())
def nodes(p):
 raw=p.read_bytes();return {n['name'] for n in json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])['nodes']}
def media(access,role,v):return access.resolve(role,v.split('/')[-1])
class StationaryPlatform(unittest.TestCase):
 def test_both_earned_cuts_both_seats(self):
  c=Campaign.from_disk(ROOT);sc='E06.S02';base=ROOT/'story/tests/routes'
  for recipe,check in [('a',True),('r2b2',False)]:
   w,*_=_prefix(c,load((base if check else ROOT/'tools/qa/scene_recipes')/(recipe+'.json')),sc);self.assertIs(w['flags']['brace.checked'],check)
   for i,role in enumerate(('denis','vera')):
    access=MediaAccess(ROOT/'assets');access.begin(role,(sc,role))
    shots=[q for q in c.project(sc,role,w,{},lambda p:access.issue(role,p))['shots'] if q['id'] != sc+'.P90']
    self.assertEqual([(q['atMs'],q['durationMs']) for q in shots],[(0,18000),(18000,22000),(40000,16000)])
    self.assertEqual([q['id'] for q in shots],['%s.P%02d'%(sc,n+i) for n in ((1,5,9) if check else (3,7,9))])
    files=[media(access,role,q['visual']['clipUrl']) for q in shots];clips=list(map(load,files));first,middle,tail=clips
    self.assertEqual(files[-1].name,('ce06s02p%02d.json'%(9+i)) if check else 'e06_wait_fixed_'+role[0]+'.json')
    other=('vera','denis')[i]
    for q in shots:self.assertIsNone(media(access,other,q['visual']['clipUrl']))
    for idx,clip in enumerate(clips[1:]):
     nd=nodes(media(access,role,shots[idx+1]['visual']['dressing']['modelUrl']))
     self.assertNotIn(('v_private_return','d_call_card')[i],nd)
     self.assertIs(('relief_worn_chock' in nd),not check)
    if check:continue
    for name in ('shelter_folded_platform','board_axle_f','board_axle_r','wash_mark','holder_pencil'):
     tracks=[q['props'][name]['transform'] for q in clips];v=tracks[0][-1][1:]
     self.assertTrue(all(k[1:]==v for track in tracks[1:] for k in track),name)
    cut=middle['props']['relief_worn_chock']['transform'];self.assertGreater(cut[-1][2]-cut[0][2],.06)
    self.assertEqual(cut[-1][1:],tail['props']['relief_worn_chock']['transform'][0][1:])
    for name in ('anton','porterb'):
     old=middle['actors'][name];new=tail['actors'][name];self.assertEqual(old['root'][-1][1:],new['root'][0][1:])
     for side,v in old['feet'].items():self.assertEqual(v[-1][1:],new['feet'][side][0][1:])
    self.assertEqual(middle['camera'][-1][1:],tail['camera'][0][1:])
    self.assertEqual(middle['actors']['anton']['hands']['r']['keys'][-1][1:],tail['actors']['anton']['hands']['r']['keys'][0][1:])
if __name__=='__main__':unittest.main()
