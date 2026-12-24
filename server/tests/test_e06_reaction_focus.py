"""Existing E06 consequences, real host grants and safe branch regression."""
import json
from pathlib import Path
import threading
import unittest
from urllib.request import Request, urlopen
from urllib.error import HTTPError

from server.campaign import Campaign
from server.main import LANServer, COOKIE
from tools.qa.checkpoint_preflight import prepare, _prefix

ROOT = Path(__file__).resolve().parents[2]

class ConsequenceFocus(unittest.TestCase):
    def test_existing_outcomes_and_role_scoped_clips(self):
        c = Campaign.from_disk(ROOT)
        for recipe, result, status, mark in [('a','safe','healthy','R1'),('s6res','wound','wounded','R2'),('c','loss','dead','R3')]:
            route = ROOT/'story/tests/routes'/f'{recipe}.json'
            if not route.exists():
                route = ROOT/'tools/qa/scene_recipes'/f'{recipe}.json'
            for extended in (False, True):
                w, _, _ = _prefix(c, json.loads(route.read_bytes()), 'E06.S03', extended_cut=extended)
                self.assertEqual((w['flags']['ramp.result'],w['status']['anton']),(result,status))
            with prepare(ROOT,'E06.S03',recipe) as ready, LANServer(('127.0.0.1',0),ROOT,ready.game) as srv:
                th=threading.Thread(target=srv.serve_forever,daemon=True); th.start()
                base='http://127.0.0.1:'+str(srv.server_port)
                def get(role, path):
                    req=Request(base+path,headers={'Cookie':COOKIE+'='+ready.credential_for(role)})
                    with urlopen(req,timeout=10) as res:return res.read()
                try:
                    for idx,role in enumerate(('denis','vera')):
                        other='vera' if role=='denis' else 'denis'
                        state=json.loads(get(role,'/api/state?fresh=1'));scene=state['scene'];self.assertEqual(scene['id'],'E06.S03')
                        shot=scene['shots'][0]
                        self.assertEqual((shot['variant'],shot['atMs'],shot['durationMs']),(mark,0,27000))
                        self.assertEqual(shot['id'],f'E06.S03.P{(int(mark[1])-1)*2+idx+1:02}')
                        # These workshop parts are fictional; no public guest is harmed or animated.
                        self.assertTrue(all(not a['role'].startswith('g') for a in shot['visual']['cast']))
                        self.assertTrue(any(a['role']=='anton' for a in shot['visual']['cast']))
                        ticket=shot['visual']['clipUrl']; data=json.loads(get(role,ticket))
                        with self.assertRaises(HTTPError) as denial:get(other,ticket)
                        self.assertIn(denial.exception.code,(403,404))
                        if mark=='R1':
                            self.assertNotIn('cameraRoll',data);self.assertNotIn('quiet_floor_mark',data['props'])
                            self.assertNotIn('freezeAt',data['actors']['anton'])
                        else:
                            self.assertEqual(data['cameraRoll'][0],[0,0]);self.assertEqual(data['cameraRoll'][-1],[27,0])
                            self.assertLessEqual(max(abs(k[1]) for k in data['cameraRoll']),1.35)
                            self.assertEqual(data['props']['quiet_floor_mark']['visible'],[[0,0],[6.17,0],[6.2,1],[27,1]])
                            self.assertIn(data['props']['quiet_floor_mark']['transform'][0][7],(1,1.24,1.38))
                            if mark=='R3':
                                self.assertEqual(data['actors']['anton']['freezeAt'],22.3)
                                self.assertTrue(all(q.get('speaker')!='anton' or q.get('archive') for q in scene['cues']))
                            else:self.assertNotIn('freezeAt',data['actors']['anton'])
                finally:
                    srv.shutdown();th.join(timeout=2)
