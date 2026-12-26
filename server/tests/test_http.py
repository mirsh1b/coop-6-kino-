import concurrent.futures
import contextlib
import http.cookiejar
import http.client
import json
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from unittest.mock import patch
from pathlib import Path

from server.campaign import Campaign
from server.game import Game
from server.main import LANServer, host_lock
from server.store import SaveError, SaveStore

ROOT = Path(__file__).resolve().parents[2]


class Client:
    def __init__(self, base):
        self.base = base
        self.jar = http.cookiejar.CookieJar()
        self.http = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.jar),
                                               urllib.request.ProxyHandler({}))

    def call(self, path, body=None, headers=None, raw=False):
        headers = dict(headers or {})
        if body is not None:
            headers.update({"Content-Type":"application/json","Origin":self.base})
        req = urllib.request.Request(self.base+path, data=None if body is None else json.dumps(
            body,ensure_ascii=False).encode(),headers=headers)
        try:
            resp = self.http.open(req, timeout=3)
        except urllib.error.HTTPError as e:
            resp = e
        with resp:
            status, data, rh = resp.status, resp.read(), dict(resp.headers.items())
        return (status, data, rh) if raw else (status, json.loads(data))

    def post(self, path, **body):
        code, data = self.call(path, body)
        if code != 200:
            raise AssertionError((code, data))
        return data


class Transport(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        for folder in ("client", "assets/audio", "data", "story"):
            (self.root / folder).mkdir(parents=True)
        (self.root / "client/index.html").write_text("<!doctype html><title>Host test</title>")
        (self.root / "assets/audio/test.ogg").write_bytes(b"OggS-private-audio-fixture")
        f = json.loads((ROOT / "shared/example.json").read_text())
        self.c = Campaign(f, audio={"TEST.L01":{"url":"/assets/audio/test.ogg","durationMs":75,
                    "text":"private demo","speaker":"denis","bus":"speech"}})
        self.now = 12_000
        self.game = Game(self.c, SaveStore(self.root / "data"), self.root / "assets", clock=lambda:self.now,wall=lambda:self.now)
        self.s = LANServer(("127.0.0.1",0), self.root,self.game)
        self.thread = threading.Thread(target=lambda:self.s.serve_forever(poll_interval=.01),daemon=True)
        self.thread.start()
        self.addCleanup(self.stop)
        self.base = "http://127.0.0.1:"+str(self.s.server_port)
        self.clients = {r:Client(self.base) for r in ("denis","vera")}

    def stop(self):
        self.s.shutdown()
        self.s.server_close()
        self.thread.join(1)

    def start(self):
        for r, client in self.clients.items():
            n,h,headers = client.call("/api/join", {"protocol":1,"nick":r,"role":r},raw=True)
            self.assertEqual(n,200)
            self.assertIn("HttpOnly",headers["Set-Cookie"]); self.assertIn("SameSite=Strict",headers["Set-Cookie"])
            client.post("/api/action",type="ready",value=True)
        self.rev = self.game.s["sceneRev"]
        for client in self.clients.values():
            client.post("/api/action",type="loaded",rev=self.rev)
        return self.clients["denis"],self.clients["vera"]

    def test_late_lobby_cancel_does_not_reload_the_newly_started_scene(self):
        # Denis cancels at the instant Vera starts. Her ready request arrives
        # first. The delayed click is rejected, not a rollback of both views.
        d, v = self.clients.values()
        for role, client in self.clients.items():
            client.post("/api/join",protocol=1,role=role,nick=role)
            client.post("/api/action",type="ready",value=True)
        pair = [client.call("/api/state")[1] for client in (d,v)]
        self.assertEqual([s["phase"] for s in pair], ["loading", "loading"])
        code, reply = d.call("/api/action", {"type":"ready", "value":False})
        self.assertEqual((code, reply["error"]), (409, "started"))
        for client, before in zip((d,v),pair):
            state = client.call("/api/state?seen=" + before["sceneTag"])[1]
            self.assertTrue(state.get("sceneUnchanged"))
            self.assertTrue(state["self"]["needsLoad"])
            loaded = client.post("/api/action",type="loaded",rev=before["sceneRev"])
        self.assertEqual(loaded["phase"], "playing")

    def test_repeated_loaded_receipt_does_not_rewrite_both_saves(self):
        d, v = self.start()
        generation = self.game.store.generation
        for client in (d,v):
            state = client.post("/api/action",type="loaded",rev=self.rev)
            self.assertEqual(state["phase"], "playing")
            self.assertFalse(state["self"]["needsLoad"])
        self.assertEqual(self.game.store.generation, generation)

    def test_real_http_independent_cookies_full_transition(self):
        d,v = self.start()
        for _ in range(10):
            self.now += 300
            for client in (d,v):
                self.assertEqual(client.call("/api/state")[0],200)
        a,b = [x.call("/api/state")[1] for x in (d,v)]
        self.assertNotEqual(a["self"]["role"],b["self"]["role"])
        self.assertNotEqual(a["scene"]["shots"],b["scene"]["shots"])
        self.assertTrue(a["decision"]); self.assertTrue(b["decision"])
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            result = list(pool.map(lambda x:x.post("/api/action",type="choice",rev=self.rev,key="TEST.C01",option="a"),(d,v)))
        self.assertEqual({x["phase"] for x in result},{"choice","loading"})
        self.assertEqual(d.call("/api/state")[1]["scene"]["id"],"TEST.END")
        self.assertEqual(d.call("/api/state")[1]["scene"]["id"],v.call("/api/state")[1]["scene"]["id"])

    def test_slow_authorized_resource_does_not_hold_the_game_lock(self):
        d, v = self.start()
        url = d.call("/api/state")[1]["scene"]["cues"][0]["url"]
        expected = b"OggS-private-audio-fixture"
        media = (self.root / "assets/audio/test.ogg").resolve()
        entered, finish = threading.Event(), threading.Event()
        native_resolve = Path.resolve

        def resolve(path, *args, **kwargs):
            if path == media and not entered.is_set():
                entered.set()
                if not finish.wait(5):
                    raise AssertionError("media metadata was not released")
            return native_resolve(path, *args, **kwargs)

        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool, patch.object(Path, "resolve", resolve):
            buffered = pool.submit(d.call, url, raw=True)
            try:
                self.assertTrue(entered.wait(2), "resource did not reach actual file resolution")
                self.assertEqual(pool.submit(v.call, "/", raw=True).result(1)[0], 200)
                self.assertEqual(pool.submit(v.call, "/api/state").result(1)[0], 200)
                self.assertEqual(v.call(url, raw=True)[0], 404)
                self.assertFalse(buffered.done())
                for _ in range(3):
                    self.now += 1000
                    self.assertEqual(d.call("/api/state")[0], 200)
                    self.assertEqual(v.call("/api/state")[0], 200)
                for client in (d, v):
                    client.post("/api/action", type="choice", rev=self.rev, key="TEST.C01", option="a")
                self.assertEqual(d.call("/api/state")[1]["scene"]["id"], "TEST.END")
                self.assertEqual(d.call(url, raw=True)[0], 404)
                self.assertFalse(buffered.done())
            finally:
                finish.set()
            status, received, headers = buffered.result(2)
            self.assertEqual((status, received, headers["Cache-Control"]), (200, expected, "no-store, private"))
        primary = SaveStore._valid(self.root / "data/session.json")
        self.assertEqual(primary, SaveStore._valid(self.root / "data/session.mirror.json"))
        ledger = primary["state"]["world"]["history"]
        self.assertEqual(list(ledger), ["TEST.C01"])
        self.assertEqual(ledger["TEST.C01"]["answers"], {"denis": "a", "vera": "a"})

    def test_scoped_tail_then_same_profile_reconnect_preserves_first_choice(self):
        # Actual LANServer routes, cookies, production opening and mirrored saves;
        # timing and compositor inputs are FIXTURES, not evidence of a rendered cut.
        from urllib.parse import urlencode
        from server.tests.native_saved_state import pair_result
        self.game.c = self.c = Campaign.from_disk(ROOT)
        d, v = self.clients["denis"], self.clients["vera"]
        for role, peer in self.clients.items():
            peer.post("/api/join", protocol=1, role=role, nick="QA " + role)
            peer.post("/api/action", type="ready", value=True)
        rev = d.call("/api/state")[1]["sceneRev"]
        d.post("/api/action", type="loaded", rev=rev, startReady=True)
        plan = v.post("/api/action", type="loaded", rev=rev, startReady=True)["startPlan"]
        d.post("/api/action", type="arm", rev=rev, id=plan["id"])
        go = v.post("/api/action", type="arm", rev=rev, id=plan["id"])["startPlan"]
        self.now = go["atServerMs"]
        tags = {r: peer.call("/api/state")[1]["sceneTag"] for r, peer in self.clients.items()}

        def poll(peer, seat, presented, **extra):
            q = dict(rev=rev, playedMs=presented, recover=1, ackTag=tags[seat], seen=tags[seat])
            q.update(extra)
            code, state = peer.call("/api/state?" + urlencode(q))
            self.assertEqual(code, 200)
            return state

        for pos in range(0, 24000, 1000):
            if pos:
                self.now += 1000
            poll(d, "denis", pos)
            poll(v, "vera", pos)
        self.now += 1000
        da = poll(d, "denis", 23157)
        va = poll(v, "vera", 23712)
        self.assertTrue(da["endBarrier"] and va["endBarrier"])
        self.assertEqual(va["elapsedMs"], 24000)
        # Keep the host client current; the guest closes the document before
        # presenting its tail. No poll by the departed guest in this interval.
        for _ in range(3):
            self.now += 1000
            waiting = poll(d, "denis", 24000)
        self.assertEqual(waiting["phase"], "playing")
        self.assertIn("connection", waiting["pauseReasons"])
        # Fresh document, same profile and same Radmin host address: move only
        # this client's own stored cookie into its new HTTP connection context.
        returning = Client(self.base)
        for cookie in v.jar:
            returning.jar.set_cookie(cookie)
        again = poll(returning, "vera", 24000, fresh=1)
        self.assertEqual((again["phase"], again["self"]["role"]), ("playing", "vera"))
        self.assertIn("shots", again["scene"])  # refresh is never an elided scene
        self.assertTrue(again["self"]["needsLoad"])
        self.assertEqual(again["self"]["recovery"]["fromMs"], 23712)
        self.assertNotIn("recovery", again["partner"])
        loaded = returning.post("/api/action", type="loaded", rev=rev)
        self.assertTrue(loaded["self"]["recovery"]["ready"])

        def saved():
            result = pair_result(self.root / "data")
            self.assertEqual((result["validCopies"], result["sameSnapshot"]), (2, True))
            return result["snapshots"][0]

        before = saved()
        self.assertEqual((before["phase"], before["confirmed"]["vera"]), ("playing", 23712))
        self.assertFalse(before["firstDecisionResolved"])
        self.assertEqual(before["recovery"]["vera"]["toMs"], 24000)
        # Receiving an HTTP 200 on the fresh document was not a frame receipt.
        waiting = poll(returning, "vera", 23712)
        self.assertTrue(waiting["endBarrier"])
        done = poll(returning, "vera", 24000)
        self.assertEqual((done["phase"], done["sceneUnchanged"]), ("choice", True))
        ready = saved()
        self.assertEqual(ready["phase"], "choice")
        self.assertEqual(ready["confirmed"], {"denis":24000, "vera":24000})
        self.assertFalse(ready["firstDecisionResolved"])  # decision shown, not committed
        for peer, state in ((d, d.call("/api/state")[1]), (returning, done)):
            opt = state["decision"]["options"][0]["id"]
            outcome = peer.post("/api/action", type="choice", rev=rev, key=state["decision"]["key"], option=opt)
        self.assertEqual(outcome["phase"], "loading")
        receipt = saved()
        self.assertTrue(receipt["firstDecisionResolved"])
        self.assertEqual(receipt["outcomeCode"], outcome["scene"]["id"])
        for peer, seat in ((d, "denis"), (returning, "vera")):
            actual = peer.call("/api/state?fresh=1")[1]
            self.assertEqual((actual["self"]["role"], actual["sceneRev"], actual["scene"]["id"]),
                             (seat, receipt["sceneRev"], receipt["outcomeCode"]))

    def test_role_scoped_bytes_and_no_raw_assets(self):
        d,v = self.start()
        a,b = [x.call("/api/state")[1] for x in (d,v)]
        url=a["scene"]["cues"][0]["url"]
        self.assertTrue(url.startswith("/media/"))
        self.assertNotIn(url,json.dumps(b))
        code,data,h = d.call(url,headers={"Range":"bytes=0-3"},raw=True)
        self.assertEqual((code,data),(206,b"OggS"))
        self.assertEqual(h["Content-Range"],f"bytes 0-3/{(self.root / 'assets/audio/test.ogg').stat().st_size}")
        self.assertEqual(v.call(url)[0],404)
        for path in ("/assets/audio/test.ogg","/story/campaign.json","/PROGRESS.txt","/docs/GAME_BRIEF.txt","/data/session.json"):
            self.assertEqual(d.call(path)[0],404)
        self.assertEqual(d.call("/",raw=True)[0],200)

    def test_fresh_reload_need_load_and_foreign_session_cannot_claim(self):
        d,v = self.start()
        self.now+=500
        p=d.call("/api/state?fresh=1")[1]
        self.assertTrue(p["self"]["needsLoad"])
        self.assertIn("loading",v.call("/api/state")[1]["pauseReasons"])
        d.post("/api/action",type="loaded",rev=self.rev)
        self.assertFalse(v.call("/api/state")[1]["paused"])
        guest=Client(self.base)
        self.assertEqual(guest.call("/api/state")[0],401)
        self.assertEqual(guest.call("/api/join",{"protocol":1,"nick":"guest","role":"vera"})[0],409)

    def test_second_host_cannot_race_same_save_root(self):
        with host_lock(self.root / "data"):
            with self.assertRaises(SaveError):
                with host_lock(self.root / "data"):
                    pass


    def test_socket_bind_never_reverse_resolves_or_fixes_port_zero(self):
        with patch("socket.getfqdn",side_effect=AssertionError("reverse DNS was queried")), \
                patch("server.main.discover_links",return_value=[]):
            with LANServer(("127.0.0.1",0),self.root,self.game) as ls:
                self.assertEqual(ls.server_name,"127.0.0.1")
                self.assertGreater(ls.server_port,0)
                self.assertEqual(ls.server_port,ls.socket.getsockname()[1])

    def test_only_local_shareable_host_can_offer_manual_invitation(self):
        d=self.clients["denis"]
        loop=d.call("/api/lobby")[1]
        self.assertFalse(loop["canInvite"]); self.assertNotIn("port",loop)
        self.assertEqual(loop["links"],[])
        # Reproduce the discovery outcome on a listener that accepts LAN: no
        # adapter found. Do not bind a public testing port merely to inspect DTOs.
        self.s.invite_enabled=True
        local=d.call("/api/lobby")[1]
        self.assertEqual((local["canInvite"],local["port"],local["links"]),(True,self.s.server_port,[]))
        self.s.links=[{"label":"Radmin VPN","url":"http://26.10.0.4:3852/","preferred":True}]
        from server.main import Handler
        with patch.object(Handler,"_local_peer",return_value=False):
            guest=d.call("/api/lobby")[1]
            self.assertEqual(guest["links"],[])
            self.assertFalse(guest["canInvite"]);self.assertNotIn("port",guest)

    def test_explicit_audio_ack_survives_restart_and_lost_response(self):
        choice=self.c.scenes[self.c.start]["decision"]
        choice["order"]="denisFirst"
        choice["denis"]["options"][0]["relay"]={"lineId":"TEST.L01"}
        d,v=self.start();d.call("/api/state?relay=1")
        for _ in range(10):
            self.now+=300;d.call("/api/state");v.call("/api/state")
        first={"type":"choice","rev":self.rev,"key":"TEST.C01","option":"a"}
        ack={"type":"relay_done","rev":self.rev,"key":"TEST.C01"}
        self.assertEqual(d.call("/api/action",ack)[0],409)
        a=d.call("/api/action",first)[1]
        self.assertTrue(a["self"]["relayNeedsAck"]);self.assertEqual(a["self"]["relay"]["key"],"TEST.C01")
        b=v.call("/api/state")[1]
        self.assertTrue(b["decision"]["waitPeerAudio"]);self.assertNotIn("relayNeedsAck",b["partner"])
        self.assertEqual(v.call("/api/action",first)[1]["error"],"peer_audio")
        self.assertEqual(v.call("/api/action",ack)[0],409)
        self.s.game=self.game=Game(self.c,SaveStore(self.root/"data"),self.root/"assets",
                                  clock=lambda:self.now,wall=lambda:self.now)
        for peer in (d,v):
            peer.call("/api/state?fresh=1&relay=1");peer.post("/api/action",type="loaded",rev=self.rev)
        self.assertTrue(d.call("/api/state")[1]["self"]["relayNeedsAck"])
        self.assertEqual(v.call("/api/action",first)[1]["error"],"peer_audio")
        self.assertNotIn("relay",d.call("/api/action",ack)[1]["self"])
        self.assertEqual(d.call("/api/action",ack)[0],200)
        self.assertNotIn("waitPeerAudio",v.call("/api/state")[1]["decision"])
        self.assertEqual(v.call("/api/action",first)[1]["phase"],"loading")
        self.assertEqual(d.call("/api/action",ack)[0],200)
        self.assertEqual(v.call("/api/action",ack)[0],409)
    def test_advertised_sender_without_local_file_does_not_deadlock(self):
        choice=self.c.scenes[self.c.start]["decision"];choice["order"]="denisFirst"
        choice["denis"]["options"][0]["relay"]={"lineId":"TEST.MISSING"}
        self.c.audio["TEST.MISSING"]={"url":"/assets/audio/absent.ogg","durationMs":95}
        d,v=self.start();d.call("/api/state?relay=1")
        for _ in range(10):
            self.now+=300;d.call("/api/state");v.call("/api/state")
        first={"type":"choice","rev":self.rev,"key":"TEST.C01","option":"a"}
        self.assertNotIn("relayNeedsAck",d.call("/api/action",first)[1]["self"])
        self.assertNotIn("waitPeerAudio",v.call("/api/state")[1]["decision"])
        self.assertEqual(v.call("/api/action",first)[1]["phase"],"loading")

    def test_only_exact_previous_role_view_is_elided_and_never_on_refresh_or_restart(self):
        d,v=self.start();a=d.call("/api/state")[1];b=v.call("/api/state")[1]
        tag=a["sceneTag"]; self.assertEqual(len(tag),22);self.assertNotEqual(tag,b["sceneTag"])
        cached=lambda peer:peer.call("/api/state?seen="+tag)[1]
        self.assertTrue(cached(d)["sceneUnchanged"]);self.assertIsNone(cached(d)["scene"])
        self.assertEqual(cached(v)["scene"],b["scene"]);self.assertNotIn("sceneUnchanged",cached(v))
        self.now+=350;self.assertEqual(cached(d)["elapsedMs"],350)
        self.assertIsNotNone(d.call("/api/state?seen="+tag+"&fresh=1")[1]["scene"])
        self.s.game=self.game=Game(self.c,SaveStore(self.root/"data"),self.root/"assets",
                                  clock=lambda:self.now,wall=lambda:self.now)
        new=cached(d); self.assertEqual(new["sceneRev"],a["sceneRev"])
        self.assertNotEqual(new["sceneTag"],tag)
        self.assertNotEqual(new["scene"]["cues"][0]["url"],a["scene"]["cues"][0]["url"])
        self.assertNotIn("sceneUnchanged",new)
    def test_supplied_frame_scope_independently_proves_current_process_role_and_scene(self):
        d,v=self.start();old_d=d.call("/api/state")[1];old_v=v.call("/api/state")[1]
        tag=old_d["sceneTag"];rev=old_d["sceneRev"]
        def get(peer,ms,extra=""):
            return peer.call(f"/api/state?rev={rev}&playedMs={ms}&recover=1"+extra)[1]
        self.now+=500
        get(v,350,"&ackTag="+tag)  # a peer cannot use a valid tag for the other seat
        get(d,350,"&ackTag=&ackTag="+tag)  # malformed must not become legacy
        get(d,350,"&ackTag=")
        self.assertEqual(self.game.s["display"]["confirmed"],{})
        full=get(d,350,"&ackTag="+tag)
        self.assertIn("shots",full["scene"])  # no 'seen' needed for a scoped report
        self.assertEqual(self.game.s["display"]["confirmed"],{"denis":350})
        get(v,330)  # protocol 1 compatibility for existing clients
        self.assertEqual(self.game.s["display"]["confirmed"],{"denis":350,"vera":330})
        self.s.game=self.game=Game(self.c,SaveStore(self.root/"data"),self.root/"assets",
                                  clock=lambda:self.now,wall=lambda:self.now)
        new_d=d.call("/api/state")[1];new_v=v.call("/api/state")[1]
        self.assertEqual((new_d["sceneRev"],new_v["sceneRev"]),(rev,rev))
        self.assertNotEqual(new_d["sceneTag"],tag);self.assertNotEqual(new_v["sceneTag"],old_v["sceneTag"])
        for x in (d,v):x.post("/api/action",type="loaded",rev=rev)
        self.now+=500
        get(d,450,"&ackTag="+tag);get(v,450,"&ackTag="+old_v["sceneTag"])
        self.assertEqual(self.game.s["display"]["confirmed"],{})
        get(d,450,"&ackTag="+new_d["sceneTag"])
        get(v,432,"&ackTag="+new_v["sceneTag"]+"&seen="+new_v["sceneTag"])
        self.assertEqual(self.game.s["display"]["confirmed"],{"denis":450,"vera":432})

    def test_compact_receipt_does_not_remove_live_choice_or_finished_marker(self):
        d,v=self.start();tag=d.call("/api/state")[1]["sceneTag"]
        for _ in range(10):
            self.now+=300;d.call("/api/state");v.call("/api/state")
        active=d.call("/api/state?seen="+tag)[1]
        self.assertEqual(active["decision"]["key"],"TEST.C01");self.assertTrue(active["sceneUnchanged"])
        for x in (d,v): x.post("/api/action",type="choice",rev=self.rev,key="TEST.C01",option="a")
        new=d.call("/api/state?seen="+tag)[1]
        self.assertNotIn("sceneUnchanged",new); self.assertEqual(new["scene"]["id"],"TEST.END")
        for x in (d,v): x.post("/api/action",type="loaded",rev=new["sceneRev"])
        for _ in range(4):
            self.now+=250;d.call("/api/state");v.call("/api/state")
        end=d.call("/api/state?seen="+new["sceneTag"])[1]
        self.assertEqual(end["phase"],"finished");self.assertIsNone(end["scene"])
        self.assertNotIn("sceneUnchanged",end);self.assertNotIn("sceneTag",end)

    def test_persistent_peer_can_send_next_valid_post_after_rejection(self):
        d,_=self.start()
        p=http.client.HTTPConnection("127.0.0.1",self.s.server_port,timeout=3)
        self.addCleanup(p.close)
        headers={"Cookie":"; ".join(c.name+"="+c.value for c in d.jar),
                 "Origin":self.base,"Content-Type":"application/json"}
        p.request("POST","/api/action",json.dumps({"type":"loaded","rev":self.rev-1}),headers)
        rejection=p.getresponse();rejection.read()
        self.assertEqual(rejection.status,409)
        self.assertEqual(rejection.getheader("Connection","").lower(),"close")
        p.request("POST","/api/action",json.dumps({"type":"pause","value":True}),headers)
        success=p.getresponse();payload=json.loads(success.read())
        self.assertEqual(success.status,200);self.assertTrue(payload["self"]["manualPause"])

    def test_split_stage_modules_use_javascript_mime_and_exact_names(self):
        target = self.root / "assets/visual"
        target.mkdir(exist_ok=True)
        for name in ("stage_space.mjs", "stage_lighting.mjs", "cinematic_grade.mjs", "stage_paths.mjs", "stage_props.mjs", "stage_ticket.mjs", "stage_retirement.mjs"):
            (target/name).write_text("export const example = 1;")
            status, data, headers = self.clients["denis"].call("/assets/visual/"+name, raw=True)
            self.assertEqual((status, data), (200, b"export const example = 1;"))
            self.assertEqual(headers["Content-Type"].split(";")[0], "text/javascript")
        (target/"stage_notes.mjs").write_text("not public")
        self.assertNotEqual(self.clients["denis"].call("/assets/visual/stage_notes.mjs", raw=True)[0], 200)

    def test_only_named_visual_modules_are_public(self):
        target=self.root/"assets/visual";target.mkdir(exist_ok=True)
        for name in ("look.mjs","skin_frusta.mjs","reading_box_surface.mjs","station_copy_annex.mjs","court_paper_grip.mjs","private.mjs"):(target/name).write_text("export const test = true;")
        self.assertEqual(self.clients["denis"].call("/assets/visual/look.mjs",raw=True)[0],200)
        self.assertEqual(self.clients["vera"].call("/assets/visual/skin_frusta.mjs",raw=True)[0],200)
        self.assertEqual(self.clients["denis"].call("/assets/visual/reading_box_surface.mjs",raw=True)[0],200)
        self.assertEqual(self.clients["vera"].call("/assets/visual/station_copy_annex.mjs",raw=True)[0],200)
        for r in ("denis","vera"):
            self.assertEqual(self.clients[r].call("/assets/visual/court_paper_grip.mjs",raw=True)[0],200)
        self.assertEqual(self.clients["vera"].call("/assets/visual/private.mjs")[0],404)

    def test_wire_cold_start_both_ready_before_go_and_delayed_session_recovers(self):
        d,v=self.clients["denis"],self.clients["vera"]
        for r,peer in self.clients.items():
            peer.post("/api/join",protocol=1,role=r,nick="Q "+r)
            peer.post("/api/action",type="ready",value=True)
        rev=self.game.s["sceneRev"]
        a=d.post("/api/action",type="loaded",rev=rev,startReady=True)
        self.assertNotIn("startPlan",a)
        plan=v.post("/api/action",type="loaded",rev=rev,startReady=True)["startPlan"]
        self.assertEqual(d.call("/api/state")[1]["startPlan"],plan)
        d.post("/api/action",type="arm",rev=rev,id=plan["id"])
        go=v.post("/api/action",type="arm",rev=rev,id=plan["id"])
        self.assertEqual(go["startPlan"]["atServerMs"],go["serverTimeMs"]+1500)
        self.now+=1430
        self.assertEqual(d.call("/api/state")[1]["elapsedMs"],0)
        self.now+=300
        first=d.call("/api/state?rev="+str(rev)+"&playedMs=230&recover=1")[1]
        self.assertEqual(first["elapsedMs"],230);self.assertEqual(first["phase"],"playing")
        late=v.post("/api/action",type="hold",rev=rev,reason="drift",value=True,startId=plan["id"])
        self.assertEqual(late["self"]["recovery"]["fromMs"],0);self.assertEqual(late["self"]["recovery"]["toMs"],230)
        self.assertIsNone(d.call("/api/state")[1]["self"]["recovery"])
        self.now+=230
        done=v.call("/api/state?rev="+str(rev)+"&playedMs=230&recover=1")[1]
        self.assertFalse(done["paused"]);self.assertNotIn("startPlan",done)
