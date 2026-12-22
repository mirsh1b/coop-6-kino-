"""Existing legal remote line: exact role-private authored room and unchanged state."""
from collections import Counter
import json
from itertools import product
from pathlib import Path
import tempfile
import unittest

from server.campaign import Campaign
from server.family_call import choose,witnessed
from server.media import MediaAccess
from server.rules import StoryError
from server.store import SaveStore
from tests.integration.test_e10_family_staff import ROOT,SEATS,OUTER,CANDIDATE,grants_for
from tools.qa.checkpoint_preflight import _prefix
from tools.release.family_media import call_media

WARD='assets/visual/e10_call_ward_outpost.glb'
NEUTRAL='assets/visual/e10_call_duty_neutral.glb'


def witnesses(c,extended=False):
    for recipe in ('r7prhd','r7prhh','r7prhv'):
        base=json.loads((ROOT/'tools/qa/scene_recipes'/f'{recipe}.json').read_bytes())
        scene='E10.S03';world,index,at=_prefix(c,base,scene,extended_cut=extended)
        world['visited'].append(scene)
        possible=[[x['id']for x in c.options(scene,r,world,{})['options']]for r in SEATS]
        for pair in product(*possible):
            w=json.loads(json.dumps(world));answers=dict(zip(SEATS,pair))
            n=c.transition(scene,w,answers);assert n==CANDIDATE
            w['history']['E10.C03']=dict(scene=scene,answers=answers,sceneRev=index+1,next=n,actors=dict(world['actors']),
                                         atMs=at+c.scenes[scene]['durationMs'])
            w['visited'].append(n)
            yield recipe,pair,w


class Remote(unittest.TestCase):
    def setUp(self):
        self.c=Campaign.from_disk(ROOT)
        self.old=Campaign.from_disk(ROOT)
        for n in OUTER:
            rows=self.old.visual[f'E10.S04.P{n:02}']['callTakes']
            for r in SEATS:rows.pop(f'room/remote/{r}/{r}',None)

    def test_exact_24_remote_choices_work_in_both_editions(self):
        for old in (False,True):
            seen=Counter()
            for recipe,pair,w in witnesses(self.c,extended=old):
                kin,caller,actors,status=witnessed(w)
                remote=caller in SEATS and status[actors[caller]]=='wounded'
                if remote:seen[recipe]+=1
                t=MediaAccess(ROOT/'assets')
                for seat in SEATS:t.begin(seat,'call')
                for seat in SEATS:
                    o=self.c.project(CANDIDATE,seat,w,{},lambda p:p)
                    baseline=self.old.project(CANDIDATE,seat,w,{},lambda p:p)
                    self.assertEqual(o['cues'],baseline['cues'])
                    self.assertEqual([(x['atMs'],x['durationMs'])for x in o['shots']],[(0,12000),(12000,18000),(30000,14500)])
                    self.assertTrue(all('visual'in x for x in o['shots']))
                    if not remote:
                        self.assertEqual(o,baseline);continue
                    self.assertNotIn('visual',baseline['shots'][0])
                    self.assertEqual(o['shots'][1],baseline['shots'][1])
                    proof,media=grants_for(self.c,w,seat,t)
                    self.assertEqual(len(proof['shots']),3)
                    self.assertEqual(WARD in media, seat==caller)
                    self.assertEqual(NEUTRAL in media, seat!=caller)
                    for x in (o['shots'][0],o['shots'][-1]):
                        v=x['visual'];ident=x['id'];n=int(ident[-2:])
                        cp=f'assets/visual/clips/e10_call_room_remote_{caller}_{caller}_{n:02}.json'
                        self.assertIn(cp,media);self.assertEqual(v['clipUrl'],cp)
                        self.assertIn(cp,call_media(ident,self.c.visual[ident]))
                        cast=[a['role'] for a in v['cast']]
                        if seat==caller:self.assertEqual(cast,[caller])
                        else:
                            self.assertNotIn(caller,cast)
                            self.assertIn('major',cast)
                self.assertEqual(self.c.transition(CANDIDATE,w,{}),'E10.S05')
            self.assertEqual(dict(seen),{'r7prhd':8,'r7prhh':12,'r7prhv':4})

    def test_no_foreign_ward_ticket_after_restore_or_forged_row(self):
        w=next(w for name,pair,w in witnesses(self.c) if name=='r7prhd' and pair==('D1','V3'))
        home_id='E10.S04.P01';peer_id='E10.S04.P02';key='room/remote/denis/denis'
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d);SaveStore(folder).write({'world':w,'scene':CANDIDATE},'E10')
            reopened=SaveStore(folder).load()['world']
            self.assertEqual(w,reopened)
            self.assertEqual(choose(self.c.visual[home_id],home_id,reopened)['model'],WARD)
            self.assertEqual(choose(self.c.visual[peer_id],peer_id,reopened)['dressing'],{'model':NEUTRAL})
            for ident,foreign in ((home_id,peer_id),(peer_id,home_id)):
                bad=json.loads(json.dumps(self.c.visual[ident]))
                bad['callTakes'][key]={**self.c.visual[foreign]['callTakes'][key],
                                       'clip':bad['callTakes'][key]['clip']}
                with self.assertRaises(StoryError):choose(bad,ident,reopened)
                with self.assertRaises(ValueError):call_media(ident,bad)
            reopened['history']['E10.C03']['answers']['denis']='D3'
            self.assertIsNone(choose(self.c.visual[home_id],home_id,reopened))


if __name__=='__main__':unittest.main()
