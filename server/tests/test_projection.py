import json
import tempfile
import unittest
from pathlib import Path
from server.campaign import Campaign
from server.media import MediaAccess
from server.rules import StoryError, initial_world

ROOT=Path(__file__).resolve().parents[2]


class PresentationRights(unittest.TestCase):
    def setUp(self):
        self.fixture=json.loads((ROOT/"shared/example.json").read_text())
        self.sid=self.fixture["start"]
        self.row=self.fixture["scenes"][self.sid]
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.media=MediaAccess(Path(self.temp.name))
        for r in ("denis","vera"): self.media.begin(r,1)
        self.world=initial_world()
        self.cast={"denis":"Денис", "vera":"Вера"}
        self.audio={"TEST.L01":{"url":"/assets/audio/line.ogg","bus":"radio","speaker":"denis","text":"А",
                    "durationMs":95,"segments":[{"atMs":0,"endMs":95,"text":"А"}],"recipe":"host only"}}
        self.c=Campaign(self.fixture,self.audio,{"FX.01":{"url":"/assets/audio/bed.ogg","durationMs":100,"loop":True,"bus":"ambience"}},
                        {"schema":1,"shots":{self.row["shots"][0]["id"]:{"set":"x","card":"assets/visual/ticket.png",
                         "model":"assets/visual/room.glb","cast":[{"role":"denis","model":"assets/visual/actor.glb"}]}}},self.cast)
    def proj(self,role):
        return self.c.project(self.sid,role,self.world,{},lambda p:self.media.issue(role,p),lambda p:self.media.cache_key(role,p))
    def test_only_authorized_card_and_cache_key_not_grants(self):
        a,b=self.proj("denis"),self.proj("vera")
        vis=a["shots"][0]["visual"]
        for k in ("modelUrl","cardUrl"): self.assertTrue(vis[k].startswith("/media/"))
        self.assertNotIn("cardUrl",json.dumps(b))
        self.assertNotIn("room.glb",json.dumps(a))
        self.assertIsNone(self.media.resolve("denis",vis["modelKey"]))
        self.media.begin("denis",2)
        v2=self.proj("denis")["shots"][0]["visual"]
        self.assertEqual(vis["modelKey"],v2["modelKey"])
        self.assertNotEqual(vis["modelUrl"],v2["modelUrl"])
        self.assertNotEqual(self.media.cache_key("vera","assets/visual/room.glb"),v2["modelKey"])
    def test_motion_track_is_only_issued_to_projected_seat(self):
        src = self.c.visual[self.row["shots"][0]["id"]]
        src["clip"] = "assets/visual/clips/c001.json"
        a = self.proj("denis")["shots"][0]["visual"]
        self.assertTrue(a["clipUrl"].startswith("/media/"))
        self.assertTrue(a["clipKey"])
        self.assertNotIn("clipUrl", str(self.proj("vera")))
        for invalid in ("visual/credits.json", "visual/clips/sub/todo.json", "audio/catalog.json", "visual/clips/../secret.json"):
            with self.assertRaises(ValueError):
                self.media.issue("denis",invalid)

    def test_localized_labels_measured_segments_and_dead_speech(self):
        a=self.proj("denis")["cues"][0]
        self.assertEqual(a["speakerLabel"],"Денис")
        self.assertEqual(a["segments"][0]["endMs"],a["durationMs"])
        self.assertNotIn("recipe",a)
        self.world["status"]["denis"]="dead"
        self.assertEqual(self.proj("denis")["cues"],[])
        self.row["cues"][0]["archive"]=True
        self.assertEqual(self.proj("denis")["cues"][0]["archive"],True)
    def test_relay_only_for_authorized_following_seat(self):
        dec=self.row["decision"];dec["denis"]["options"][0]["relay"]={"lineId":"TEST.L01"}
        opts=lambda who,ans:self.c.options(self.sid,who,self.world,ans,lambda path:self.media.issue(who,path))
        self.assertNotIn("relay",opts("vera",{"denis":"a"}))  # parallel never leaks
        dec["order"]="denisFirst"
        self.assertIsNone(opts("vera",{}))
        self.assertNotIn("relay",opts("denis",{"denis":"a"}))
        self.assertEqual(opts("vera",{"denis":"a"})["relay"]["id"],"TEST.C01.relay")
        self.assertNotIn("relay",opts("vera",{"denis":"b"}))
    def test_continuous_take_and_safe_choice_ambience(self):
        self.row.update(cameraLock=True,take={"id":"T","offsetMs":45000,"totalMs":135000})
        self.row["cues"]=[{"id":"F","fxId":"FX.01","visibility":"both","atMs":100,"loop":True,"holdBed":True}]
        s=self.proj("vera")
        self.assertEqual((s["takeId"],s["takeOffsetMs"],s["takeDurationMs"]),("T",45000,135000))
        self.assertTrue(s["cameraLock"])
        self.assertEqual(s["cues"][0]["durationMs"],s["durationMs"]-100)
        self.assertTrue(s["cues"][0]["holdBed"])

    def test_lite_only_for_visible_set_and_actors_with_existing_model(self):
        src=self.c.visual[self.row["shots"][0]["id"]]
        src["lite"]="assets/visual/lod/set01.glb"
        src["cast"][0]["lite"]="/assets/visual/lod/actor01.glb"
        src["cast"].append({"role":"hidden","visibility":"vera","model":"assets/visual/actor02.glb",
                            "lite":"assets/visual/lod/actor02.glb"})
        a=self.proj("denis")["shots"][0]["visual"]
        self.assertNotIn("hidden",str(a)); self.assertNotIn("lod/",str(a))
        self.assertNotEqual(a["modelKey"],a["liteKey"])
        for entry in (a, a["cast"][0]):
            self.assertTrue(entry["liteUrl"].startswith("/media/"))
            self.assertNotEqual(entry["liteUrl"],entry["modelUrl"])
        self.assertNotIn("liteUrl",str(self.proj("vera")))
        del src["cast"][0]["model"]
        self.assertNotIn("liteUrl", self.proj("denis")["shots"][0]["visual"]["cast"][0])
    def test_lite_binding_rejects_non_lod_and_wrong_type(self):
        src=self.c.visual[self.row["shots"][0]["id"]]
        for invalid in ("assets/visual/lod/x.json", "assets/visual/lod/../hidden.glb",
                        "assets/visual/lod/nested/file.glb", "assets/audio/line.ogg",False):
            src["lite"]=invalid
            with self.assertRaises(StoryError): self.proj("denis")

    def test_archive_source_only_a_continuous_already_experienced_interval(self):
        take="E08.T01"; first=self.sid; other=first+".B"; now=first+".C"
        self.row.update(durationMs=45000,take={"id":take,"offsetMs":0,"totalMs":90000})
        self.c.scenes[other]={**self.row,"id":other,"take":{"id":take,"offsetMs":45000,"totalMs":90000}}
        src={"id":now+".P01","visibility":"denis","frame":"archive","atMs":0,"durationMs":18000,
             "sourceTakeId":take,"sourceOffsetMs":40000}
        self.c.scenes[now]={"id":now,"chapter":"E08","durationMs":18000,"shots":[src],"cues":[]}
        arch=lambda role:self.c.project(now,role,self.world,{},lambda p:"opaque")["shots"]
        self.world["visited"]=[first,now]
        self.assertNotIn("sourceTakeId",arch("denis")[0])
        self.world["visited"]=[first,other,now]
        self.assertEqual(arch("denis")[0]["sourceOffsetMs"],40000)
        self.assertEqual(arch("denis")[0]["sourceTakeId"],take);self.assertEqual(arch("vera"),[])
        src["frame"]="cinema";self.assertNotIn("sourceTakeId",arch("denis")[0])
        src["frame"]="archive";src["sourceOffsetMs"]=79000
        self.assertNotIn("sourceTakeId",arch("denis")[0])

    def test_outfit_of_visible_principal_uses_witnessed_rank_not_the_current_seat(self):
        src=self.c.visual[self.row["shots"][0]["id"]];sh=self.row["shots"][0]
        self.row["chapter"]="E09";self.world["visited"]=["EARLY",self.sid]
        self.c.scenes["EARLY"]={"id":"EARLY","chapter":"E01"}
        self.c.ranks={"E01":{"rank":"trainee","kit":"trainee"},"E09":{"rank":"elite","kit":"elite"}}
        sh["visibility"]="both"
        src["cast"].extend([{"role":"vera"},{"role":"lida"},{"role":"private","visibility":"vera"}])
        proj=lambda who:{c["role"]:c.get("uniformTier") for c in self.proj(who)["shots"][0]["visual"]["cast"]}
        for who in ("denis","vera"):
            val=proj(who);self.assertEqual(val["denis"],"elite");self.assertEqual(val["vera"],"elite")
            self.assertIsNone(val["lida"])
        self.assertNotIn("private",proj("denis"))
        self.world["actors"]["denis"]="lida";self.world["status"]["denis"]="dead"
        self.assertIsNone(proj("denis")["denis"]);self.assertIsNone(proj("denis")["lida"])
        sh.update(frame="archive", sourceChapter="E01")
        self.assertEqual(proj("denis")["denis"],"trainee")
        sh["sourceChapter"]="E10";self.assertIsNone(proj("denis")["denis"])

    def test_private_radio_and_its_ordered_reply_expose_only_bounded_words(self):
        row=self.audio["TEST.L01"];row.update(speechStartMs=12,speechEndMs=88,drySha="private")
        d=self.proj("denis")["cues"][0]
        self.assertEqual((d["speechStartMs"],d["speechEndMs"]),(12,88))
        self.assertNotIn("drySha",d);self.assertEqual(self.proj("vera")["cues"],[])
        dec=self.row["decision"];dec["order"]="denisFirst";dec["denis"]["options"][0]["relay"]={"lineId":"TEST.L01"}
        reply=self.c.options(self.sid,"vera",self.world,{"denis":"a"},lambda p:"opaque")["relay"]
        self.assertEqual((reply["speechStartMs"],reply["speechEndMs"]),(12,88))
        row.update(speechStartMs=120,speechEndMs=-8)
        d=self.proj("denis")["cues"][0];self.assertEqual((d["speechStartMs"],d["speechEndMs"]),(95,95))
        row.update(speechStartMs=False);self.assertNotIn("speechStartMs",self.proj("denis")["cues"][0])
