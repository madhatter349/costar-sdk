import json
import pathlib
import unittest

from costar_sdk import CapabilityRegistry, REGISTRY_PATH


class CapabilityRegistryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.registry = CapabilityRegistry()
        cls.raw = json.loads(REGISTRY_PATH.read_text())

    def test_every_captured_definition_is_classified_once(self):
        self.assertEqual(len(self.registry), 592)
        self.assertEqual(self.raw["source"]["surface_definition_count"], 592)
        self.assertEqual(self.registry.verify(), [])
        ids = [e["id"] for e in self.registry.entries()]
        self.assertEqual(len(ids), len(set(ids)))
        counts = self.registry.counts()["classification"]
        self.assertEqual(sum(counts.values()), 592)
        self.assertEqual(counts, {
            "observed_verified": 77,
            "available_through_normal_application": 489,
            "declared_unverified": 16,
            "restricted_or_unsupported": 10,
        })

    def test_verified_entries_match_observed_surface(self):
        verified = self.registry.by_classification("observed_verified")
        self.assertEqual(len(verified), 77)
        self.assertTrue(all(e["observed_in_capture"] for e in verified))
        self.assertEqual(len(self.registry.by_classification("available_through_normal_application")), 489)
        for e in self.registry.entries():
            if e["observed_in_capture"]:
                self.assertEqual(e["classification"], "observed_verified")
            else:
                self.assertNotEqual(e["classification"], "observed_verified")

    def test_known_capability_queries_work(self):
        self.assertTrue(self.registry.is_observed("POST", "/search/properties/list"))
        self.assertFalse(self.registry.is_observed("POST", "/saved-searches/update"))
        saved = self.registry.by_category("saved-searches")
        self.assertEqual(len(saved), 31)
        self.assertTrue(all(e["classification"] == "available_through_normal_application" for e in saved))
        self.assertEqual(len(self.registry.by_category("analytics")), 26)
        self.assertEqual(len(self.registry.by_category("exports")), 17)
        self.assertEqual(len(self.registry.by_category("cmbs")), 14)
        self.assertEqual(len(self.registry.by_category("funds")), 7)
        self.assertIn("property", " ".join(e["feature"].lower() for e in self.registry.search("properties")))

    def test_restricted_and_legacy_are_explicit(self):
        restricted = self.registry.by_classification("restricted_or_unsupported")
        self.assertEqual(len(restricted), 10)
        self.assertTrue(all(e["category"] in {"admin", "gateway", "public-record-uk"} for e in restricted))
        legacy = self.raw["other_planes"]
        self.assertEqual(len(legacy), 3)
        self.assertTrue(all(e["plane"] == "legacy_bff2" for e in legacy))
        self.assertTrue(all(e["classification"] == "restricted_or_unsupported" for e in legacy))


if __name__ == "__main__":
    unittest.main()
