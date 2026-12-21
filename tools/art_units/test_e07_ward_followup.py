"""Both wounds from legal campaign choices, their own camera tickets and unchanged voices."""
import copy,json,sys,unittest,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from server.campaign import Campaign
from server.media import MediaAccess
from tools.qa.checkpoint_preflight import _prefix
class TestWard(unittest.TestCase):
 def test_branch_views_sync_and_cleanup(self):
  c=Campaign.from_disk(ROOT);seats=('denis','vera');data=json.loads((ROOT/'story/tests/routes/a.json').read_text())
  for label,d,v,n,patient in [('H1','D2','V2',3,'denis'),('H2','D3','V2',5,'vera'),('H3','D1','V1',7,None)]:
   with self.subTest(label=label):
    route=copy.deepcopy(data);route['E06.C03']={'denis':d,'vera':v};w,*_=_prefix(c,route,'E07.S05')
    self.assertEqual([r for r in seats if w['status'][r]=='wounded'],[patient] if patient else [])
    ma=MediaAccess(ROOT/'assets')
    for s in seats:ma.begin(s,(label,s))
    for j,s in enumerate(seats):
     p=c.project('E07.S05',s,w,{},lambda f:ma.issue(s,f));sn=[q['id'] for q in p['shots']]
     self.assertEqual(sn,[f'E07.S05.P{a+j:02}' for a in (1,n,9)])
     local=p['shots'][1];self.assertEqual((local['atMs'],local['durationMs'],p['durationMs'],local['variant']),(16000,14000,38000,label))
     v0=local['visual'];self.assertEqual(v0['role'],s)
     self.assertGreater(len(v0['cast']),2)
     paths={}
     def resolve(k):
      key=k.removeprefix('/media/');file=ma.resolve(s,key);self.assertIsNotNone(file);self.assertIsNone(ma.resolve(seats[1-j],key));return file
     for name in ('modelUrl','clipUrl','dressingUrl'):
      paths[name]=resolve(v0['dressing']['modelUrl'] if name=='dressingUrl' else v0[name]);self.assertTrue(paths[name].is_file())
     if patient:
      self.assertEqual(paths['clipUrl'].name,f'e07_followup_p{n+j:02}.json');self.assertEqual(paths['dressingUrl'].name,f'e07_followup_{label.lower()}.glb')
      other='H2' if label=='H1' else 'H1';self.assertNotIn(other.lower(),str(paths['dressingUrl']))
     # Active speech in these shots comes over radio (both speakers off screen);
     # correct entry through the first line's middle, then no missing assets or
     # silent substitute. Existing onset and route-specific durations never change.
     active=[q for q in p['cues'] if q['atMs']<30000 and q['atMs']+q['durationMs']>16000]
     self.assertEqual([(i['lineId'],i['atMs'],i['bus']) for i in active],[('E07.L042',14100,'radio'),('E07.L043',23000,'radio')])
     self.assertTrue(all(q['speaker'] not in {x['role'] for x in v0['cast']} for q in active))
     self.assertLessEqual(active[0]['atMs']+active[0]['durationMs'],active[1]['atMs'])
     for item in active:
      wav=resolve(item['url']);self.assertTrue(wav.is_file());self.assertNotIn('missingAudio',item)
     air=[i for i in p['cues'] if i.get('fxId')=='FX.22'];self.assertEqual(len(air),1);self.assertEqual(air[0]['atMs'],30600)
    self.assertEqual(c.transition('E07.S05',w,{}),'E08.S01')
    self.assertTrue(all(w['status'][s]=='healthy' for s in seats))
    for s in seats:self.assertEqual(bool(w['flags'].get('scar.'+s)),s==patient)
if __name__=='__main__':unittest.main()
