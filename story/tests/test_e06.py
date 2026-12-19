import json,itertools,unittest
from route_oracle import *
class E06(unittest.TestCase):
    def setUp(self):
        self.x=json.loads((BASE/'episodes/E06.json').read_text(encoding="utf-8"))['scenes']
    def test_one_seed_changes_real_outcome_same_command(self):
        answers={'denis':'D2','vera':'V1'}
        for checked in [False,True]:
            w=World(flag={'brace.checked':checked})
            advance(self.x['E06.S02'],w,answers)
            self.assertEqual(w.flag['ramp.result'],'safe' if checked else 'loss')
            self.assertEqual(w.status.get('anton','healthy'),'healthy' if checked else 'dead')
            self.assertEqual(w.events['E06.ANT']['kind'],'rescue' if checked else 'loss')
            for seat in SEATS:active_timeline(self.x['E06.S03'],w,seat)
            self.assertFalse(any(c.get('speaker')=='anton' and visible(c,w,'denis') for c in self.x['E06.S03']['cues']) and not checked)
    def test_hospital_not_double_or_permanent(self):
        for d,v in itertools.product((1,2,3),repeat=2):
            w=World();advance(self.x['E06.S03'],w,{'denis':f'D{d}','vera':f'V{v}'})
            self.assertLessEqual(len([s for s in SEATS if w.status.get(s)=='wounded']),1)
            self.assertFalse(any(w.status.get(s)=='dead' for s in SEATS))
            self.assertEqual(w.actor,{'denis':'denis','vera':'vera'})
    def test_disputed_burden_distinguished_from_false_report(self):
        for d,v in itertools.product(range(1,5),repeat=2):
            w=World();advance(self.x['E06.S04'],w,{'denis':f'D{d}','vera':f'V{v}'})
            self.assertEqual(bool(w.flag.get('audit.contradiction')), (d,v)==(3,3))
            self.assertEqual({e['seat'] for e in w.events.values() if e['kind']=='lie'},{s for s,k in zip(SEATS,(d,v)) if k==4})
    def test_different_switchable_feeds_and_no_camera_overlaps_in_primary_track(self):
        w=World(flag={'teams.meet':True,'brace.checked':False})
        s=self.x['E06.S02']
        for seat in SEATS:
            active_timeline(s,w,seat)
            cameras=[sh for sh in s['shots'] if visible(sh,w,seat) and sh['atMs']<=25000<sh['atMs']+sh['durationMs']]
            self.assertGreaterEqual(len({sh['cameraId'] for sh in cameras}),2)
            self.assertTrue(all(sh['frame']=='bodycam' and sh['callSign'] for sh in cameras))
        self.assertEqual(sum(v['durationMs'] for v in self.x.values()),240000)
