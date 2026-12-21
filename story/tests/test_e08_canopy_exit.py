"""Checked body/shoulder cameras on the ordinary route. Existing archive is not regenerated."""
from pathlib import Path
from copy import deepcopy
import json,sys,unittest
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT)]
from server.campaign import Campaign
from server.media import MediaAccess
from story.tests.test_e07_receipt_review import route
class Courtyard(unittest.TestCase):
 def test_archive_permissions_and_no_conditional_cast_leak(self):
  c=Campaign.from_disk(ROOT);s='E08.S05';w,t=route(c,s);self.assertEqual(t,2150000)
  for who,i,take in [('denis',1,'R'),('vera',2,'M')]:
   for state in ('healthy','wounded','dead'):
    v=deepcopy(w);v['status']['asya']=state;med=MediaAccess(ROOT/'assets');med.begin(who,(s,who,state))
    qs=c.project(s,who,v,{},lambda p:med.issue(who,p),lambda p:med.cache_key(who,p))['shots'];aux=[x for x in qs if x['cameraId']=='cam-asya'];qs=[x for x in qs if x['cameraId']!='cam-asya']
    self.assertEqual(len(aux),int(state=='healthy'));self.assertEqual([(x['atMs'],x['durationMs'])for x in qs],[(0,12000),(12000,18000),(30000,10000)])
    self.assertEqual(qs[1]['id'],'E08.T01.'+take);self.assertEqual(qs[1]['frame'],'archive');self.assertEqual(qs[1]['sourceOffsetMs'],109000)
    if aux:
     a=aux[0]['visual'];q=a['clipUrl'].rsplit('/',1)[1];self.assertEqual(med.resolve(who,q).name,'e08_canopy_s05p90.json')
    for x,n in zip([qs[0],qs[2]],[i,i+4]):
     art=x['visual'];roles={e['role']for e in art['cast']};self.assertEqual(roles,{'denis','vera','adulta','adultb'});key=art['clipUrl'].rsplit('/',1)[1]
     self.assertEqual(med.resolve(who,key).name,f'e08_canopy_s05p{n:02}.json');self.assertIsNone(med.resolve('vera'if who=='denis'else 'denis',key))
 def test_a_exit_and_seams(self):
  c=Campaign.from_disk(ROOT);s='E08.S06';w,t=route(c,s);self.assertEqual(t,2190000)
  def read(p):return json.loads((ROOT/'assets/visual/clips'/p).read_bytes())
  for who,n in [('denis',5),('vera',6)]:
   med=MediaAccess(ROOT/'assets');med.begin(who,(s,who));xs=c.project(s,who,w,{},lambda p:med.issue(who,p),lambda p:med.cache_key(who,p))['shots'];self.assertEqual([x['id']for x in xs],[f'{s}.P{n:02}',f'{s}.P{n+2:02}'])
   old,new,tail=[read(a) for a in [f'e08_canopy_s05p{n:02}.json',f'e08_canopy_s06p{n:02}.json',f'e08_canopy_s06p{n+2:02}.json']]
   for a,b in [(old,new),(new,tail)]:
    self.assertEqual(a['camera'][-1][1:],b['camera'][0][1:])
    for name,q in a['actors'].items():
     r=b['actors'][name]
     for k in ('root','neck','spine','drop'):
      if k in q:self.assertEqual(q[k][-1][1:],r[k][0][1:])
     for side in ('r','l'):
      self.assertEqual(q['feet'][side][-1][1:],r['feet'][side][0][1:])
if __name__=='__main__':unittest.main()
