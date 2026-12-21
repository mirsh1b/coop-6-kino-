"""Both prepared plans arise from a legal R2 decision, never the existing R1 grant."""
import copy
import json
from pathlib import Path
import sys
import unittest

OWN = Path(__file__).resolve().parents[2]
SRC = Path(sys.argv.pop(1)).resolve() if len(sys.argv) > 1 and not sys.argv[1].startswith('-') else OWN
sys.path[:0] = [str(SRC), str(SRC / 'tools' / 'qa')]
from checkpoint_preflight import _prefix
from server.campaign import Campaign
from server.media import MediaAccess

PRE = "E07.S02"
HERE = "E07.S03"
ROLES = ("denis", "vera")


class PublicTimeRoutes(unittest.TestCase):
    def test_existing_decisions_and_seat_capabilities(self):
        c = Campaign.from_disk(SRC)
        local = json.loads((OWN / "art/units/E07.json").read_text())["shots"]
        ids = ("E07.S03.P03", "E07.S03.P04")
        for key in ids:
            self.assertTrue((OWN / local[key]["clip"]).is_file())
            self.assertFalse({"portraits", "card", "insert"} & set(local[key]))
        variants = dict(c.visual)
        variants.update({k: local[k] for k in ids})
        c.visual = variants
        authored = json.loads((SRC / "story/tests/routes/a.json").read_text())
        incoming, _, _ = _prefix(c, authored, PRE)
        for tag, vera, expected, cue in (("R1","V1",(1,2),22), ("R2","V2",(3,4),23)):
            w = copy.deepcopy(incoming)
            answers = {"denis": "D1", "vera": vera}
            for role in ROLES:
                prior = {"vera": vera} if role == "denis" else {}
                self.assertIn(answers[role], {q["id"] for q in c.options(PRE, role, w, prior)["options"]})
            self.assertEqual(c.transition(PRE, w, answers), HERE)
            self.assertIs(w["flags"]["pap.private"], tag == "R1")
            access = MediaAccess(SRC / "assets")
            for role in ROLES:
                access.begin(role, (HERE, tag, role))
            granted = {role: {} for role in ROLES}
            def grant(role, file):
                url = access.issue(role, file)
                granted[role][url] = file
                return url
            for i, role in enumerate(ROLES):
                p = c.project(HERE, role, w, {}, lambda file: grant(role, file))
                self.assertEqual(p["durationMs"], 53000)
                self.assertEqual([x["id"] for x in p["shots"]],
                                 [f"E07.S03.P{expected[i]:02}", f"E07.S03.P{5+i:02}", f"E07.S03.P{7+i:02}"])
                self.assertEqual(granted[role][p["shots"][0]["visual"]["clipUrl"]], f"assets/visual/clips/ce07s03p{expected[i]:02}.json")
                self.assertIn(f"E07.L{cue:03}", {q.get("lineId") for q in p["cues"]})
                self.assertNotIn(f"E07.L{45-cue:03}", {q.get("lineId") for q in p["cues"]})
                first = p["shots"][0]["visual"]
                self.assertNotIn("portraits", first)
                self.assertEqual(first["role"], role)
                other = ROLES[1-i]
                for q in p["cues"]:
                    if q.get("lineId") == f"E07.L{cue:03}":
                        t = q["url"].removeprefix("/media/")
                        self.assertIsNotNone(access.resolve(role, t))
                        self.assertIsNone(access.resolve(other, t))


if __name__ == "__main__":
    unittest.main()
