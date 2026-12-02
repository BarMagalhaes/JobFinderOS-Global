import unittest

from jfgraph.config import Filters
from jfgraph.gates import classify_location
from jfgraph.global_eligibility import brazil_location, contract_hint


class GlobalEligibilityTests(unittest.TestCase):
    def test_locations(self):
        for loc, expected in [
            ("Remote - Worldwide", "clean"), ("Remote - Brazil", "clean"),
            ("Remote - LATAM", "clean"), ("Remote - US", "drop"),
            ("Remote (EMEA)", "drop"), ("Remote", "hub_flag"),
            ("", "hub_flag"), ("Remote - Brazil excluding Brazil", "drop"),
            ("Hybrid - Brazil", "drop"), ("Remote - US or Brazil", "hub_flag"),
        ]:
            with self.subTest(loc=loc):
                self.assertEqual(brazil_location(loc)[0], expected)

    def test_description_overrides_location(self):
        self.assertEqual(brazil_location("Remote - Worldwide", "Must be based in the United States.")[0], "drop")
        self.assertEqual(brazil_location("Remote - Worldwide", "Except Brazil.")[0], "drop")

    def test_opt_in_and_legacy(self):
        self.assertEqual(classify_location("Remote - US", 2, Filters.from_dict({"brazil_remote": True}))[0], "drop")
        self.assertEqual(classify_location("Remote - US", 2, Filters())[0], "clean")

    def test_contract_not_confirmation(self):
        self.assertIn("verify", contract_hint("Independent contractor"))
        self.assertEqual(contract_hint(""), "contract type unverified")


if __name__ == "__main__":
    unittest.main()
