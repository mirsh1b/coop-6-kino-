"""Both legal occupied stations × both existing outcomes. Not a cinema review."""
from copy import deepcopy
import json
from itertools import product
from pathlib import Path
import sys
from threading import Thread
import unittest

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from server.campaign import Campaign
from tools.qa.checkpoint_preflight import _prefix, prepare
from server.main import COOKIE, LANServer
from server.tests.test_http import Client
from tools.release.candidate import published_visual_media

SEATS=("denis","vera")
KIND=sys.argv.pop() if sys.argv[-1] in ("loss","wound") else "loss"
TARGET="E09.S05"
CHECKPOINTS={"loss":("h1","d"),"wound":("m2e09wd","m2e09wv")}

def read(path):
    return json.loads((ROOT/path).read_bytes())

def histories(campaign):
    for seed,inside in (("h1","denis"),("d","vera")):
        route=read(f"story/tests/routes/{seed}.json")
        before=_prefix(campaign,route,"E09.S03")[0]
        relevant={
            seat:[row["id"] for row in campaign.options("E09.S03",seat,before,{})["options"]]
            for seat in SEATS
        }
        seen=set()
        jobs=[tuple(route["E09.C03"][s] for s in SEATS),*product(*(relevant[s] for s in SEATS))]
        for votes in jobs:
            route["E09.C03"]=dict(zip(SEATS,votes))
            world=_prefix(campaign,route,TARGET)[0]
            flags=world["flags"]; outcome=flags.get("lead.result")
            if outcome not in ("loss","wound") or outcome in seen:
                continue
            assert flags["inside"]==flags["lead.subject"]==inside
            seen.add(outcome)
            yield inside,outcome,deepcopy(route),world
        assert seen=={"loss","wound"}, (inside,seen)

class AdverseGrants(unittest.TestCase):
    def test_existing_rules_and_selected_media(self):
        campaign=Campaign.from_disk(ROOT)
        checked=set()
        for inside,outcome,route,world in histories(campaign):
            if outcome!=KIND:
                continue
            checked.add(inside)
            original=deepcopy(world)
            opened=set()
            for seat,i in zip(SEATS,range(2)):
                with self.subTest(inside=inside,seat=seat,outcome=outcome):
                    granted=[]
                    def grant(path):
                        granted.append(path)
                        return path
                    projected=campaign.project(TARGET, seat,world,{},grant)
                    self.assertEqual(projected["durationMs"],18000)
                    start,finish=projected["shots"]
                    self.assertEqual((start["atMs"],start["durationMs"],finish["atMs"],finish["durationMs"]),(0,8000,8000,10000))
                    number=("05","06")[i] if KIND=="loss" else ("07","08")[i]
                    self.assertEqual(finish["id"],TARGET+".P"+number)
                    b,p=start["visual"],finish["visual"]
                    self.assertEqual(p["setup"],"measured")
                    self.assertEqual(b["dressing"],p["dressing"])
                    self.assertEqual(b["cast"],p["cast"])
                    self.assertEqual(p["role"],seat)
                    self.assertNotIn("insideVeraCut",p)
                    self.assertNotIn("portraits",p)
                    motion=f"assets/visual/clips/e09_threshold_{KIND}_{number}_{inside[0]}.json"
                    self.assertEqual(p["clipUrl"],motion)
                    self.assertNotIn(motion,opened)
                    self.assertEqual([x for x in granted if f"e09_threshold_{KIND}" in x],[motion])
                    self.assertTrue(all((ROOT/x).is_file() for x in granted))
                    self.assertEqual(set(read(motion)["props"]),set(read(b["clipUrl"])["props"]))
                    opened.add(motion)
                    # Stable user-selected cues and next scene are not rewritten.
                    self.assertIn("E09.S05.Q009",{q["id"] for q in projected["cues"]})
                    self.assertNotIn("E09.S05.F010",{q["id"] for q in projected["cues"]})
            self.assertEqual(world,original)
            next_world=deepcopy(world)
            successor=campaign.transition(TARGET,next_world,{})
            self.assertEqual(successor,"E09.S06")
            self.assertEqual(next_world["status"][inside],"dead" if KIND=="loss" else "wounded")
            print("authorized case",inside,outcome,route["E09.C03"],route["E09.C04"])
        self.assertEqual(checked,set(SEATS))

    def test_restored_game_grants_from_actual_http(self):
        for inside,recipe in zip(SEATS,CHECKPOINTS[KIND]):
            with self.subTest(inside=inside,recipe=recipe):
                with prepare(ROOT,TARGET,recipe) as checkpoint:
                    self.assertTrue(checkpoint.evidence["primaryVerified"])
                    self.assertTrue(checkpoint.evidence["mirrorVerified"])
                    self.assertTrue(checkpoint.evidence["chapterVerified"])
                    with LANServer(("127.0.0.1",0),ROOT,checkpoint.game) as host:
                        thread=Thread(target=host.serve_forever,kwargs={"poll_interval":.01},daemon=True);thread.start()
                        try:
                            addr=f"http://127.0.0.1:{host.server_port}"
                            peers={s:(Client(addr),{"Cookie":COOKIE+"="+checkpoint.credential_for(s)}) for s in SEATS}
                            for i,(seat,(peer,headers)) in enumerate(peers.items()):
                                other,other_headers=peers[SEATS[1-i]]
                                self.assertEqual(peer.call("/",headers=headers,raw=True)[0],200)
                                code,state=peer.call("/api/state?fresh=1",headers=headers)
                                self.assertEqual((code,state["self"]["role"],state["scene"]["id"]),(200,seat,TARGET))
                                shot=state["scene"]["shots"][1]
                                a=shot["visual"]
                                number=("05","06")[i] if KIND=="loss" else ("07","08")[i]
                                path=f"assets/visual/clips/e09_threshold_{KIND}_{number}_{inside[0]}.json"
                                code,served,_=peer.call(a["clipUrl"],headers=headers,raw=True)
                                self.assertEqual((code,served),(200,(ROOT/path).read_bytes()))
                                self.assertEqual(other.call(a["clipUrl"],headers=other_headers,raw=True)[0],404)
                                cue=next(q for q in state["scene"]["cues"] if q["id"]=="E09.S05.Q009")
                                code,sound,_=peer.call(cue["url"],headers=headers,raw=True)
                                self.assertEqual(code,200)
                                self.assertTrue(sound.startswith(b"OggS"))
                            self.assertEqual(checkpoint.game.s["elapsedMs"],0,"HTTP checks must not be presented as playback")
                        finally:
                            host.shutdown();thread.join(2)

    def test_pack_list_reaches_both_stations_without_creating_zip(self):
        fresh=read("art/units/E09.json")["shots"]
        ids=("05","06") if KIND=="loss" else ("07","08")
        visuals={TARGET+".P"+n:fresh[TARGET+".P"+n] for n in ids}
        media,_=published_visual_media({"shots":visuals},[read("story/episodes/E09.json")])
        for number,letter in product(ids,("d","v")):
            name=f"assets/visual/clips/e09_threshold_{KIND}_{number}_{letter}.json"
            self.assertIn(name,media)

if __name__=="__main__":
    unittest.main()
