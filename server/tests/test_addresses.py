import unittest
from unittest.mock import patch

from server.addresses import discover_links, ranked_links


class AdapterSelection(unittest.TestCase):
    def test_exact_name_beats_guess_and_deduplicates(self):
        rows = ranked_links([("Ethernet", "192.168.0.45"), ("", "26.0.0.2"),
                             ("RADMIN VPN", "26.0.0.3"), ("", "26.0.0.3")], 3852)
        self.assertEqual(len(rows), 3)
        self.assertEqual([r["preferred"] for r in rows], [True, False, False])
        self.assertEqual(rows[0], {"preferred": True, "label": "Radmin VPN",
                                   "url": "http://26.0.0.3:3852/"})

    def test_loopback_multicast_public_and_invalid_excluded(self):
        values = ["127.0.0.1", "::1", "169.254.0.32", "0.0.0.0", "224.1.1.1",
                  "203.0.113.1", "fe80::7", "not-an-address", "255.255.255.255"]
        self.assertEqual(ranked_links([("", v) for v in values], 3852), [])

    def test_local_addresses_are_fallback_not_claimed_as_radmin(self):
        self.assertEqual(ranked_links([("Wi-Fi", "10.0.2.10")], 4001)[0]["label"], "Локальная сеть")
        with self.assertRaises(ValueError):
            ranked_links([], 65536)


    def test_windows_named_adapter_does_not_require_dns(self):
        with patch("server.addresses.os.name","nt"), \
                patch("server.addresses._windows_records",return_value=[("Radmin VPN","26.10.0.4")]), \
                patch("server.addresses.socket.getaddrinfo",side_effect=AssertionError("DNS was queried")):
            self.assertEqual(discover_links(3852)[0]["url"],"http://26.10.0.4:3852/")
