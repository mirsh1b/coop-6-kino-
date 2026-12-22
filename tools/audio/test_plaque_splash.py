"""E02.S02: two impact receipts, ordinary campaign grants, decoded original."""

from copy import deepcopy
from itertools import product
from http.client import HTTPConnection
from pathlib import Path
import hashlib
import json
import sys
import threading
import unittest

import numpy as np
from scipy.signal import resample_poly
from audio_master import RATE, ROOT, decode, rms
from build_plaque_splash import KEY, DURATION_MS, REBOUND_MS
from test_press_canopy_bed import SEATS, git_path

sys.path[:0] = [str(ROOT), str(ROOT/'tools/qa')]
from checkpoint_preflight import _prefix, prepare
from server.campaign import Campaign
from server.main import COOKIE, LANServer

SCENE = 'E02.S02'
NOW = 22760

class WetPlaque(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c = Campaign.from_disk(ROOT)
        cls.recipe = json.loads((ROOT/'story/tests/routes/a.json').read_bytes())

    def test_only_shared_physical_object_and_existing_cut_and_votes_stay_the_same(self):
        c = self.c
        all_scenes = [sid for sid,s in c.scenes.items() if any(q.get('fxId')==KEY for q in s['cues'])]
        self.assertEqual(all_scenes, [SCENE])
        old = deepcopy(c.scenes)
        old[SCENE]['cues'] = [q for q in old[SCENE]['cues'] if q.get('fxId') != KEY]
        prev = c.scenes['E02.S01']['decision']; scene = c.scenes[SCENE]; ids = set()
        self.assertEqual(len(scene['cues']), len({q['id'] for q in scene['cues']}))
        for alt in (False, True):
            w,*_ = _prefix(c, self.recipe, 'E02.S01', extended_cut=alt)
            opts = [[x['id'] for x in c.options('E02.S01', r, w, {})['options']] for r in SEATS]
            self.assertEqual(list(map(len,opts)), [2,2])
            for ds,vs in product(*opts):
                route = {**self.recipe, prev['key']: dict(zip(SEATS,(ds,vs)))}
                w,*_ = _prefix(c, route, SCENE, extended_cut=alt)
                for seat in SEATS:
                    p = c.project(SCENE,seat,w,{},lambda rel:rel)
                    oldraw = c.scenes; c.scenes = old
                    try: before = c.project(SCENE,seat,w,{},lambda rel:rel)
                    finally: c.scenes = oldraw
                    self.assertEqual({**p,'cues':[q for q in p['cues'] if q.get('fxId')!=KEY]}, before)
                    self.assertEqual(p['durationMs'],54000)
                    q, = [q for q in p['cues'] if q.get('fxId') == KEY]
                    self.assertEqual(set(q), {'id','fxId','atMs','bus','durationMs','url'})
                    self.assertEqual((q['id'],q['atMs'],q['durationMs'],q['bus']), ('E02.S02.F011',NOW,DURATION_MS,'ambience'))
                    self.assertEqual(c.foley[KEY]['loop'], False)
                    sh, = [x for x in p['shots'] if x['atMs'] <= NOW < x['atMs']+x['durationMs']]
                    ids.add(sh['id']); clip = json.loads(git_path(sh['visual']['clipUrl']))
                    board = clip['props']['fallen']['transform']
                    a,b,d,f = board[8:12]
                    self.assertLess(board[7][0],a[0]); self.assertGreater(board[7][3],a[3])
                    self.assertGreater(b[3],a[3]); self.assertEqual(d[3],a[3]); self.assertLess(f[3],d[3])
                    primary = round(a[0]*1000)+sh['atMs']; bounce = round(d[0]*1000)+sh['atMs']
                    self.assertEqual((primary,bounce),(NOW,NOW+REBOUND_MS))
                    ring=clip['props']['street_ring0']['visible']
                    self.assertEqual(next(x for x in ring if x[1]),[a[0]+.002,1.0])
                    voices=[x for x in p['cues'] if x.get('lineId')]
                    earlier=max(x['atMs']+x['durationMs'] for x in voices if x['atMs']<NOW)
                    after=min(x['atMs'] for x in voices if x['atMs']>NOW)
                    self.assertGreaterEqual(NOW-earlier,800);self.assertEqual(after-(NOW+DURATION_MS),52)
        self.assertEqual(ids,{'E02.S02.P03','E02.S02.P04'})
        print('2 cuts x 4 legal preceding answers x 2 seats: all 16 entire projections otherwise unchanged; 2 real splash/rebound tracks')

    def test_real_restored_host_issues_same_original_file_to_both_own_seats(self):
        # Use the normal page and role projection with preflight's disposable,
        # independently minted role credentials, never a real player's saves.
        digest=self.c.foley[KEY]['sha256']
        with prepare(ROOT,SCENE,'a') as q, LANServer(('127.0.0.1',0),ROOT,q.game) as s:
            thread=threading.Thread(target=s.serve_forever,args=(.015,),daemon=True);thread.start()
            try:
                for seat in SEATS:
                    def get(path):
                        conn=HTTPConnection('127.0.0.1',s.server_port,timeout=4)
                        try:
                            conn.request('GET',path,headers={'Cookie': f'{COOKIE}={q.credential_for(seat)}','Connection':'close'})
                            resp=conn.getresponse();return resp.status,resp.read()
                        finally:conn.close()
                    self.assertEqual(get('/')[0],200)
                    status,body=get('/api/state?fresh=1');self.assertEqual(status,200)
                    st=json.loads(body);self.assertEqual((st['self']['role'],st['elapsedMs'],st['scene']['id']),(seat,0,SCENE))
                    fx,=[v for v in st['scene']['cues'] if v.get('fxId')==KEY]
                    status,ogg=get(fx['url']);self.assertEqual(status,200);self.assertTrue(ogg.startswith(b'OggS'))
                    self.assertEqual(hashlib.sha256(ogg).hexdigest(),digest)
            finally:s.shutdown();thread.join(timeout=3)
        print('restored real server: both own role pages, two issued audio requests, exact OGG; no browser/audio-device claim')

    def test_decoded_signal_timing_and_speech_space(self):
        meta=self.c.foley[KEY];file=ROOT/meta['url'].lstrip('/')
        self.assertEqual(hashlib.sha256(file.read_bytes()).hexdigest(),meta['sha256'])
        x=decode(file);self.assertEqual(len(x),DURATION_MS*24)
        sm=np.sqrt(np.convolve(x*x,np.ones(RATE//100)/(RATE//100),'same'))
        peak=np.argmax(sm[:100*24])/24
        second=np.argmax(sm[240*24:])/24+240
        self.assertTrue(3 < peak < 17);self.assertTrue(REBOUND_MS+3 < second < REBOUND_MS+20)
        firstR=rms(x[:24*50]);secondR=rms(x[REBOUND_MS*24:(REBOUND_MS+50)*24])
        self.assertTrue(.025 < firstR < .060);self.assertTrue(.21 < secondR/firstR < .50)
        self.assertLess(rms(x[-20*24:]),.0006); self.assertLess(max(abs(resample_poly(x,4,1))),.15)
        print(f'decoded 388 ms; first/second 10 ms RMS peaks +{peak:.2f}ms / +{second-REBOUND_MS:.2f}ms; return {20*np.log10(secondR/firstR):.2f}dB vs. main')
if __name__=='__main__': unittest.main()
