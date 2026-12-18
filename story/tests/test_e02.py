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
