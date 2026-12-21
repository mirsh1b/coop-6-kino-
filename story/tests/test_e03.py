import itertools,json,pathlib,unittest
from route_oracle import *
class E03(unittest.TestCase):
    def setUp(self):
        self.x=json.loads((BASE/'episodes/E03.json').read_text(encoding="utf-8"))['scenes']
    def test_all_four_private_decisions_and_no_unilateral_signal(self):
        cut=self.x['E03.S05']; public={}
        for d,v in itertools.product((1,2),repeat=2):
            w=World();advance(self.x['E03.S04'],w,{'denis':f'D{d}','vera':f'V{v}'})
            self.assertIs(w.flag['bond.mutual'],d==v==1)
            # Physical foley can also disclose a one-sided answer. Compare the complete
            # emitted public cue payload, not just speech keys or a count of effects.
            public[d,v]=tuple(json.dumps(c,ensure_ascii=False,sort_keys=True) for c in cut['cues']
                              if c.get('visibility','both')=='both' and visible(c,w,'vera'))
            for seat in SEATS:active_timeline(cut,w,seat)
        self.assertEqual(public[1,2],public[2,1]);self.assertEqual(public[1,2],public[2,2])
        self.assertNotEqual(public[1,1],public[2,2])
    def test_private_task_only_disclosed_by_explicit_line(self):
        choices=self.x['E03.S03'];next_scene=self.x['E03.S04']
        for d in (1,2,3,4):
            w=World();advance(choices,w,{'denis':f'D{d}','vera':'V1'})
            seen={c.get('lineId') for c in next_scene['cues'] if visible(c,w,'vera')}
            self.assertEqual(bool(seen&{'E03.L028','E03.L029','E03.L030','E03.L031'}),d==3)
            self.assertTrue(w.flag['map.checked'])
    def test_different_early_material_and_final_grid(self):
        s=self.x['E03.S02']
        w=World(flag={'brace.checked':True});x=active_timeline(s,w,'denis')
        w=World(flag={'brace.checked':False});y=active_timeline(s,w,'denis');self.assertNotEqual(x[0],y[0])
        self.assertEqual(sum(ranges_ms(v['edit']['action']) for v in self.x.values()),195000)
        self.assertEqual(sum(v['durationMs'] for v in self.x.values()),240000)
