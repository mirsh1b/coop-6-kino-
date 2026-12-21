"""The same story choice projects two physically distinct role views, never
the props of the unchosen pair. This reports clocks/grants, not film acceptance."""
from pathlib import Path
import json,unittest,sys,struct
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT)]
from server.campaign import Campaign
from server.media import MediaAccess
from tools.qa.checkpoint_preflight import _prefix
def assert_pair(test,code,expected):
 sc='E05.S02';roles=('denis','vera');c=Campaign.from_disk(ROOT);plan=json.loads((ROOT/'story/tests/routes/a.json').read_bytes());plan['E05.C01']={'denis':'D'+code[0],'vera':'V'+code[1]};w,*_=_prefix(c,plan,sc);test.assertEqual(w['flags']['cover.pair'],code)
 clips=[];seq=2*((int(code[0])-1)*3+int(code[1])-1)+1
 for i,r in enumerate(roles):
  access=MediaAccess(ROOT/'assets');access.begin(r,(sc,r))
  sh=c.project(sc,r,w,{},lambda p:access.issue(r,p))['shots'];test.assertEqual([(x['atMs'],x['durationMs'])for x in sh],[(0,23000),(23000,18000),(41000,15000)])
  test.assertEqual(sh[0]['id'],sc+'.P%02d'%(seq+i));v=sh[0]['visual'];test.assertEqual(v['variant'],code)
  token=v['clipUrl'].split('/')[-1];file=access.resolve(r,token);test.assertIsNone(access.resolve(roles[1-i],token));test.assertEqual(file.stem,'e05_pair_'+code+'_'+'dv'[i]);q=json.loads(file.read_bytes());clips.append(q)
  glb=access.resolve(r,v['dressing']['modelUrl'].split('/')[-1]).read_bytes();j=json.loads(glb[20:20+struct.unpack_from('<I',glb,12)[0]]);nodes={n['name'] for n in j['nodes']}
  test.assertEqual({name for name in nodes if name.startswith('pair')},set(expected));test.assertEqual({k for k in q['props'] if k.startswith('pair')},set(expected))
  test.assertEqual(q['duration'],23);test.assertTrue(all(q['actors'][role].get('costume')=='everyday' for role in roles))
 test.assertEqual(clips[0]['actors'],clips[1]['actors']);test.assertEqual(clips[0]['props'],clips[1]['props']);test.assertNotEqual(clips[0]['camera'],clips[1]['camera'])
class PublicCounter(unittest.TestCase):
 def test_branch_13(self):assert_pair(self,'13',('pair13_tray','pair13_cubby','pair13_glass','pair13_public_card'))
if __name__=='__main__':unittest.main()
