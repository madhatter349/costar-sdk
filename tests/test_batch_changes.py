import pathlib
import unittest

from costar_sdk import (
    BATCH_MAX_SUBREQUESTS,
    BY_IDS_MAX,
    CoStarClient,
    FixtureTransport,
    PROPERTY_PAGE_SIZE_MAX,
    Request,
    Response,
)
from costar_sdk.criteria import bounding_box, property_criteria


ROOT = pathlib.Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "data" / "fixtures" / "api"


class BatchTransport:
    def __init__(self):
        self.calls = []

    def request(self, request):
        self.calls.append(request)
        if request.path != "/home/api/v1/__batch__":
            raise AssertionError(request.path)
        return Response(
            status=207,
            data=[
                {"id": "2", "kind": "response", "json": {"body": {"second": True}}},
                {"id": "1", "kind": "response", "json": {"body": {"first": True}}},
            ],
            request=request,
        )


class BatchAndChangesTest(unittest.TestCase):
    def test_units_and_year_criteria_shape(self):
        c = property_criteria(
            bbox=bounding_box((71.428864, -179.625856), (18.9249, -66.940119)),
            min_units=25, year_built_min=2016, year_built_max=2032,
        )
        b = c["Property"]["Building"]
        self.assertEqual(b["Multifamily"], {"TotalUnits": {"Minimum": 25}})
        self.assertEqual(b["YearBuilt"], {"Minimum": "2016", "Maximum": "2032"})
        self.assertNotIn("Condos", b["Multifamily"])
        self.assertEqual(c["ListingType"], 0)

    def test_batch_maps_shuffled_ids_to_request_order(self):
        transport = BatchTransport()
        client = CoStarClient(transport)
        result = client.batch([
            Request("GET", "/home/api/v1/properties/1/owners"),
            Request("POST", "/home/api/v1/properties/contacts", {"propertyId": 1}),
        ])
        self.assertEqual(result.status, 207)
        self.assertEqual(result.items, ({"first": True}, {"second": True}))
        body = transport.calls[0].body
        self.assertEqual(body[0]["kind"], "request")
        self.assertEqual(body[0]["json"]["method"], "GET")
        self.assertEqual(body[1]["json"]["body"], {"propertyId": 1})
        self.assertEqual(len(body), 2)

    def test_batch_limit(self):
        client = CoStarClient(BatchTransport())
        with self.assertRaises(Exception):
            client.batch([Request("GET", "/home/api/v1/x")] * (BATCH_MAX_SUBREQUESTS + 1))

    def test_bulk_changes_response_contract(self):
        payload = {
            "status": "OK",
            "changesKeys": ["11_2", "12_4"],
            "changesData": [{"PropertyId": 11, "ChangeType": "Sale Status Change"}],
            "propertyIds": [11, 12],
            "PropertyCount": 2,
            "SpaceCount": 1,
            "searchResult": {"Pins": [{"i": 11, "c": [-74, 40], "a": 1, "cc": "USA", "pl": 0, "pt": 11, "ad": 1}]},
            "resultId": "r1",
        }
        transport = FixtureTransport({("POST", "/home/api/v1/search/changes/list"): payload})
        client = CoStarClient(transport)
        page = client.search_property_changes(
            property_criteria(), from_date="2026-12-18", page_size=100,
        )
        self.assertEqual(page.status, "OK")
        self.assertEqual(page.change_keys, ("11_2", "12_4"))
        self.assertEqual(page.changes[0]["PropertyId"], 11)
        self.assertEqual(page.property_count, 2)
        self.assertEqual(page.space_count, 1)
        self.assertEqual(page.property_ids, (11, 12))
        self.assertEqual(len(page.pins), 1)
        body = transport.calls[0].body
        self.assertEqual(body["request"]["fromDate"], "2026-12-18")
        self.assertEqual(body["request"]["changeType"], 0)

    def test_verified_list_and_by_ids_limits(self):
        transport = FixtureTransport.from_directory(FIXTURES)
        client = CoStarClient(transport)
        page = client.search_properties(property_criteria(), page_size=PROPERTY_PAGE_SIZE_MAX,
                                        include_count=False)
        self.assertEqual(page.page.page_size, 2000)
        self.assertTrue(page.page.exhaustive)
        with self.assertRaises(ValueError):
            client.search_properties(property_criteria(), page_size=2001, include_count=False)
        client.get_properties_by_ids(list(range(BY_IDS_MAX)))
        self.assertEqual(len(transport.calls[-1].body["ids"]), 2000)
        with self.assertRaises(Exception):
            client.get_properties_by_ids(list(range(BY_IDS_MAX + 1)))


if __name__ == "__main__":
    unittest.main()
