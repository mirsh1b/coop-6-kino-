import unittest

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
