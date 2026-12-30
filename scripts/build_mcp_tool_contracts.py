#!/usr/bin/env python3
"""Generate the MCP tool contract blueprint from observed CoStar shapes."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def obj(properties, required=None, additional=False, description=None):
    out = {"type": "object", "properties": properties}
    if required:
        out["required"] = required
    out["additionalProperties"] = additional
    if description:
        out["description"] = description
    return out


def array(items, **extra):
    return {"type": "array", "items": items, **extra}


def nullable(schema):
    return {"anyOf": [schema, {"type": "null"}]}


STRING = {"type": "string"}
INTEGER = {"type": "integer"}
BOOLEAN = {"type": "boolean"}
OBJECT = {"type": "object", "additionalProperties": True}

PROPERTY_ROW = obj({}, description=(
    "A captured property list row (134 flattened fields observed). "
    "The complete type-only shape is in schemas/api/search_properties_list.response.schema.json."
), additional=True)

PIN = obj(
    {
        "i": {"type": "integer", "description": "Property id."},
        "c": {"type": "array", "items": {"type": "number"}, "description": "Latitude/longitude pair."},
        "cc": {"anyOf": [STRING, array(STRING)]},
        "pt": INTEGER,
        "ad": INTEGER,
    },
    required=["i"],
    additional=True,
)

COMPANY_PIN = obj(
    {
        "i": {"type": "integer"},
        "c": {"type": "number"},
        "v": INTEGER,
        "m": INTEGER,
    },
    required=["i"],
    additional=True,
)

PREFERENCES = obj(
    {
        "RateBasis": {"type": "string", "default": "year"},
        "CurrencyCode": {"type": "string", "default": "USD"},
        "BuildingAreaUnit": {"type": "string", "default": "SF"},
        "secondaryAreaUnit": {"type": "string", "default": "SF"},
        "AreaUom": {"type": "string", "default": "AC"},
        "lengthUnit": {"type": "string", "default": "FT"},
    },
    additional=True,
    description="Observed CoStar display preferences; optional on requests.",
)

CRITERIA = {
    "type": "object",
    "additionalProperties": True,
    "description": (
        "CoStar search criteria. Observed fields include BoundingBox "
        "{UpperLeft,LowerRight}, Geography.Filter {FilterType,Ids}, "
        "Property.PropertyTypes [11], Property.Building.ConstructionStatuses [4] "
        "(Under Construction), Property.Building.Multifamily {Condos, Cooperative}, "
        "Property.Loan.HasLoan, Sale.SaleComp {SoldDate.Minimum, SaleStatuses, "
        "ExcludeNonArmsLength, ReturnPortfoliosAsIndividuals}, and ListingType. "
        "SoldDate supports Minimum only (no Maximum). Do not invent enum values "
        "that were not observed."
    ),
}

READ_ONLY = {
    "readOnlyHint": True,
    "destructiveHint": False,
    "idempotentHint": True,
    "openWorldHint": True,
}


def tool(name, description, endpoints, input_schema, output_schema, limits=None):
    return {
        "name": name,
        "description": description,
        "annotations": READ_ONLY,
        "endpoints": endpoints,
        "inputSchema": input_schema,
        "outputSchema": output_schema,
        "limits": limits or [],
    }


tools = [
    tool(
        "costar_search_properties",
        "Search the current CoStar /home/api/v1 property contract. Returns up to 100 property rows, all result pins (capped at 2,000 by the API), optional count, and pagination metadata.",
        ["POST /home/api/v1/search/properties/list", "POST /home/api/v1/search/properties/count"],
        obj(
            {
                "criteria": CRITERIA,
                "page_size": {"type": "integer", "minimum": 1, "maximum": 100, "default": 100},
                "page_number": {"type": "integer", "minimum": 1, "default": 1},
                "preferences": PREFERENCES,
                "include_count": {"type": "boolean", "default": True},
                "include_pins": {"type": "boolean", "default": True},
            },
            required=["criteria"],
        ),
        obj(
            {
                "properties": array(PROPERTY_ROW),
                "pins": array(PIN),
                "count": nullable(OBJECT),
                "result_id": nullable(STRING),
                "pagination": obj(
                    {
                        "page_size": INTEGER,
                        "page_number": INTEGER,
                        "returned": INTEGER,
                        "pins_returned": INTEGER,
                        "pins_capped": BOOLEAN,
                        "exhaustive": BOOLEAN,
                        "count": nullable(INTEGER),
                    },
                    required=["page_size", "page_number", "returned", "pins_returned", "pins_capped"],
                ),
                "warnings": array(STRING),
            },
            required=["properties", "pins", "pagination"],
        ),
        [
            "page_size maximum observed: 100",
            "searchResult.Pins cap observed: 2,000",
            "Pins are exact below the cap; partition criteria when count > 2,000",
        ],
    ),
    tool(
        "costar_get_properties_by_ids",
        "Hydrate up to 100 property ids with the full list-row shape. This is the observed page-2 transport for a large result set.",
        ["POST /home/api/v1/search/properties/list/by-ids"],
        obj(
            {
                "ids": array({"type": "integer"}, minItems=1, maxItems=100),
                "preferences": PREFERENCES,
            },
            required=["ids"],
        ),
        obj(
            {"properties": array(PROPERTY_ROW), "result_id": nullable(STRING)},
            required=["properties"],
        ),
        ["Observed id count: 100"],
    ),
    tool(
        "costar_get_property_ownership",
        "Get per-property true owners and recorded/contact ownership fields.",
        [
            "GET /home/api/v1/properties/{propertyId}/owners",
            "POST /home/api/v1/properties/contacts",
        ],
        obj({"property_id": {"type": "integer"}}, required=["property_id"]),
        obj(
            {
                "property_id": INTEGER,
                "owners": OBJECT,
                "contacts": OBJECT,
            },
            required=["property_id", "owners", "contacts"],
        ),
        ["Owner records can be empty; do not infer ownership from a missing record."],
    ),
    tool(
        "costar_get_property_financing",
        "Get per-property loan overview, CMBS loan history, and multi-loan summary.",
        [
            "GET /home/api/v1/loans/properties/{propertyId}/overview",
            "GET /home/api/v1/cmbs/properties/{propertyId}/history",
            "GET /home/api/v1/cmbs/properties/{propertyId}/multi-loan",
        ],
        obj({"property_id": {"type": "integer"}}, required=["property_id"]),
        obj(
            {
                "property_id": INTEGER,
                "overview": OBJECT,
                "cmbs_history": OBJECT,
                "multi_loan": OBJECT,
            },
            required=["property_id", "overview", "cmbs_history", "multi_loan"],
        ),
        ["An empty history is a valid result."],
    ),
    tool(
        "costar_get_property_sales",
        "Get the property's sale summary, prior-sales list, and nearby sale comparables.",
        [
            "POST /home/api/v1/properties/sale",
            "GET /home/api/v1/sale-comps/prior-sales?propertyId={propertyId}",
            "GET /home/api/v1/sale-comps/nearby-comparables?propertyId={propertyId}",
        ],
        obj(
            {
                "property_id": {"type": "integer"},
                "include_prior_sales": {"type": "boolean", "default": True},
                "include_nearby_comparables": {"type": "boolean", "default": True},
            },
            required=["property_id"],
        ),
        obj(
            {
                "property_id": INTEGER,
                "sale": OBJECT,
                "prior_sales": nullable(OBJECT),
                "nearby_comparables": nullable(OBJECT),
            },
            required=["property_id", "sale"],
        ),
    ),
    tool(
        "costar_get_property_construction",
        "Get construction/building header, building construction events, unit mix, and land facts.",
        [
            "GET /home/api/v1/properties/{propertyId}/header",
            "POST /home/api/v1/properties/building",
            "GET /home/api/v1/properties/{propertyId}/unit-mix",
            "POST /home/api/v1/properties/land",
        ],
        obj({"property_id": {"type": "integer"}}, required=["property_id"]),
        obj(
            {
                "property_id": INTEGER,
                "header": OBJECT,
                "building": OBJECT,
                "unit_mix": OBJECT,
                "land": OBJECT,
            },
            required=["property_id", "header", "building", "unit_mix", "land"],
        ),
        ["constructionEvents[] eventType/eventDate is the direct construction timeline."],
    ),
    tool(
        "costar_get_property_changes",
        "Get paginated property change history (RBA, space, leasing company, rent and other recorded changes).",
        ["POST /home/api/v1/properties/changes"],
        obj(
            {
                "property_id": {"type": "integer"},
                "from_date": {"type": "string", "default": "1969-12-31"},
                "to_date": {"type": "string"},
                "change_type": {"type": "integer", "default": 0},
                "page_size": {"type": "integer", "minimum": 1, "maximum": 100, "default": 20},
                "page_number": {"type": "integer", "minimum": 1, "default": 1},
                "sort_field": {"type": "string", "default": "ChangeDate"},
                "sort_order": {"type": "integer", "default": 1},
            },
            required=["property_id"],
        ),
        obj(
            {
                "status": STRING,
                "changes": array(OBJECT),
                "total_count": INTEGER,
                "change_keys": array(STRING),
            },
            required=["changes", "total_count"],
        ),
        ["pageSize 20 observed; 100 is the largest UI list size, not yet tested for changes."],
    ),
    tool(
        "costar_search_property_owners",
        "Aggregate property owners over the current search criteria (company/owner ranking with in-search SF, units and vacancy).",
        ["POST /home/api/v1/search/properties/owners"],
        obj(
            {
                "criteria": CRITERIA,
                "page_size": {"type": "integer", "minimum": 1, "maximum": 100, "default": 100},
                "page_number": {"type": "integer", "minimum": 1, "default": 1},
                "owner_super_type": {"type": "integer", "default": 0},
                "sort_field": {"type": "string", "default": "NumUnits"},
                "sort_order": {"type": "integer", "default": 1},
                "product_mode": {"type": "integer", "default": 11},
            },
            required=["criteria"],
        ),
        obj(
            {
                "property_owners_count": INTEGER,
                "property_count": INTEGER,
                "max_property_owner_page_count": INTEGER,
                "formatted_property_owners": array(OBJECT),
                "property_owner_data": array(OBJECT),
                "result_id": nullable(STRING),
                "status": STRING,
                "is_mf_owner_included": BOOLEAN,
                "location_ids": array(INTEGER),
            },
            required=["property_owners_count", "property_count", "formatted_property_owners"],
        ),
        ["Observed 100 formatted rows and 584 propertyOwnerData rows for a 584-owner result."],
    ),
    tool(
        "costar_search_sale_comps",
        "Search sale comps in the current criteria and return one page of placards, result pins, and optional entity/property counts.",
        [
            "POST /home/api/v1/search/sale-comps/placards",
            "POST /home/api/v1/search/sale-comps/counts",
        ],
        obj(
            {
                "criteria": CRITERIA,
                "page_size": {"type": "integer", "minimum": 1, "maximum": 2000, "default": 100},
                "page_number": {"type": "integer", "minimum": 1, "default": 1},
                "preferences": PREFERENCES,
                "include_counts": {"type": "boolean", "default": True},
            },
            required=["criteria"],
        ),
        obj(
            {
                "placards": array(OBJECT),
                "pins": array(PIN),
                "counts": nullable(OBJECT),
                "search_result": OBJECT,
                "pagination": OBJECT,
            },
            required=["placards", "pins", "search_result", "pagination"],
        ),
        ["page_size 2,000 accepted; Pins cap 2,000 observed"],
    ),
    tool(
        "costar_get_sale_comps_by_key_ids",
        "Hydrate up to 2,000 sale-comp key ids with full sale-comp rows.",
        ["POST /home/api/v1/search/sale-comps/list/by-key-ids"],
        obj(
            {
                "ids": array({"type": "integer"}, minItems=1, maxItems=2000),
                "preferences": PREFERENCES,
            },
            required=["ids"],
        ),
        obj(
            {"sale_comps": array(OBJECT), "result_id": nullable(STRING)},
            required=["sale_comps"],
        ),
        ["Observed 100 ids → 100 rows; 2026-12-30 live accepted 2,000 ids → 2,227 rows"],
    ),
    tool(
        "costar_search_sale_comp_companies",
        "Aggregate sale-comp companies for buyer/seller/broker intelligence. association_type 1 was observed for the Buyers tab.",
        ["POST /home/api/v1/search/sale-comps/companies"],
        obj(
            {
                "criteria": CRITERIA,
                "association_type": {"type": "integer", "default": 1},
                "page_size": {"type": "integer", "minimum": 1, "maximum": 100, "default": 100},
                "page_number": {"type": "integer", "minimum": 1, "default": 1},
                "sort_field": {"type": "string", "default": "SaleValue"},
                "sort_order": {"type": "integer", "default": 1},
                "preferences": PREFERENCES,
            },
            required=["criteria"],
        ),
        obj(
            {
                "companies": array(OBJECT),
                "company_pins": array(COMPANY_PIN),
                "result_id": nullable(STRING),
            },
            required=["companies", "company_pins"],
        ),
        ["association_type other values not verified; observed company page 100, companyPins 2,000"],
    ),
    tool(
        "costar_get_property_market_context",
        "Get market conditions, demographics, traffic, transit, and assessment context for one property.",
        [
            "POST /home/api/v1/properties/market-conditions",
            "POST /home/api/v1/properties/demographics",
            "POST /home/api/v1/properties/traffic",
            "POST /home/api/v1/properties/transit",
            "POST /home/api/v1/properties/assessment",
        ],
        obj({"property_id": {"type": "integer"}}, required=["property_id"]),
        obj(
            {
                "property_id": INTEGER,
                "market_conditions": OBJECT,
                "demographics": OBJECT,
                "traffic": OBJECT,
                "transit": OBJECT,
                "assessment": OBJECT,
            },
            required=["property_id", "market_conditions", "demographics", "traffic", "transit", "assessment"],
        ),
    ),
    tool(
        "costar_get_geo_hierarchy",
        "Read the available continent/country/subcontinent hierarchy used by CoStar geography filters.",
        [
            "GET /home/api/v1/search/geo/continents?productId={productId}",
            "GET /home/api/v1/search/geo/countries?productId={productId}",
            "GET /home/api/v1/search/geo/subcontinents?productId={productId}",
        ],
        obj({"product_id": {"type": "integer", "default": 1}}),
        obj(
            {
                "continents": array(OBJECT),
                "countries": array(OBJECT),
                "subcontinents": array(OBJECT),
            },
            required=["continents", "countries", "subcontinents"],
        ),
        ["Observed productId=1: 4 continents, 222 countries, 15 subcontinents."],
    ),
]

contract = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "schema_version": "2026-12-25",
    "source": "Authorized CoStar Mac Chrome 159 XHR captures, V1+V2",
    "tool_count": len(tools),
    "tools": tools,
}
out = ROOT / "data" / "schemas" / "tool-contracts.json"
out.write_text(json.dumps(contract, indent=2, ensure_ascii=False) + "\n")
print(json.dumps({"tools": len(tools), "out": str(out)}))
