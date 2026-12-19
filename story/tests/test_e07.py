import json,itertools,unittest
from route_oracle import *
class E07(unittest.TestCase):
    def setUp(self):
        self.x=json.loads((BASE/'episodes/E07.json').read_text(encoding="utf-8"))['scenes']
    def test_training_uses_only_chosen_postdecision_material(self):
        s=self.x['E07.S01']
        for i,k in enumerate('ABCD'):
            w=World(flag={'opening.publicClip':k})
            for seat in SEATS:
                archive={c['lineId'] for c in s['cues'] if c.get('archive') and visible(c,w,seat)}
                self.assertEqual(archive,{f'E01.L00{6+i//2}',f'E01.L00{8+i%2}'})
                sh=[p for p in s['shots'] if p.get('frame')=='archive' and visible(p,w,seat)]
                self.assertEqual(sum(p['durationMs'] for p in sh),15000)
                self.assertEqual({p['variant'] for p in sh},{k})
    def test_order_and_private_discussion(self):
        s=self.x['E07.S02'];self.assertEqual(s['decision']['order'],'veraFirst')
        for d in (1,2,3):
            for v in (1,2):
                w=World();advance(s,w,dict(denis=f'D{d}',vera=f'V{v}'))
                self.assertIs(w.flag['pap.private'],d==2 or (d==1 and v==1))
    def test_true_injury_branches_restore_with_trace(self):
        for who in SEATS:
            w=World(flag={'car.cleared':True,'timur.heard':True},status={who:'wounded'})
            for n in (2,4):
                s=self.x[f'E07.S0{n}']
                q=active_timeline(s,w,who);self.assertTrue(all(c[2].endswith('.HQ') for c in q))
            advance(self.x['E07.S05'],w,{})
            self.assertEqual(w.status[who],'healthy');self.assertTrue(w.flag['scar.'+who])
    def test_measurement_is_not_claimed(self):
        self.assertEqual(sum(v['durationMs'] for v in self.x.values()),240000)
        self.assertEqual(sum(ranges_ms(v['edit']['participation']['g02']) for v in self.x.values()),150000)
