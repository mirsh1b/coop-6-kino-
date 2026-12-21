"""Use the production campaign and role-scoped media from three genuine histories."""
import json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from server.campaign import Campaign
from server.rules import initial_world
from server.media import MediaAccess
class TwoViews(unittest.TestCase):
 def test_reachable_and_private(self):
  c=Campaign.from_disk(ROOT);base=json.loads((ROOT/'story/tests/routes/a.json').read_text())
  for i,ans in enumerate([('D2','V2'),('D3','V2'),('D1','V1')]):
   route={**base,'E06.C03':dict(zip(('denis','vera'),ans))};w=initial_world();sid=c.start;time=0
   while sid!='E06.S04':
    q=c.scenes[sid];d=q.get('decision');w['visited'].append(sid);old=dict(w['actors']);a=route[d['key']] if d else {}
    if d:
     first='vera' if d.get('order')=='veraFirst' else 'denis'
     for r in ('denis','vera'):
      pending={first:a[first]} if d.get('order','parallel')!='parallel' and r!=first else {}
      self.assertIn(a[r],{v['id'] for v in c.options(sid,r,w,pending)['options']})
    n=c.transition(sid,w,a);time+=q['durationMs']
    if d:w['history'][d['key']]=dict(scene=sid,answers=a,actors=old,next=n,atMs=time)
    sid=n
   if i<2:self.assertEqual(w['flags']['med.first'],('denis','vera')[i]);self.assertEqual(w['status'][('denis','vera')[i]],'wounded')
   for k,(r,o) in enumerate([('denis','vera'),('vera','denis')]):
    media=MediaAccess(ROOT/'assets');media.begin(r,(ans,r));sc=c.project(sid,r,w,{},lambda p:media.issue(r,p),lambda p:media.cache_key(r,p))
    ss=sc['shots'];self.assertEqual([(t['atMs'],t['durationMs']) for t in ss],[(0,23000),(23000,10000),(33000,16000)])
    ids=[2*i+1+k,7+k,9+k];self.assertEqual([s['id'] for s in ss],[f'E06.S04.P{n:02}' for n in ids]);self.assertEqual(ss[0]['variant'],'R'+str(i+1));self.assertTrue(all(not cue.get('missingAudio') for cue in sc['cues']))
    for shot in ss:
     visual=shot['visual']
     for u in [visual['modelUrl'],visual['clipUrl'],*[a['modelUrl'] for a in visual['cast']]]:
      token=u.rsplit('/',1)[1];file=media.resolve(r,token);self.assertTrue(file and file.is_file());self.assertIsNone(media.resolve(o,token))
    first=ss[0]['visual'];self.assertFalse(first.get('portraits'));data=(ROOT/'assets/visual/clips'/('e06_rest_p%02d.json'%ids[0])).read_text() if i<2 else ''
    if i<2:
     self.assertIn('relief_cloth_cuff',data);self.assertIn('dock_cam_1',data)
    for k0,fn in [('clipUrl','e06_rest_p' if i<2 else 'ce06s04p'),('modelUrl','e06_shelter')]:
     self.assertTrue(media.resolve(r,first[k0].rsplit('/',1)[-1]).name.startswith(fn))
if __name__=='__main__':unittest.main()
