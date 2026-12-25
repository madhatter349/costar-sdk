import json
import pathlib
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "data" / "evidence"


def load(name):
    return json.loads((EVIDENCE / name).read_text())


class LinuxRecoveryContractTest(unittest.TestCase):
    def test_contract_is_offline_and_home_ip_only(self):
        contract = load("linux_recovery_contract.json")
        self.assertEqual(contract["home_ip"], "24.44.21.56")
        self.assertFalse(contract["session"]["cookie_transplant"])
        self.assertFalse(contract["session"]["login_in_mcp"])
        self.assertEqual(contract["data_plane"]["legacy_bff2_requests_mac_159"], 0)
        self.assertFalse(contract["browser_recommendation"]["webdriver"])

    def test_required_headers_were_present_on_every_new_count_and_list_call(self):
        inventory = {e["endpoint"]: e for e in load("endpoint_inventory_v2.json")}
        for path, count in (
            ("POST https://product.costar.com/home/api/v1/search/properties/count", 6),
            ("POST https://product.costar.com/home/api/v1/search/properties/list", 5),
        ):
            entry = inventory[path]
            self.assertEqual(entry["requests"], count)
            for header in ("csappfeaturescontrol", "csformattingprefs", "csbuild", "referer"):
                self.assertEqual(entry["request_header_presence"][header]["count"], count)

    def test_recovery_request_fixture_matches_observed_criteria_shape(self):
        contract = load("linux_recovery_contract.json")
        criteria = contract["request_fixture"]["criteria"]
        self.assertEqual(criteria["Property"]["PropertyTypes"], [11])
        self.assertEqual(criteria["Geography"]["Filter"]["FilterType"], 142)
        self.assertIn("BoundingBox", criteria)
        examples = load("request_examples_v2.json")["examples"]
        self.assertTrue(any(
            ex["path"] == "/home/api/v1/search/properties/count"
            and ex["request"].get("criteria", {}).get("Property", {}).get("PropertyTypes") == [11]
            for ex in examples
        ))


if __name__ == "__main__":
    unittest.main()
