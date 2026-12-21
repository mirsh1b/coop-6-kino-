"""Production plan assertions; this is not a measured runtime or a viewed shot."""
import csv
import pathlib
import unittest

PROD = pathlib.Path(__file__).resolve().parents[1] / "production"

def rows(name):
    with (PROD / name).open(encoding="utf-8", newline="") as src:
        return list(csv.DictReader(src, delimiter="\t"))

class Plan(unittest.TestCase):
    def test_independent_lists_and_chains(self):
        req = [r["id"] for r in rows("mechanics.tsv")]
        self.assertEqual(req, [*map(str, range(1,11)),"12","Б05","Б07","Б08","Б10","Б13","Б14","Б15"])
        self.assertEqual([r["id"] for r in rows("long-chains.tsv")],["K1","K2","K3","K4","K5"])

    def test_budget_not_double_counted(self):
        episodes=rows("episodes.tsv")
        self.assertEqual([r["id"] for r in episodes],[f"E{i:02}" for i in range(1,11)])
        screen=sum(int(r["screen_target_s"]) for r in episodes)
        decisions=sum(int(r["menu_decisions"]) for r in episodes)
        acts=sum(int(r["action_target_s_with_choices"]) for r in episodes)
        self.assertEqual((screen,decisions,screen+15*decisions,acts),(2400,40,3000,2250))
        self.assertEqual(sum(len(r["action_choice_indices"].split(",")) for r in episodes),30)
        self.assertEqual(sum(int(r["main_guest_target_s"]) for r in episodes),840)

    def test_guest_distribution(self):
        episodes=rows("episodes.tsv")
        guests={guest for r in episodes for guest in r["guests"].split(",") if guest}
        cast=rows("cast.tsv")
        self.assertEqual(guests,{r["id"] for r in cast if r["role"]=="guest"})
        self.assertEqual(len(guests),15)
        self.assertEqual([r["id"] for r in episodes if r["serious_chapter"]=="yes" and not r["guests"]],["E04","E08"])
        self.assertEqual([r["id"] for r in episodes if "g02" in r["guests"].split(",")],["E02","E05","E07","E09","E10"])
        self.assertEqual(len(cast),len({r["id"] for r in cast}))

if __name__=="__main__":
    unittest.main()
