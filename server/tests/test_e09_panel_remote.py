"""The two players keep their roles even when only one officer is in the room."""
import unittest
import json
from server.campaign import Campaign
from tools.qa.checkpoint_preflight import _prefix
from server.tests.test_e09_panel_grants import ROOT,SCENE,SEATS, recipe


class RemotePost(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c = Campaign.from_disk(ROOT)

    def test_remote_post_cameras_follow_ten_real_earlier_state_combinations(self):
        pair = lambda d,v: dict(zip(SEATS,(d,v)))
        for extended in (False,True):
            for inside,absent,hurt,form,source in (
                ('denis','vera',pair('D1','V2'),pair('D1','V1'),pair('S1','READ')),
                ('vera','denis',pair('D2','V1'),pair('D2','V2'),pair('READ','S1')),
            ):
                for variant,two_choices in zip('ABCDE',(
                    ('LISTEN','TWO'),('LISTEN','CHECK'),('LISTEN','CREW'),('LISTEN','CREW'),('HELP','CREW'),
                )):
                    r = {**recipe('a' if variant in 'ABC' else 'd'),'E08.C04':hurt,
                         'E09.C01':form,'E09.C02':source,'E09.C03':dict(zip((inside,absent),two_choices))}
                    with self.subTest(inside=inside,variant=variant,extended=extended):
                        world,_,_=_prefix(self.c,r,SCENE,extended_cut=extended)
                        self.assertEqual(world['flags']['inside'],inside)
                        self.assertEqual(world['status'][absent],'wounded')
                        self.assertEqual(world['status'][inside],'healthy')
                        for seat in SEATS:
                            q=self.c.project(SCENE,seat,world,{},lambda p:p)
                            self.assertEqual(q['shots'][1]['variant'],variant)
                            self.assertEqual(q['durationMs'],52000)
                            for shot in q['shots']:
                                v=shot['visual']; actors={a['role'] for a in v['cast']}
                                self.assertEqual(v['role'],seat)
                                self.assertIn(inside,actors)
                                self.assertNotIn(absent,actors)
                                self.assertEqual(bool(v.get('portraits')),seat==absent)
                            if variant=='B' and seat==absent:
                                motion=json.loads((ROOT/q['shots'][1]['visual']['clipUrl']).read_bytes())
                                guide=motion['props']['p09_witness_b']['transform']; self.assertGreater(len(guide),4)
                                self.assertIn('archivist',{a['role'] for a in q['shots'][1]['visual']['cast']})
                                self.assertTrue(any(h[4]>.99 for h in motion['actors']['archivist']['hands']['l']['keys']))


if __name__=='__main__':
    unittest.main()
