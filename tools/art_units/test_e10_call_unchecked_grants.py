"""Four real response pairs: only the verified route receives W; all P data uses the opaque sleeve."""
import json,sys,unittest,struct
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from server.campaign import Campaign
from server.rules import initial_world
from server.media import MediaAccess
class UncheckedCall(unittest.TestCase):
 def test_verified_and_unchecked_route_pairs(self):
  c=Campaign.from_disk(ROOT);base=json.loads((ROOT/'story/tests/routes/a.json').read_text())
  for pair in [('D1','V1'),('D1','V2'),('D2','V1'),('D2','V2')]:
   route={**base,'E10.C02':dict(zip(('denis','vera'),pair))};w=initial_world();sid=c.start;time=0
   while sid!='E10.S03':
    q=c.scenes[sid];d=q.get('decision');w['visited'].append(sid);old=dict(w['actors']);a=route[d['key']] if d else {}
    if d:
     first='vera' if d.get('order')=='veraFirst' else 'denis'
     for r in ('denis','vera'):
      pending={first:a[first]} if d.get('order','parallel')!='parallel' and r!=first else {}
      self.assertIn(a[r],{v['id'] for v in c.options(sid,r,w,pending)['options']})
    n=c.transition(sid,w,a);time+=q['durationMs']
    if d:w['history'][d['key']]=dict(scene=sid,answers=a,actors=old,next=n,atMs=time)
    sid=n
   good=pair==('D2','V1');self.assertEqual(w['flags'].get('record.checked') is True,good)
   media=MediaAccess(ROOT/'assets')
   for i,(r,o) in enumerate([('denis','vera'),('vera','denis')]):
    media.begin(r,('E10',r,pair));s=c.project(sid,r,w,{},lambda p:media.issue(r,p),lambda p:media.cache_key(r,p))
    it=s['shots'];self.assertEqual([(t['atMs'],t['durationMs']) for t in it],[(0,13000),(13000,14000)])
    self.assertEqual(it[0]['id'],f'E10.S03.P0{(1 if good else 3)+i}');self.assertEqual(it[1]['id'],f'E10.S03.P0{5+i}');self.assertTrue(all(not t.get('missingAudio') for t in s['cues']))
    v=it[0]['visual']
    for name in ('clipUrl','dressing'):
     item=v[name];url=item['modelUrl'] if isinstance(item,dict) else item
     cap=url.rsplit('/',1)[1];file=media.resolve(r,cap)
     self.assertTrue(file and file.is_file());self.assertIsNone(media.resolve(o,cap))
     if name=='dressing':
      self.assertEqual(file.name,'e10_quiet_call.glb' if good else 'e10_quiet_call_unchecked.glb')
      if not good:
       data=file.read_bytes();doc=json.loads(data[20:20+struct.unpack_from('<I',data,12)[0]])
       txt=json.dumps(doc,ensure_ascii=False)
       self.assertIn('call_photo_back',txt);self.assertNotIn('call_verified_marker',txt);self.assertNotIn('call_archive_still_safe',txt)
    self.assertFalse(v.get('portraits'))
if __name__=='__main__':unittest.main()
