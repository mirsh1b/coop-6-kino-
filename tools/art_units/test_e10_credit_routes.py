"""Final projection and actual client grid. No fictitious playback, new voices or music."""
import json,re,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from server.campaign import Campaign
from server.rules import initial_world,apply_effects,PUBLIC_CREDIT_KINDS
from unittest import TestCase,main
PAGE=('personal','team','merit','after')
class CreditRoutes(TestCase):
 def setUp(self):
  self.a=Campaign.from_disk(ROOT)
 def test_ordinary_a_and_other_lawful_cuts_never_replay_live_voices(self):
  items={}
  for config in ('ordinary','d-dead','v-dead','from-hospital'):
   for seat,nums in [('denis',[1,3,5,7]),('vera',[2,4,6,8])]:
    with self.subTest(config=config,seat=seat):
     w=initial_world();w['flags'].update({'ending':'A','call.promised.denis':True,'call.promised.vera':False})
     if config=='from-hospital':w['status']['vera']='wounded'
     elif config!='ordinary':
      who='denis' if config=='d-dead' else 'vera';w['status'][who]='dead';w['actors'][who]='timur' if who=='denis' else 'asya'
      w['history']['witnessed']={'actors':dict(w['actors']),'answers':{who:'test-fixture'}}
     m=[{'id':'ledger'+str(i),'kind':x,'seat':r,'subject':'secret-token-'+str(i)} for i,(x,r) in enumerate([
      ('rescue','both'),('loss','both'),('breach','denis'),('cover','vera'),('lie','vera'),('humane','vera'),('command','denis'),
      ('private_call','denis'),('romance.one','vera'),('secret.accepted','denis')])]
     apply_effects(w,{'events':m},{},10,False)
     p=self.a.project('E10.S08',seat,w,{},lambda x:x);self.assertEqual(p['durationMs'],28000);self.assertEqual(p['cues'],[])
     s=p['shots'];self.assertEqual([x['id'] for x in s],[f'E10.S08.P{i:02}' for i in nums])
     self.assertEqual([(x['atMs'],x['durationMs']) for x in s],[(n*7000,7000) for n in range(4)])
     self.assertEqual(tuple(x['insert']['page'] for x in s),PAGE)
     self.assertTrue(all(x['frame']=='credits' and x['insert']['kind']=='credits' for x in s))
     own=set(('велозвонок','Климов') if seat=='vera' else ('чашк','Рита','Зорина'))
     self.assertFalse(any(f in ' '.join(s[-1]['insert']['lines']) for f in own))
     self.assertFalse(any(f in str(p) for f in ('secret-token','private_call','romance.one','secret.accepted','"pseudonyms"')))
     self.assertTrue(s[0]['insert'].get('pseudonym'));self.assertTrue(all('pseudonym' not in x['insert'] for x in s[1:]))
     self.assertEqual(set(s[0]['insert']['statistics']),{'self','both'})
     self.assertEqual(set(s[1]['insert']['statistics']),{'total','both'})
     self.assertEqual(set(s[2]['insert']['statistics']),{'commendations'})
     self.assertEqual(set(s[3]['insert']['statistics']),{'afterTransfer','afterTransferDecisions'})
     for g in ('self','both'):self.assertLessEqual(set(s[0]['insert']['statistics'][g]),PUBLIC_CREDIT_KINDS)
     if seat=='denis':self.assertNotIn('lie',s[0]['insert']['statistics']['self'])
     else:self.assertNotIn('breach',s[0]['insert']['statistics']['self'])
     ownpaths=tuple(x['visual']['dressing']['modelUrl'] for x in s)
     self.assertEqual(set(ownpaths),{f'assets/visual/e10_credit_{seat}.glb'})
     self.assertTrue(all((ROOT/x['visual']['clipUrl']).is_file() and (ROOT/x['visual']['dressing']['modelUrl']).is_file() for x in s))
     self.assertTrue(all(all(a['role'] not in ('denis','vera') for a in x['visual']['cast']) for x in s))
     if config=='ordinary':items[seat]=s
  self.assertNotEqual(items['denis'][0]['insert']['pseudonym'],items['vera'][0]['insert']['pseudonym'])
  code="""import fs from 'node:fs'; import assert from 'node:assert/strict'; import {presentation} from './client/core/inserts.mjs';
 const p=JSON.parse(fs.readFileSync(0,'utf8'));for(const s of Object.values(p)){const a=s.map(presentation);assert.equal(a[0].grid.rows.length,5);assert.equal(a[1].grid.rows.length,2);assert.equal(a[2].grid.rows.length,2);assert.equal(new Set([...a[0].grid.rows,...a[2].grid.rows].map(r=>r[0])).size,7);assert.match(a[0].grid.note,/^Ваш позывной: /);assert.equal(a[3].kind,'credits');}"""
  subprocess.run(['node','--input-type=module','-e',code],check=True,cwd=ROOT,input=json.dumps(items),text=True)
if __name__=='__main__':main()
