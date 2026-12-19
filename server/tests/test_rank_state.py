"""Two real HTTP clients, ledger ownership and same wardrobe after reopening a save.

Models are descriptors in this fixture. A successful test is not a Premiere/
Blender or visual check of the manufactured uniforms.
"""
import json
import tempfile
import threading
import unittest
from pathlib import Path
from server.campaign import Campaign
from server.game import Game
from server.main import LANServer
from server.store import SaveStore
try:
    from .test_http import Client,ROOT
except ImportError:  # discovery loads this test as a top-level module
    from test_http import Client,ROOT

class RankSaveWire(unittest.TestCase):
    def test_promotion_and_archived_uniform_for_each_peer_across_reopen(self):
        ledger=json.loads((ROOT/"story/ranks.json").read_text(encoding="utf-8-sig"))
        eps=("E01","E06","E09");scenes={}
        stage={"cast":[{"role":r,"model":"assets/visual/"+r+".glb"} for r in ("denis","vera","lida")]}
        for i,ch in enumerate(eps):
            sid=ch+".R01"
            shots=[{"id":sid+".P01","visibility":"both","atMs":0,"durationMs":100,"kind":"stage","visual":stage}]
            if ch=="E09":shots.append({"id":sid+".PA","visibility":"both","atMs":100,"durationMs":100,"kind":"stage","visual":stage,
                                       "frame":"archive","sourceChapter":"E01"})
            scenes[sid]={"id":sid,"chapter":ch,"durationMs":100*len(shots),"shots":shots,"cues":[],
                         "outcomes":[{"when":{},"next":eps[i+1]+".R01" if i+1<len(eps) else None}]}
        campaign=Campaign({"schema":1,"start":"E01.R01","scenes":scenes},ranks=ledger);now=[3000]
        with tempfile.TemporaryDirectory() as tmp:
            directory=Path(tmp)
            make=lambda:Game(campaign,SaveStore(directory/"save"),directory,lambda:now[0],lambda:now[0])
            game=make()
            with LANServer(("127.0.0.1",0),directory,game) as srv:
                th=threading.Thread(target=lambda:srv.serve_forever(.01),daemon=True);th.start()
                try:
                    peers={r:Client("http://127.0.0.1:"+str(srv.server_port)) for r in ("denis","vera")}
                    for r,p in peers.items():
                        p.post("/api/join",protocol=1,role=r,nick="Q "+r)
                        p.post("/api/action",type="ready",value=True)
                    for ch,wanted in zip(eps,("trainee","patrol","elite")):
                        def inspect():
                            out={}
                            for r,p in peers.items():
                                state=p.call("/api/state")[1];out[r]=state["sceneRev"]
                                sh=state["scene"]["shots"];self.assertEqual(state["scene"]["chapter"],ch)
                                vals={e["role"]:e.get("uniformTier") for e in sh[0]["visual"]["cast"]}
                                self.assertEqual(vals,{"denis":wanted,"vera":wanted,"lida":None})
                                self.assertNotIn("ranks",str(state));self.assertNotIn("sourceChapter",str(state))
                                if ch=="E09":
                                    self.assertEqual([x.get("uniformTier") for x in sh[1]["visual"]["cast"]],
                                                     ["trainee","trainee",None])
                            return out
                        before=inspect();srv.game=make()
                        for p in peers.values():p.call("/api/state?fresh=1")
                        self.assertEqual(inspect(),before)
                        for r,p in peers.items():p.post("/api/action",type="loaded",rev=before[r])
                        now[0]+=scenes[ch+".R01"]["durationMs"]
                        for p in peers.values():p.call("/api/state")
                finally:srv.shutdown();th.join(2)
