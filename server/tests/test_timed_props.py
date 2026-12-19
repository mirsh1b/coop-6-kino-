"""Nonverbal current-role bed change and safe portrait/phone framing metadata."""
import json
from pathlib import Path
import tempfile
import unittest
from server.campaign import Campaign
from server.media import MediaAccess
from server.rules import initial_world, StoryError
ROOT=Path(__file__).resolve().parents[2]

class TimedProps(unittest.TestCase):
    def setUp(self):
        story=json.loads((ROOT/'shared/example.json').read_text());self.sid=story['start'];self.row=story['scenes'][self.sid]
        self.row.update(durationMs=45000,take={"id":"TEST.T","offsetMs":90000,"totalMs":135000})
        self.row["shots"][0].update(frame="phone",insert={"kind":"phone","visibility":"denis","lines":["fixture"],"safeZone":[.04,.17,.22,.38]})
        self.cues=[
            {"id":"A","fxId":"FX.BASE","visibility":"both","atMs":0,"holdBed":True,"loop":True},
            {"id":"B","fxId":"FX.SW","visibility":"denis","atMs":11700,"durationMs":33300,"holdBed":True,"loop":True,"bedSwitch":True,"fadeMs":500},
        ]
        self.row["cues"]=self.cues
        self.c=Campaign(story,foley={k:{"url":f"/assets/audio/{k}.ogg","durationMs":135000,"bus":"ambience","loop":True}
                                       for k in ("FX.BASE","FX.SW")})
        self.w=initial_world();self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.m=MediaAccess(Path(self.tmp.name))
    def view(self,r):
        self.m.begin(r,self.sid)
        return self.c.project(self.sid,r,self.w,{},lambda p:self.m.issue(r,p))
    def test_only_one_current_seat_gets_the_selected_switch_and_original_bed(self):
        a,b=self.view("denis"),self.view("vera")
        sw=a["cues"][1]
        self.assertEqual((sw["atMs"],sw["durationMs"],sw["fadeMs"],sw["bedSwitch"]),(11700,33300,500,True))
        self.assertTrue(a["cues"][0]["holdBed"]);self.assertNotIn("bedSwitch",a["cues"][0])
        self.assertEqual([x["fxId"] for x in b["cues"]],["FX.BASE"])
        self.assertNotIn(sw["url"],json.dumps(b))
        self.assertNotIn(sw["url"][7:],self.m.by_seat["vera"][2])
    def test_no_switch_on_a_speech_line_or_outside_a_take(self):
        self.c.foley["FX.SW"]["bus"]="radio"
        self.assertNotIn("bedSwitch",self.view("denis")["cues"][1])
        self.c.foley["FX.SW"]["bus"]="ambience";del self.row["take"]
        self.assertNotIn("bedSwitch",self.view("denis")["cues"][1])
    def test_incomplete_or_impossible_switch_is_content_error_for_this_seat_only(self):
        self.cues[1]["fadeMs"]=34000
        with self.assertRaises(StoryError):self.view("denis")
        self.assertEqual(len(self.view("vera")["cues"]),1)
        self.cues[1]["fadeMs"]=500;self.cues[0]["visibility"]="vera"
        with self.assertRaises(StoryError):self.view("denis")
    def test_phone_crop_is_numeric_in_bounds_and_never_escapes_its_role(self):
        shot=self.row["shots"][0];insert=shot["insert"]
        self.assertEqual(self.view("denis")["shots"][0]["insert"]["safeZone"],[.04,.17,.22,.38])
        self.assertNotIn("safeZone",json.dumps(self.view("vera")))
        for invalid in ([True,0,.2,.3],[0,0,.2],[.98,0,.1,.3],[0,.8,.2,.3],[0,0,0,1]):
            insert["safeZone"]=invalid
            self.assertNotIn("safeZone",self.view("denis")["shots"][0]["insert"])
        insert["safeZone"]=[0,0,.3,.2];shot["frame"]="cinema"
        self.assertNotIn("safeZone",self.view("denis")["shots"][0]["insert"])
