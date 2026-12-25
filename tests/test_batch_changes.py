import base64
import io
import pathlib
import unittest
import zipfile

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


class ExportTransport:
    def __init__(self): self.calls=[]
    def request(self, request):
        self.calls.append(request)
        return Response(status=200, data=None, text=base64.b64encode(b"PK\x03\x04demo").decode(), request=request)


class BatchAndChangesTest(unittest.TestCase):
    def test_parse_xlsx_reads_shared_strings(self):
        from costar_sdk import parse_xlsx
        shared = b'<?xml version="1.0"?><sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><si><t>PropertyID</t></si><si><t>Owner Name</t></si><si><t>A</t></si></sst>'
        sheet = b'<?xml version="1.0"?><worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData><row r="1"><c r="A1" t="s"><v>0</v></c><c r="B1" t="s"><v>1</v></c></row><row r="2"><c r="A2"><v>123</v></c><c r="B2" t="s"><v>2</v></c></row></sheetData></worksheet>'
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as z:
            z.writestr("xl/sharedStrings.xml", shared)
            z.writestr("xl/worksheets/sheet1.xml", sheet)
        headers, rows = parse_xlsx(buf.getvalue())
        self.assertEqual(headers, ["PropertyID", "Owner Name"])
        self.assertEqual(rows[0]["PropertyID"], "123")
        self.assertEqual(rows[0]["Owner Name"], "A")

    def test_export_request_is_binary_and_decodes_xlsx(self):
        t = ExportTransport(); c = CoStarClient(t)
        r = c.export_properties([1, 2], ["2", "40"])
        self.assertEqual(r.content, b"PK\x03\x04demo")
        self.assertEqual(r.status, 200)
        self.assertTrue(t.calls[0].binary)
        self.assertEqual(t.calls[0].body["entityIds"], [1, 2])
        self.assertEqual(t.calls[0].body["fieldIds"], ["2", "40"])
        with self.assertRaises(Exception):
            c.export_properties(list(range(501)), ["2"])

    def test_new_construction_fields_are_canonical(self):
        from costar_sdk import normalize_property
        p = normalize_property({
            "PropertyId": 1, "ConstructionStatus": "Under Construction",
            "ConstructionBeginDate": "Jan 2025", "MonthBuilt": "Mar",
            "YearBuilt": 2027, "Units": "120", "DeveloperName": "Dev Co",
            "PropertyManager": "PM Co", "OriginationAmount": "$10,000,000",
            "Originator": "Bank", "SalesContact": "Agent", "DaysOnMarket": "12",
        })
        self.assertEqual(p.construction_status, "Under Construction")
        self.assertEqual(p.construction_begin_date, "Jan 2025")
        self.assertEqual((p.month_built, p.year_built), ("Mar", 2027))
        self.assertEqual(p.developer_name, "Dev Co")
        self.assertEqual(p.originator, "Bank")
        self.assertEqual(p.days_on_market, 12)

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

    def test_units_range_criteria_shape(self):
        c = property_criteria(min_units=25, max_units=49)
        self.assertEqual(
            c["Property"]["Building"]["Multifamily"]["TotalUnits"],
            {"Minimum": 25, "Maximum": 49},
        )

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

    def test_bulk_property_sale_comps_contract(self):
        payload = {"resultId": "r", "status": "OK", "saleCompKeyIds": [7],
                   "saleComps": [{"BuildingAddress": "1 Main", "SalePrice": "$1"}],
                   "saleCompCount": 1}
        t = FixtureTransport({("POST", "/home/api/v1/search/properties/sale-comps/by-ids"): payload})
        c = CoStarClient(t)
        page = c.search_property_sale_comps([1, 2], from_date="2025-12-25", page_size=100)
        self.assertEqual(page.sale_comp_count, 1)
        self.assertEqual(page.sale_comps[0]["SalePrice"], "$1")
        self.assertEqual(t.calls[0].body["propertyIds"], [1, 2])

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
