"""Role projections retain the same decisions. The visual call only follows consent."""
import copy,json,sys,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(HERE/'tools/qa'))
sys.path.insert(0,str(HERE))
from reachable_views import material_grant
from server.campaign import Campaign
from server.rules import initial_world
class FamilyCall(unittest.TestCase):
    def setUp(self):
        self.camp=Campaign.from_disk(HERE);self.ticket=material_grant(HERE);self.world={}
        w=initial_world();routes=json.loads((HERE/'story/tests/routes/a.json').read_text());q=self.camp.start;clock=0
        while q and q!='E10.S05':
            w['visited'].append(q);self.world[q]=copy.deepcopy(w)
            sc=self.camp.scenes[q];d=sc.get('decision');ans=routes[d['key']] if d else {};old=dict(w['actors'])
            nxt=self.camp.transition(q,w,ans);clock+=sc['durationMs']
            if d:w['history'][d['key']]=dict(scene=q,answers=ans,actors=old,next=nxt,atMs=clock)
            q=nxt
        self.assertIn('E10.S04',self.world)
    def test_before_consent_is_only_a_phone(self):
        for who,plans in [('denis',['01','05']),('vera',['02','06'])]:
            w=self.world['E10.S03'];v=self.camp.project('E10.S03',who,w,{},self.ticket)['shots']
            self.assertTrue('family' not in w['flags'] and 'caller' not in w['flags'])
            self.assertEqual([x['id'][-2:] for x in v],plans)
            self.assertEqual(sum(x['durationMs'] for x in v),27000)
            self.assertTrue(all(x['visual']['dressing']['modelUrl']['path'].endswith('e10_quiet_call.glb') for x in v))
    def test_authorized_home(self):
        for who,plans in [('denis',['01','03','05']),('vera',['02','04','06'])]:
            w=self.world['E10.S04'];v=self.camp.project('E10.S04',who,w,{},self.ticket)['shots']
            self.assertEqual([x['id'][-2:] for x in v],plans)
            self.assertEqual(sum(x['durationMs'] for x in v),44500)
            self.assertTrue(all(x.get('visual') for x in v))
            self.assertTrue(v[1]['visual']['modelUrl']['path'].endswith('e10_home_bridge.glb'))
            self.assertNotIn('familyCallCut',str(v))
    def test_no_default(self):
        actions=[('flags','family','asya'),('flags','family',None),('flags','caller','staff'),('flags','caller','vera'),('flags','caller',None),('flags','E10.C03.denis','D3'),('flags','E10.C03.denis','D5'),('flags','E10.C03.denis',None),('actors','denis','timur'),('status','denis','dead'),('status','vera','dead')]
        for area,key,bad in actions:
            w=copy.deepcopy(self.world['E10.S04'])
            if bad is None:w[area].pop(key,None)
            else:w[area][key]=bad
            for who in ('denis','vera'):
                v=self.camp.project('E10.S04',who,w,{},self.ticket)['shots']
                self.assertEqual(len(v),3)
                self.assertTrue(all(not q.get('visual') for q in v),(area,key,bad))
                self.assertNotIn('home_bridge',str(v))
if __name__=='__main__':unittest.main()
