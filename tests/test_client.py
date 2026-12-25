import pathlib
import unittest

from costar_sdk import (
    CoStarClient,
    FixtureTransport,
    PropertyListPage,
    Response,
    TTLCache,
)
from costar_sdk.criteria import property_criteria, sale_comp_criteria


ROOT = pathlib.Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "data" / "fixtures" / "api"


class ClientFixtureTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.transport = FixtureTransport.from_directory(FIXTURES, capture_id="v1v2")
        cls.client = CoStarClient(cls.transport)
        cls.criteria = property_criteria()

    def test_search_properties_returns_typed_page(self):
        page = self.client.search_properties(self.criteria, page_size=100)
        self.assertIsInstance(page, PropertyListPage)
        self.assertEqual(len(page.properties), 2)
        self.assertEqual(len(page.pins), 2)
        self.assertEqual(page.properties[0].property_id, 0)
        self.assertEqual(page.properties[0].address, "<string>")
        self.assertEqual(page.page.page_size, 100)
        self.assertEqual(page.page.page_number, 1)
        self.assertTrue(page.properties[0].provenance)
        self.assertIn("address", page.properties[0].provenance.fields)
        self.assertEqual(page.properties[0].provenance.fields["address"].endpoint,
                         "POST /home/api/v1/search/properties/list")

    def test_count_and_by_ids(self):
        count = self.client.count_properties(self.criteria)
        self.assertEqual(count.property_count, 0)
        self.assertIn("PropertyCount", count.raw)
        batch = self.client.get_properties_by_ids([10105615, 585229])
        self.assertEqual(len(batch.properties), 2)
        self.assertTrue(batch.result_id is None or isinstance(batch.result_id, str))

    def test_property_ownership(self):
        snap = self.client.get_property_ownership(10105615)
        self.assertEqual(snap.property_id, 10105615)
        self.assertIn("trueOwner", snap.owners)
        self.assertIn("recordedOwner", snap.contacts)

    def test_financing_sales_construction(self):
        fin = self.client.get_property_financing(585229)
        self.assertIn("activeLoans", fin.overview)
        self.assertIn("loans", fin.history)
        self.assertIn("numOfActive", fin.multi_loan)
        sales = self.client.get_property_sales(10105615)
        self.assertIn("hasForSale", sales.sale)
        self.assertIn("items", sales.prior_sales)
        self.assertIn("header", sales.nearby_comparables)
        con = self.client.get_property_construction(13812202)
        self.assertIn("constructionStatus", con.header)
        self.assertIn("building", con.building)
        self.assertIn("summaryItems", con.unit_mix)
        self.assertIn("grossArea", con.land)

    def test_changes_market_context_and_aggregates(self):
        changes = self.client.get_property_changes(10105615, page_size=20)
        self.assertIn("changes", changes.__dict__)
        self.assertGreaterEqual(changes.total_count, 0)
        market = self.client.get_property_market_context(10105615)
        self.assertIn("vacancyRate", market.market_conditions)
        self.assertIn("items", market.demographics)
        self.assertIn("items", market.traffic)
        self.assertIn("airports", market.transit)
        self.assertIn("assessedTotalValue", market.assessment)

        owners = self.client.search_property_owners(self.criteria)
        self.assertEqual(owners.property_owners_count, 0)
        self.assertEqual(len(owners.owners), 2)
        self.assertEqual(len(owners.owner_data), 2)

        sale_criteria = sale_comp_criteria(sold_since="2024-12-25T15:00:00.000Z")
        sale = self.client.search_sale_comps(sale_criteria)
        self.assertEqual(len(sale.placards), 2)
        self.assertEqual(len(sale.pins), 2)
        self.assertIn("EntityCount", sale.counts or {})
        sale_list = self.client.get_sale_comps_by_key_ids([100655841, 100655851])
        self.assertEqual(len(sale_list.sale_comps), 2)
        companies = self.client.search_sale_comp_companies(sale_criteria)
        self.assertEqual(len(companies.companies), 2)
        self.assertEqual(len(companies.company_pins), 2)
        geo = self.client.get_geo_hierarchy()
        self.assertTrue(geo.continents)
        self.assertTrue(geo.countries)
        self.assertTrue(geo.subcontinents)

    def test_observed_list_defaults_and_by_ids_preferences(self):
        transport = FixtureTransport.from_directory(FIXTURES)
        client = CoStarClient(transport)
        client.search_properties(self.criteria, include_count=False)
        body = transport.calls[0].body
        self.assertIn("preferences", body)
        self.assertIn("alerts", body)
        self.assertEqual(body["preferences"]["CurrencyCode"], "USD")
        client.get_properties_by_ids([1])
        by_ids_body = transport.calls[1].body
        self.assertIn("preferences", by_ids_body)

    def test_cache_prevents_duplicate_transport_call(self):
        transport = FixtureTransport.from_directory(FIXTURES)
        cache = TTLCache(ttl_seconds=3600)
        client = CoStarClient(transport, cache=cache)
        first = client.count_properties(self.criteria)
        second = client.count_properties(self.criteria)
        self.assertEqual(first.property_count, second.property_count)
        self.assertEqual(len(transport.calls), 1)
        self.assertEqual(cache.hits, 1)


class EmptyDetailTransport:
    def __init__(self):
        self.calls = []
    def request(self, req):
        self.calls.append(req.endpoint())
        return Response(status=204, data=None, request=req)


class EmptyResponseTest(unittest.TestCase):
    def test_204_detail_sections_are_valid_empty_objects(self):
        transport = EmptyDetailTransport()
        client = CoStarClient(transport)
        snap = client.get_property_financing(101)
        self.assertEqual(snap.overview, {})
        self.assertEqual(snap.history, {})
        self.assertEqual(snap.multi_loan, {})
        self.assertEqual(len(transport.calls), 3)


if __name__ == "__main__":
    unittest.main()
