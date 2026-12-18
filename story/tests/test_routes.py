import itertools,json,pathlib,unittest
from route_oracle import *
class E01(unittest.TestCase):
    def test_each_of_four_starts_has_all_local_cameras(self):
        for d,v in itertools.product(('D1','D2'),('V1','V2')):
            def check(s,w):
                if s['chapter']=='E01':
                    for r in SEATS:active_timeline(s,w,r)
            w,ids=play({'E01.C01':{'denis':d,'vera':v}},snapshot=check)
            episode=[s for s in ids if s.startswith('E01.')]
            _,scenes=load()
            self.assertEqual(sum(scenes[i]['durationMs'] for i in episode),240000)
            self.assertEqual(sum(ranges_ms(scenes[i]['edit']['action']) for i in episode),180000)
            self.assertEqual(len([k for k in w.choices if k.startswith('E01.')]),4)
    def test_all_three_phrase_proposals_confirm_and_replace(self):
        _,scenes=load()
        for d in (1,2,3):
            s=scenes['E01.S04'];w=World();allowed=pairs(s['decision'],w)
            self.assertEqual(len(allowed),9)
            choices={p['vera'] for p in allowed if p['denis']==f'D{d}'}
            self.assertEqual(choices,{'OK'}|{f'V{k}' for k in (1,2,3) if k!=d})
            for v in choices:
                w=World();advance(s,w,{'denis':f'D{d}','vera':v})
                self.assertEqual(w.flag['signal'],d if v=='OK' else int(v[1]))
    def test_every_pilot_spoken_file_with_actual_duration_when_available(self):
        f=BASE.parent/'audio/catalog.json'
        if not f.exists():self.skipTest('no measured audio in checkout')
        catalog=json.loads(f.read_text(encoding='utf-8')); missing=set();bad=[]
        _,scenes=load()
        for sid in ('E01.S01', *('E01.S02'+v for v in 'ABCD')):
            for seat in SEATS:
                broken,unseen=audio_overlap(scenes[sid],World(),seat,catalog);bad.extend(broken);missing|=unseen
        self.assertEqual(bad,[])
        if missing:self.skipTest(f'{len(missing)} pilot lines not yet decoded')
    def test_seed_choices_change_real_world_facts(self):
        for a,b,want in [('D1','V1',True),('D2','V2',False)]:
            out,_=play({'E01.C04':{'denis':a,'vera':b}})
            self.assertIs(out.flag['brace.checked'],want)
