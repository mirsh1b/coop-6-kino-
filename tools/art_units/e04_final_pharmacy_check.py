"""Reproducible numeric/asset gates, not two-client or artistic certification."""
import argparse, json, math, sys, struct, unittest
from pathlib import Path
from e04_reels import at
import e04_final_pharmacy as pharmacy
from e04_final_tracks import point_on

ROOT=Path(__file__).resolve().parents[2]
def header(p):
    data=p.read_bytes()
    if data[:4]!=b'glTF':raise ValueError(p)
    n=struct.unpack_from('<I',data,12)[0];return json.loads(data[20:20+n])
class Pharmacy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ch,cls.reels=pharmacy.produce(ROOT)
        cls.prev=pharmacy.stay(ROOT,'06')
    def xyz(self,a,b,tol=1e-4):self.assertLessEqual(max(abs(x-y) for x,y in zip(a,b)),tol,(a,b))
    def test_exact_delivery_and_gate_to_story(self):
        story=json.loads((ROOT/'story/episodes/E04.json').read_bytes())['scenes']['E04.S04']
        for sh in story['shots']:
            if sh['atMs']:continue
            k=sh['id'];row=self.ch['shots'][k];v=sh['variant'];fp=row['performances'][v]['clip']
            self.assertTrue(row['variantOnly']);self.assertEqual(row['set'],'rain_street')
            self.assertEqual(self.reels[fp],json.loads((ROOT/fp).read_bytes()))
            self.assertEqual(self.reels[fp]['duration']*1000,sh['durationMs'])
            self.assertEqual(set(self.reels[fp]['actors']),{r['role'] for r in row['cast']})
        self.assertEqual(4,len(self.reels))
    def test_neighboring_role_views_share_body_and_ending_feet_not_camera(self):
        clips=list(self.reels.values())
        for de,ve in zip(clips[::2],clips[1::2]):
            self.assertEqual(de['actors'],ve['actors']);self.assertEqual(de['props'],ve['props']);self.assertNotEqual(de['camera'],ve['camera'])
            for role,old in self.prev['actors'].items():
                a=de['actors'][role]
                for name in ['neck','spine','root']:self.xyz(old[name][-1][1:],a[name][0][1:])
                for side in ['r','l']:self.xyz(old['feet'][side][-1][1:],a['feet'][side][0][1:])
                for side,x in old['hands'].items():self.xyz(x['keys'][-1][1:],a['hands'][side]['keys'][0][1:])
        self.assertNotEqual(clips[0]['actors']['denis']['root'],clips[2]['actors']['denis']['root'])
        self.assertNotIn('asya',clips[0]['actors']);self.assertIn('asya',clips[2]['actors'])
    def test_real_hinged_glass_handle_never_drifts_while_gripped(self):
        for i,de in enumerate(list(self.reels.values())[::2]):
            x=de['props']['e04_pharmacy_door']['transform'];who='vera' if i==0 else 'denis';h=de['actors'][who]['hands']['r']['keys']
            for row in x[1:-1]:
                t,rz=row[0],row[6]
                if not rz and i==0 and t==0:continue
                q=point_on(-4.64,3.54,0,rz,.87,-.06,1)
                self.xyz(q,at(h,t)[:3])
    def test_moving_chair_back_and_two_person_ticket_handoff(self):
        for i,c in enumerate(list(self.reels.values())[::2]):
            master='vera' if not i else 'denis';side='l' if not i else 'r'
            a=c['actors'];p=c['props'];self.assertNotIn('e04_volume',p);self.assertNotIn('e04_vest_radio',p)
            for t in (13.5,13.63,13.7):
                self.xyz(at(a[master]['hands'][side]['keys'],t)[:3],at(a['older']['hands']['l']['keys'],t)[:3],.018)
            self.assertEqual(1,at(p['e04_ticket']['visible'],0)[0]);self.assertEqual(0,at(p['e04_ticket']['visible'],19)[0])
            self.assertEqual([master,'older'],[r['actor'] for r in p['e04_ticket']['holdChain']])
            self.assertEqual(1,at(p['e04_older_phone']['held']['weight'],0)[0]);self.assertEqual(0,at(p['e04_older_phone']['held']['weight'],19)[0])
            if not i:
                for t,x,y,z,rz in pharmacy.chaircurve()[1:-1]:
                    self.xyz(point_on(x,y,z,rz,.15,.195,.799),at(a['denis']['hands']['r']['keys'],t)[:3])
                    self.xyz((x,y,z),[v+w for v,w in zip(pharmacy.CHAIR,at(p['e04_empty_chair']['transform'],t)[:3])])
            else:self.assertEqual(at(p['e04_ticket']['transform'],0),at(p['e04_ticket']['transform'],5.75))
    def test_three_dimensional_lens_and_original_target_doorway(self):
        # Both Vera lenses frame THROUGH the real opening at the wall plane.
        for clip in list(self.reels.values())[1::2]:
            for i in range(191):
                x,y,z,u,v,h,f=at(clip['camera'],i/10)
                if v<=3.572:continue
                mix=(3.57-y)/(v-y);xx=x+(u-x)*mix;zz=z+(h-z)*mix
                self.assertGreater(xx,-4.615);self.assertLess(xx,-3.695);self.assertGreater(zz,.46);self.assertLess(zz,2.095)
    def test_finite_nonnegative_timed_models(self):
        def scan(obj,duration):
            if isinstance(obj,dict):
                for v in obj.values():scan(v,duration)
            if isinstance(obj,list) and obj and isinstance(obj[0],list):
                self.assertEqual(sorted(set(x[0] for x in obj)),[x[0] for x in obj])
                self.assertGreaterEqual(obj[0][0],0);self.assertLessEqual(obj[-1][0],duration)
                self.assertLessEqual(len(obj),192);self.assertTrue(all(math.isfinite(z) for r in obj for z in r))
        for c in self.reels.values():scan(c,c['duration'])
def asset_checks(paths,ray=False):
    _,els=pharmacy.produce(ROOT)
    for p in paths:
        h=header(Path(p));nodes={x.get('name') for x in h['nodes']}
        missing=set.union(*(set(v['props']) for v in els.values()))-nodes
        if missing:raise AssertionError((p,sorted(missing)))
        print(Path(p).name,len(nodes),'nodes; all pharmacy props found')
        if ray:
            from e04_final_sightlines import screen_hits
            for fp,clip in els.items():
                blocked=screen_hits(p,clip['camera'],.1)
                if blocked:raise AssertionError((fp,blocked[:10]))
            print('4 x 191 optical samples clear of opaque static set')
if __name__=='__main__':
    args=argparse.ArgumentParser();args.add_argument('--glb',action='append',default=[]);args.add_argument('--ray',action='store_true');z=args.parse_args()
    asset_checks(z.glb,z.ray);unittest.main(argv=[sys.argv[0]])

