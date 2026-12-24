"""Standalone bonus delivery, not a story node or any kind of role grant."""
from __future__ import annotations
import copy
import hashlib
import http.client
import json
from pathlib import Path
import re
import sys
import tempfile
import threading
import unittest
from server.campaign import Campaign
from server.game import Game
from server.main import LANServer, COOKIE
from server.store import SaveStore
ROOT=Path(__file__).resolve().parents[2]

class BonusRoute(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
        for path in ('client/bonus','assets/audio','assets/visual/vendor','story','data'):
            (self.root/path).mkdir(parents=True,exist_ok=True)
        # Static fixtures prove the security boundary, regardless of whether
        # the separate procedural scene has been supplied by the art team yet.
        (self.root/'client/index.html').write_text('<title>Lobby</title>')
        (self.root/'client/bonus/index.html').write_text('<title>Stand-alone</title><script type="module" src="./main.mjs"></script>')
        (self.root/'client/bonus/main.mjs').write_text('export const seconds=12;')
        (self.root/'client/bonus/private.json').write_text('private fixture')
        (self.root/'client/bonus/secret.glb').write_bytes(b'private fixture')
        (self.root/'assets/visual/vendor/three.mjs').write_text('export const fixture=1;')
        (self.root/'assets/audio/test.ogg').write_bytes(b'OggS-private-audio-fixture')
        (self.root/'story/private.json').write_text('private fixture')
        d=json.loads((ROOT/'shared/example.json').read_text())
        c=Campaign(d,audio={'TEST.L01':{'url':'/assets/audio/test.ogg','durationMs':75,'text':'private demo','speaker':'denis','bus':'speech'}})
        self.now=12000
        self.game=Game(c,SaveStore(self.root/'data'),self.root/'assets',clock=lambda:self.now,wall=lambda:self.now)
        self.server=LANServer(('127.0.0.1',0),self.root,self.game)
        self.thread=threading.Thread(target=self.server.serve_forever,args=(.01,),daemon=True);self.thread.start();self.addCleanup(self.stop)
    def stop(self):
        self.server.shutdown();self.server.server_close();self.thread.join(1)
    def call(self,path,method='GET',cookie='',payload=None):
        port=self.server.server_port; h=http.client.HTTPConnection('127.0.0.1',port,timeout=3)
        headers={'Cookie':cookie};body=None
        if payload is not None:
            body=json.dumps(payload).encode();headers.update({'Content-Type':'application/json','Origin':f'http://127.0.0.1:{port}'})
        try:
            h.request(method,path,body,headers);r=h.getresponse();data=r.read()
            return r.status,dict(r.getheaders()),data
        finally:h.close()
    def snapshot(self):
        saves={str(p.relative_to(self.root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (self.root/'data').rglob('*.json') if p.is_file()}
        return copy.deepcopy(self.game.s),copy.deepcopy(self.game.seen),self.game.store.generation,saves
    def test_public_canonical_and_exact_guard(self):
        before=self.snapshot()
        for method in ('GET','HEAD'):
            r=self.call('/bonus',method);self.assertEqual((r[0],r[1]['Location'],r[2]),(308,'/bonus/',b''));self.assertNotIn('Set-Cookie',r[1])
            for path,typ in (('/bonus/','text/html'),('/bonus/index.html','text/html'),('/bonus/main.mjs','text/javascript'),('/assets/visual/vendor/three.mjs','text/javascript')):
                code,h,data=self.call(path,method);self.assertEqual(code,200);self.assertTrue(h['Content-Type'].startswith(typ));self.assertEqual(h['Cache-Control'],'no-cache');self.assertEqual(h['X-Content-Type-Options'],'nosniff');self.assertNotIn('Set-Cookie',h);self.assertEqual(bool(data),method=='GET')
        for path in ('/bonus/private.json','/bonus/secret.glb','/bonus/../index.html','/bonus/%2e%2e/index.html','/bonus/..%2f..%2fstory/private.json','/bonus/%5c../index.html','/story/private.json','/assets/audio/test.ogg'):
            self.assertEqual(self.call(path)[0],404,path)
        self.assertEqual(self.call('/media/not-a-ticket')[0],401)
        self.assertEqual(self.call('/bonus/','POST',payload={'ready':True})[0],404)
        for path in ('/bonus/','/bonus/index.html'):
            self.assertIn("connect-src 'none'",self.call(path)[1]['Content-Security-Policy'])
        self.assertEqual(self.snapshot(),before)
    def test_two_existing_seats_and_save_unchanged(self):
        # Occupy both actual seats and enter a real active scene, then fetch the
        # entire stand-alone page from both seat cookies and a spectator.
        tokens={}
        for role in ('denis','vera'):
            code,h,_=self.call('/api/join','POST',payload={'protocol':1,'nick':'QA '+role,'role':role});self.assertEqual(code,200)
            tokens[role]=h['Set-Cookie'].split(';')[0];self.assertTrue(tokens[role].startswith(COOKIE+'='));self.assertEqual(self.call('/api/action','POST',tokens[role],{'type':'ready','value':True})[0],200)
        rev=self.game.s['sceneRev']
        for token in tokens.values():self.assertEqual(self.call('/api/action','POST',token,{'type':'loaded','rev':rev})[0],200)
        d=json.loads(self.call('/api/state',cookie=tokens['denis'])[2]);v=json.loads(self.call('/api/state',cookie=tokens['vera'])[2]);self.assertEqual(d['self']['role'],'denis');self.assertEqual(v['self']['role'],'vera')
        grant=d['scene']['cues'][0]['url'];self.assertTrue(grant.startswith('/media/'))
        self.assertEqual(self.call(grant,cookie=tokens['denis'])[0],200);self.assertEqual(self.call(grant,cookie=tokens['vera'])[0],404)
        before=self.snapshot()
        for token in ('',*tokens.values()):
            for path in ('/bonus','/bonus/','/bonus/main.mjs','/assets/visual/vendor/three.mjs'):
                code,h,_=self.call(path,cookie=token);self.assertIn(code,(200,308));self.assertNotIn('Set-Cookie',h)
        self.assertEqual(self.snapshot(),before)
        self.assertEqual(self.call(grant,cookie=tokens['denis'])[0],200);self.assertEqual(self.call(grant,cookie=tokens['vera'])[0],404)
    def test_campaign_book_unchanged(self):
        # Independent oracle and real campaign catalog: bonus is absent from
        # the approved chapter/choice book and neither route duration changes.
        sys.path[:0]=[str(ROOT/'server/tests'),str(ROOT/'story/tests')]
        from route_audit import Audit
        c=Campaign.from_disk(ROOT)
        canonical={m.group(1) for k in c.scenes if (m:=re.fullmatch(r'(E\d+\.S\d+)[A-Z]*',k))}
        self.assertEqual(len(canonical),61)
        self.assertEqual({c.chapter_number(k) for k in c.scenes if c.chapter_number(k)},set(range(1,11)))
        route=json.loads((ROOT/'story/tests/routes/a.json').read_text())
        for extended,n,ms in ((False,57,2400000),(True,62,2700000)):
            a=Audit(ROOT/'story',route,extended_cut=extended)
            self.assertEqual((len(a.sequence),sum(c.scenes[k]['durationMs'] for k in a.sequence),len(a.after.choices),a.sequence[-1]),(n,ms,40,'E10.S08'))
            self.assertFalse(any('bonus' in k.lower() for k in a.sequence))

if __name__=='__main__':unittest.main()
