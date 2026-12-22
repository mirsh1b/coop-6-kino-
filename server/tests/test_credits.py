import unittest
from server.campaign import Campaign

from server.rules import apply_effects, initial_world, personal_statistics


class CreditsPrivacy(unittest.TestCase):
    def test_only_approved_public_categories_and_private_counts(self):
        w=initial_world()
        rows=[
            {"id":"A","kind":"rescue","subject":"worker","seat":"both"},
            {"id":"B","kind":"rescue","subject":"worker","seat":"both"},
            {"id":"C","kind":"loss","subject":"worker2","seat":"vera"},
            {"id":"D","kind":"lie","seat":"vera"},
            {"id":"E","kind":"secret.accepted","seat":"vera"},
            {"id":"F","kind":"romance.one","seat":"denis"},
            {"id":"G","kind":"humane","seat":"denis"},
            {"id":"H","kind":"command","seat":"both"},
        ]
        apply_effects(w,{"events":rows},{},5,False)
        d=personal_statistics(w,"denis");v=personal_statistics(w,"vera")
        self.assertEqual(d["total"],{"rescue":1,"loss":1})
        self.assertEqual(d["both"]["rescue"],1)
        self.assertNotIn("lie",d["self"])
        self.assertEqual(v["self"]["lie"],1)
        self.assertNotIn("lie",d["total"])
        for seats in (d,v):
            self.assertNotIn("secret",str(seats));self.assertNotIn("romance",str(seats))
            self.assertEqual(seats["commendations"],{"humane":"denis","command":"both"})

    def test_reassigned_contribution_separate_and_archive_not_counted_twice(self):
        w=initial_world()
        apply_effects(w,{"events":[{"id":"earlier","kind":"cover","seat":"denis"}]},{},3,False)
        apply_effects(w,{"status":{"denis":"dead"}},{},9,True)
        newer={"events":[{"id":"recent","kind":"rescue","subject":"person","seat":"both"}]}
        apply_effects(w,newer,{},10,True);apply_effects(w,newer,{},10,True)
        w["history"]={"old":{"actors":{"denis":"denis"},"answers":{"denis":"1"}},
                      "new":{"actors":{"denis":"timur"},"answers":{"denis":"1"}}}
        val=personal_statistics(w,"denis")
        self.assertEqual(val["afterTransfer"],{"rescue":1})
        self.assertEqual(val["afterTransferDecisions"],1)
        self.assertEqual(personal_statistics(w,"vera")["afterTransfer"],{})


class StagedTitles(unittest.TestCase):
    def setUp(self):
        self.w=initial_world()
        apply_effects(self.w,{"events":[{"id":"H","kind":"humane","seat":"vera"},
                                  {"id":"P","kind":"secret.accepted","seat":"denis"}]},{},3,False)
        self.sh={"id":"E10.S01.P01","visibility":"both","frame":"credits","kind":"stage","atMs":0,"durationMs":999,
                 "insert":{"kind":"credits","page":"personal",
                 "pseudonyms":{"humane":"Первый отклик","balanced":"Мера","command":"Линия"},
                 "lines":["Проверенный факт",{"text":"Чужое поручение","visibility":"denis"},
                          {"text":"Не случалось","when":{"eq":["flag.impossible",True]}}]}}
        self.row={"id":"E10.S01","chapter":"E10","durationMs":999,"shots":[self.sh],"cues":[]}
        self.c=Campaign({"schema":1,"start":"E10.S01","scenes":{"E10.S01":self.row}})
    def card(self,r):
        return self.c.project("E10.S01",r,self.w,{},lambda p:"opaque")["shots"][0]["insert"]
    def test_only_one_earned_nickname_and_visible_lines(self):
        v=self.card("vera");d=self.card("denis")
        self.assertEqual(v["pseudonym"],"Первый отклик")
        self.assertEqual(d["pseudonym"],"Мера")
        self.assertEqual(v["lines"],["Проверенный факт"])
        self.assertEqual(d["lines"],["Проверенный факт","Чужое поручение"])
        self.assertNotIn("pseudonyms",v);self.assertNotIn("when",str(v))
        self.assertNotIn("secret",str(d["statistics"]))
        self.assertEqual(set(v["statistics"]),{"self","both"})
    def test_no_statistics_before_credits_and_each_page_distinct(self):
        for page, required in [("team",{"total","both"}),("merit",{"commendations"}),("after",{"afterTransfer","afterTransferDecisions"})]:
            self.sh["insert"]["page"]=page
            self.assertEqual(set(self.card("denis")["statistics"]),required)
            self.assertNotIn("pseudonym",self.card("denis"))
        self.row["chapter"]="E09"
        self.assertNotIn("statistics",self.card("denis"))
        self.row["chapter"]="E10";self.sh["frame"]="phone"
        self.assertNotIn("statistics",self.card("vera"))


class CorrectionCredit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from pathlib import Path
        import json
        story = Path(__file__).resolve().parents[2] / 'story'
        manifest = json.loads((story/'campaign.json').read_bytes())
        scenes = {sid:scene for ep in manifest['episodes']
                  for sid,scene in json.loads((story/ep).read_bytes())['scenes'].items()}
        cls.campaign = Campaign(dict(manifest, scenes=scenes))

    def account(self, answers):
        w = initial_world()
        self.assertEqual(self.campaign.transition('E04.S02', w, answers), 'E04.S03')
        w['history']['E04.C02'] = {'scene':'E04.S02', 'answers':dict(answers), 'actors':dict(w['actors'])}
        return w

    def test_only_the_player_who_heard_the_correction_earns_it(self):
        import copy
        for d, v, earned in [('D1','V1','both'), ('D1','V2','denis'), ('D2','V1','vera'), ('D2','V2','none')]:
            with self.subTest(d=d, v=v):
                w = self.account({'denis':d,'vera':v}); saved = copy.deepcopy(w)
                self.assertIs(w['flags']['timur.heard'], earned != 'none')
                for seat in ('denis','vera'):
                    shot = next(s for s in self.campaign.scenes['E10.S08']['shots']
                                if s['visibility'] == seat and s['insert']['page'] == 'merit')
                    st = self.campaign._insert(shot['insert'],shot,'E10',seat,w)['statistics']
                    self.assertEqual(st['commendations']['humane'], earned)
                    own = personal_statistics(w,seat)
                    self.assertEqual(own['self'].get('humane',0), int(earned == seat))
                    self.assertEqual(own['both'].get('humane',0), int(earned == 'both'))
                self.assertEqual(w, saved)  # Reading verified history does not rewrite it.

    def test_incomplete_or_unrecognized_saved_ballot_does_not_assign_a_winner(self):
        for ballot in ({}, {'denis':'D1'}, {'denis':'D1','vera':'other'}):
            w = self.account({'denis':'D1','vera':'V2'})
            w['history']['E04.C02']['answers'] = ballot
            self.assertEqual(personal_statistics(w,'vera')['commendations']['humane'],'both')
