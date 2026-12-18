import unittest

from server.rules import apply_effects, initial_world, matches, personal_statistics, StoryError


class Consequences(unittest.TestCase):
    def setUp(self):
        self.w = initial_world()
        self.a = {"denis": "D1", "vera": "V1"}

    def put(self, fx, episode=1, eligible=False):
        apply_effects(self.w, fx, self.a, episode, eligible)

    def test_composable_predicates_no_string_evaluation(self):
        self.put({"set": {"phrase": {"ref": "answer.denis"}, "held": True}})
        rule = {"all": [{"eq": ["flag.phrase", "D1"]}, {"any": [{"eq": ["answer.vera", "V1"]},
                 {"eq": ["flag.absent", False]}]}, {"not": {"eq": ["flag.held", 1]}}]}
        self.assertTrue(matches(rule, self.w, self.a))
        with self.assertRaises(StoryError):
            matches({"eval": "no"}, self.w, self.a)

    def test_independent_character_knowledge_replacement_and_no_revival(self):
        self.put({"know": {"vera": {"private_code": "Q"}, "denis": {"own": True}}})
        self.put({"status": {"timur": "dead", "asya": "wounded", "vera": "dead"}}, 9, True)
        self.assertEqual(self.w["actors"]["vera"], "lida")
        self.assertEqual(self.w["knowledge"]["lida"], {})
        self.assertEqual(self.w["knowledge"]["vera"]["private_code"], "Q")
        with self.assertRaises(StoryError):
            self.put({"status": {"vera": "healthy"}}, 10, True)

    def test_guards(self):
        for ch, eligible in [(8, True), (9, False)]:
            with self.assertRaises(StoryError):
                self.put({"status": {"denis": "dead"}}, ch, eligible)
        with self.assertRaises(StoryError):
            self.put({"assign": {"vera": "lida"}}, 9, True)
        with self.assertRaises(StoryError):
            self.put({"status": {"denis": "dead", "vera": "dead"}}, 10, True)

    def test_attribution_dedup_neutral_vs_self_and_shared(self):
        fx = {"events": [{"id": "T.01", "kind": "rescue", "seat": "both"},
                         {"id": "T.02", "kind": "rescue", "seat": "denis"},
                         {"id": "T.03", "kind": "loss", "seat": "none"}]}
        self.put(fx)
        self.put(fx)
        d = personal_statistics(self.w, "denis")
        self.assertEqual(d["total"], {"rescue": 2, "loss": 1})
        self.assertEqual(d["self"]["rescue"], 1)
        self.assertEqual(d["both"]["rescue"], 1)
        self.assertNotIn("loss", d["self"])
