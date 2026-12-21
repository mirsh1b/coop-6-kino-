"""Campaign cut is a persisted creation-time choice, common to both seats."""
import json
import tempfile
import unittest
from pathlib import Path

from server.campaign import Campaign
from server.game import Game
from server.store import SaveStore

ROOT = Path(__file__).resolve().parents[2]


class CampaignCut(unittest.TestCase):
    def play_and_restore(self, start_extended):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            data = json.loads((ROOT / "shared/example.json").read_bytes())
            film = Campaign(data)
            now = [1000]

            def open_host(extended):
                return Game(film, SaveStore(directory), directory, lambda: now[0],
                            lambda: now[0], extended_cut=extended)

            host = open_host(start_extended)
            def verify_marker(extended):
                self.assertIs(host.s["world"]["flags"].get("edition.standard50"), None if extended else True)

            verify_marker(start_extended)
            seats = {}
            for role in ("denis", "vera"):
                seats[role] = host.join({"protocol": 1, "role": role, "nick": role})[0]
                host.action(seats[role], {"type": "ready", "value": True})
            before_id = host.s["campaignId"]
            # Starting with the opposite CLI mode cannot change this old session.
            host = open_host(not start_extended)
            verify_marker(start_extended)
            self.assertEqual(host.s["campaignId"], before_id)
            for role, token in seats.items():
                state = host.state(token)
                self.assertEqual((state["self"]["role"], state["self"]["character"]), (role, role))
                self.assertNotIn("edition.standard50", json.dumps(state))
                host.action(token, {"type": "loaded", "rev": state["sceneRev"]})
            for _ in range(3):
                now[0] += 1000
                for token in seats.values():
                    host.state(token)
            for token in seats.values():
                host.action(token, {"type": "choice", "key": "TEST.C01", "option": "a",
                                    "rev": state["sceneRev"]})
            for token in seats.values():
                host.action(token, {"type": "loaded", "rev": host.s["sceneRev"]})
            now[0] += 1000
            for token in seats.values():
                self.assertEqual(host.state(token)["phase"], "finished")
            host.action(seats["denis"], {"type": "new_campaign"})
            self.assertEqual(before_id, host.s["campaignId"])
            verify_marker(start_extended)
            host.action(seats["vera"], {"type": "new_campaign"})
            self.assertNotEqual(before_id, host.s["campaignId"])
            verify_marker(not start_extended)
            self.assertEqual(host.s["world"]["history"], {})
            for role, token in seats.items():
                state = host.state(token)
                self.assertEqual((state["self"]["role"], state["phase"]), (role, "lobby"))

    def test_new_standard_campaign_keeps_standard_through_extended_host_restore(self):
        self.play_and_restore(False)

    def test_legacy_or_extended_campaign_keeps_unmarked_state_through_standard_restore(self):
        self.play_and_restore(True)


if __name__ == "__main__":
    unittest.main()
