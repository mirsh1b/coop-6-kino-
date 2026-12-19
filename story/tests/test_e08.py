import json,itertools,unittest
from route_oracle import *
class E08(unittest.TestCase):
    def setUp(self):
        self.x=json.loads((BASE/'episodes/E08.json').read_text(encoding="utf-8"))['scenes']
    def test_exact_take_lock_two_decisions_and_same_camera(self):
        for d,v,nd,td in itertools.product((1,2),(1,2),('safe','wound','loss'),('safe','wound','loss')):
            w=World(flag={'dark.nina':nd,'dark.timur':td});advance(self.x['E08.S01'],w,dict(denis=f'D{d}',vera=f'V{v}'))
            for seat in SEATS:
                cameras=[];total=0
                for n,offset in ((2,0),(3,45000),(4,90000)):
                    s=self.x[f'E08.S0{n}'];self.assertEqual(s['take']['offsetMs'],offset)
                    self.assertTrue(s['cameraLock']);self.assertEqual(bool(s.get('decision')),n!=4)
                    visible_sh=[sh for sh in s['shots'] if visible(sh,w,seat)]
                    self.assertEqual(len(visible_sh),1);stream=visible_sh[0]
                    self.assertEqual((stream['atMs'],stream['durationMs']), (0,45000))
                    cameras.append(stream['cameraId']);total+=stream['durationMs']
                    beds=[c for c in s['cues'] if 'fxId' in c and visible(c,w,seat)]
                    self.assertEqual(len(beds),1);self.assertTrue(beds[0]['holdBed'])
                    if n==4 and seat=='denis' and d==1 and td=='loss':self.assertEqual(beds[0]['fxId'],'FX.10')
                self.assertEqual(len(set(cameras)),1);self.assertEqual(total,135000)
            after=self.x['E08.S05'];self.assertFalse(after.get('cameraLock'))
            for seat,other in [('denis','vera'),('vera','denis')]:
                sh=[p for p in after['shots'] if p.get('frame')=='archive' and visible(p,w,seat)]
                self.assertEqual(len(sh),1);v=sh[0];self.assertEqual((v['sourceTakeId'],v['sourceOffsetMs'],v['durationMs']),('E08.T01',109000,18000))
                seen=[p['id'] for p in self.x['E08.S04']['shots'] if visible(p,w,other)]
                self.assertEqual([v['id']],seen)
    def test_separate_risk_signals_can_change_late_outcomes(self):
        for mapping,heard in itertools.product((False,True),repeat=2):
            w=World(flag={'map.checked':mapping,'timur.heard':heard})
            advance(self.x['E08.S02'],w,dict(denis='D3',vera='V2'))
            self.assertEqual(w.flag['dark.nina'],'safe' if mapping else 'loss')
            advance(self.x['E08.S03'],w,dict(denis='D2',vera='V2'))
            self.assertEqual(w.flag['dark.timur'],'wound' if heard else 'loss')
            self.assertNotEqual(w.status.get('denis'),'dead');self.assertNotEqual(w.status.get('vera'),'dead')
    def test_each_support_role_can_be_saved(self):
        w=World(flag={'map.checked':False,'timur.heard':False})
        advance(self.x['E08.S02'],w,dict(denis='D2',vera='V1'));advance(self.x['E08.S03'],w,dict(denis='D1',vera='V1'))
        self.assertEqual(w.flag['dark.nina'],w.flag['dark.timur']);self.assertEqual(w.flag['dark.nina'],'safe')
        for d,v in itertools.product((1,2),repeat=2):
            t=copy.deepcopy(w);advance(self.x['E08.S05'],t,dict(denis=f'D{d}',vera=f'V{v}'))
            self.assertLessEqual(len([s for s in SEATS if t.status.get(s)=='wounded']),1)
    def test_serious_guest_free_and_length(self):
        self.assertEqual(sum(v['durationMs'] for v in self.x.values()),240000)
        self.assertEqual(sum(ranges_ms(v['edit']['action']) for v in self.x.values()),195000)
        self.assertFalse(any(c.get('speaker','').startswith('g0') for s in self.x.values() for c in s['cues']))
