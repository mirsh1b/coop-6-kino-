import unittest
from route_oracle import *
class E02(unittest.TestCase):
    def play2(self,choices):
        times={'screen':0,'physical':0,'guest':0}
        def see(s,w):
            if s['chapter']!='E02':return
            for role in SEATS:active_timeline(s,w,role)
            e=s['edit'];times['screen']+=s['durationMs'];times['physical']+=ranges_ms(e['action'])
            times['guest']+=ranges_ms(e.get('participation',{}).get('g02',[]))
        w,h=play(choices,snapshot=see);return w,h,times
    def test_matched_and_disputed_projections(self):
        for d in (1,2):
            for v in (1,2):
                for dr,vr in ((1,1),(2,2),(1,2),(2,1)):
                    answers={'E02.C04':{'denis':f'D{d}','vera':f'V{v}'}}
                    if d!=v:answers['E02.C04.R']={'denis':f'D{dr}','vera':f'V{vr}'}
                    w,path,t=self.play2(answers)
                    self.assertIs(w.flag['pap.release'],(d==1 if d==v else (dr,vr)!=(2,2)))
                    self.assertEqual('E02.S04R' in path, d!=v)
                    self.assertEqual(len([id for id in w.events if id=='E02.DISP']),1)
                    self.assertEqual(t,{'screen':240000,'physical':195000,'guest':210000})
                    self.assertNotEqual(w.flag['pap.promise'],'')
    def test_early_evidence_is_not_flattened(self):
        w,*_=self.play2({'E02.C02':{'denis':'D2','vera':'V1'}})
        self.assertIs(w.flag['clock.ok'],False)
        w,*_=self.play2({'E02.C02':{'denis':'D1','vera':'V1'}})
        self.assertIs(w.flag['clock.ok'],True)

    def test_server_projects_one_matching_response_to_each_seat_on_resume(self):
        # Drive the shipping interpreter: both answers are permanent seat
        # records even in old saves. A missing historical pair keeps its old
        # response, without guessing how either player voted or mutating state.
        from server.campaign import Campaign
        from server.rules import initial_world
        campaign=Campaign.from_disk(BASE.parent)
        def received(world):
            saved=json.dumps(world,sort_keys=True)
            result=[]
            for seat in SEATS:
                cues=campaign.project('E02.S03',seat,world,{},lambda p:'/'+p)['cues']
                result.append([q['lineId'] for q in cues if q['atMs']==11600])
            self.assertEqual(json.dumps(world,sort_keys=True),saved)
            return result
        expected={('D1','V1'):'E02.L022',('D1','V2'):'E02.L049',
                  ('D2','V1'):'E02.L023',('D2','V2'):'E02.L023'}
        for (d,v),line in expected.items():
            w=initial_world(); answers={'denis':d,'vera':v}
            for seat in SEATS:
                allowed=campaign.options('E02.S02',seat,w,{})['options']
                self.assertIn(answers[seat],[o['id'] for o in allowed])
            self.assertEqual(campaign.transition('E02.S02',w,answers),'E02.S03')
            self.assertEqual(received(json.loads(json.dumps(w))),[[line],[line]])
        for result,line in ((True,'E02.L022'),(False,'E02.L023')):
            w=initial_world();w['flags']['clock.ok']=result
            self.assertEqual(received(w),[[line],[line]])
