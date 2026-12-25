#!/usr/bin/env python3
"""Build one sanitized input/output example per proposed MCP tool."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
F = ROOT / "data" / "fixtures" / "api"


def fixture(name):
    return json.loads((F / f"{name}.json").read_text())


def main():
    props = fixture("search_properties_list")
    count = fixture("search_properties_count")
    by_ids = fixture("search_properties_list_by_ids")
    owners = fixture("property_owners")
    contacts = fixture("property_contacts")
    sale = fixture("property_sale")
    prior = fixture("sale_comps_prior_sales")
    nearby = fixture("sale_comps_nearby_comparables")
    header = fixture("property_header")
    building = fixture("property_building")
    unit_mix = fixture("property_unit_mix")
    land = fixture("property_land")
    changes = fixture("property_changes")
    owner_search = fixture("search_property_owners")
    sale_search = fixture("search_sale_comps_placards")
    sale_counts = fixture("search_sale_comps_counts")
    sale_list = fixture("search_sale_comps_list_by_key_ids")
    companies = fixture("search_sale_comps_companies")
    market = fixture("property_market_conditions")
    demographics = fixture("property_demographics")
    traffic = fixture("property_traffic")
    transit = fixture("property_transit")
    assessment = fixture("property_assessment")
    overview = fixture("loans_property_overview")
    cmbs = fixture("cmbs_property_history")
    multi = fixture("cmbs_property_multi_loan")
    geo_c = fixture("geo_continents")
    geo_ct = fixture("geo_countries")
    geo_s = fixture("geo_subcontinents")

    common_criteria = {
        "BoundingBox": {
            "UpperLeft": {"Latitude": 40.758161, "Longitude": -74.0082262},
            "LowerRight": {"Latitude": 40.743452, "Longitude": -73.9840799},
        },
        "Property": {"PropertyTypes": [11]},
        "ListingType": 0,
    }
    sale_criteria = {
        "BoundingBox": common_criteria["BoundingBox"],
        "Sale": {"SaleComp": {"ReturnPortfoliosAsIndividuals": True, "ExcludeNonArmsLength": True,
                             "SaleStatuses": [5, 4, 3, 2], "SoldDate": {"Minimum": "2024-12-25T15:00:00.000Z"}}},
        "ListingType": 0,
    }

    examples = [
        {
            "tool": "costar_search_properties",
            "input": {"criteria": common_criteria, "page_size": 100, "page_number": 1,
                      "include_count": True, "include_pins": True},
            "output": {
                "properties": props["properties"], "pins": props["searchResult"]["Pins"],
                "count": count, "result_id": props["resultId"],
                "pagination": {"page_size": 100, "page_number": 1, "returned": 2,
                               "pins_returned": 2, "pins_capped": False, "exhaustive": True},
                "warnings": [],
            },
        },
        {
            "tool": "costar_get_properties_by_ids",
            "input": {"ids": [10105615, 585229]},
            "output": {"properties": by_ids["properties"], "result_id": by_ids["resultId"]},
        },
        {
            "tool": "costar_get_property_ownership",
            "input": {"property_id": 10105615},
            "output": {"property_id": 10105615, "owners": owners, "contacts": contacts},
        },
        {
            "tool": "costar_get_property_financing",
            "input": {"property_id": 585229},
            "output": {"property_id": 585229, "overview": overview, "cmbs_history": cmbs,
                       "multi_loan": multi},
        },
        {
            "tool": "costar_get_property_sales",
            "input": {"property_id": 10105615, "include_prior_sales": True,
                      "include_nearby_comparables": True},
            "output": {"property_id": 10105615, "sale": sale, "prior_sales": prior,
                       "nearby_comparables": nearby},
        },
        {
            "tool": "costar_get_property_construction",
            "input": {"property_id": 13812202},
            "output": {"property_id": 13812202, "header": header, "building": building,
                       "unit_mix": unit_mix, "land": land},
        },
        {
            "tool": "costar_get_property_changes",
            "input": {"property_id": 10105615, "page_size": 20, "page_number": 1},
            "output": {"status": changes["status"], "changes": changes["changes"],
                       "total_count": changes["totalCount"], "change_keys": changes["changeKeys"]},
        },
        {
            "tool": "costar_search_property_owners",
            "input": {"criteria": common_criteria, "page_size": 100, "page_number": 1,
                      "owner_super_type": 0, "sort_field": "NumUnits", "sort_order": 1,
                      "product_mode": 11},
            "output": {
                "property_owners_count": owner_search["propertyOwnersCount"],
                "property_count": owner_search["propertyCount"],
                "max_property_owner_page_count": owner_search["maxPropertyOwnerPageCount"],
                "formatted_property_owners": owner_search["formattedPropertyOwners"],
                "property_owner_data": owner_search["propertyOwnerData"],
                "result_id": owner_search["resultId"],
                "status": owner_search["status"],
                "is_mf_owner_included": owner_search["isMFOwnerIncluded"],
                "location_ids": owner_search["locationIds"],
            },
        },
        {
            "tool": "costar_search_sale_comps",
            "input": {"criteria": sale_criteria, "page_size": 100, "page_number": 1,
                      "include_counts": True},
            "output": {"placards": sale_search["placards"],
                       "pins": sale_search["searchResult"]["Pins"],
                       "counts": sale_counts, "search_result": sale_search["searchResult"],
                       "pagination": {"page_size": 100, "page_number": 1, "returned": 2,
                                      "pins_returned": 2, "pins_capped": False}},
        },
        {
            "tool": "costar_get_sale_comps_by_key_ids",
            "input": {"ids": [100655841, 100655851]},
            "output": {"sale_comps": sale_list["saleComps"], "result_id": sale_list["resultId"]},
        },
        {
            "tool": "costar_search_sale_comp_companies",
            "input": {"criteria": sale_criteria, "association_type": 1,
                      "page_size": 100, "page_number": 1, "sort_field": "SaleValue",
                      "sort_order": 1},
            "output": {"companies": companies["companies"],
                       "company_pins": companies["companyPins"],
                       "result_id": companies["resultId"]},
        },
        {
            "tool": "costar_get_property_market_context",
            "input": {"property_id": 10105615},
            "output": {"property_id": 10105615, "market_conditions": market,
                       "demographics": demographics, "traffic": traffic,
                       "transit": transit, "assessment": assessment},
        },
        {
            "tool": "costar_get_geo_hierarchy",
            "input": {"product_id": 1},
            "output": {"continents": geo_c["Items"], "countries": geo_ct["Items"],
                       "subcontinents": geo_s["Items"]},
        },
    ]
    (ROOT / "data" / "fixtures" / "tool-examples.json").write_text(
        json.dumps({"note": "Sanitized input/output examples; scalar values are placeholders.",
                    "examples": examples}, indent=2, ensure_ascii=False) + "\n"
    )
    print(json.dumps({"examples": len(examples)}))


if __name__ == "__main__":
    main()
