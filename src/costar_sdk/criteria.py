"""Reusable CoStar criteria builders and canonical hashing."""

from __future__ import annotations

import copy
import hashlib
import json
from typing import Any, Iterable, Mapping, Optional, Sequence, Tuple


DEFAULT_PREFERENCES = {
    "RateBasis": "year",
    "CurrencyCode": "USD",
    "BuildingAreaUnit": "SF",
    "secondaryAreaUnit": "SF",
    "AreaUom": "AC",
    "lengthUnit": "FT",
}


def bounding_box(
    upper_left: Tuple[float, float],
    lower_right: Tuple[float, float],
) -> dict:
    """Build the observed BoundingBox shape from (lat, lon) corners."""
    return {
        "UpperLeft": {"Latitude": upper_left[0], "Longitude": upper_left[1]},
        "LowerRight": {"Latitude": lower_right[0], "Longitude": lower_right[1]},
    }


def geography_filter(filter_type: int, ids: Iterable[int]) -> dict:
    return {"Filter": {"FilterType": int(filter_type), "Ids": [int(i) for i in ids]}}


def postcode_filter(postcode_id: int, filter_type: int = 142) -> dict:
    """Observed postcode filter type is 142 (e.g. id 5447 for 10001)."""
    return geography_filter(filter_type, [postcode_id])


def property_criteria(
    *,
    property_types: Sequence[int] = (11,),
    bbox: Optional[Mapping[str, Any]] = None,
    geography: Optional[Mapping[str, Any]] = None,
    construction_statuses: Optional[Sequence[int]] = None,
    has_loan: Optional[bool] = None,
    listing_type: int = 0,
    min_units: Optional[int] = None,
    max_units: Optional[int] = None,
    year_built_min: Optional[int] = None,
    year_built_max: Optional[int] = None,
    condos: Optional[bool] = None,
    cooperative: Optional[bool] = None,
) -> dict:
    """Build a criteria object from the observed fields only."""
    prop: dict = {"PropertyTypes": [int(x) for x in property_types]}
    building: dict = {}
    if construction_statuses:
        building["ConstructionStatuses"] = [int(x) for x in construction_statuses]
    if building:
        prop["Building"] = building
    if has_loan is not None:
        prop["Loan"] = {"HasLoan": bool(has_loan)}
    if min_units is not None or max_units is not None or year_built_min is not None \
            or year_built_max is not None or condos is not None or cooperative is not None:
        multi: dict = {}
        if condos is not None:
            multi["Condos"] = 1 if condos else 0
        if cooperative is not None:
            multi["Cooperative"] = 1 if cooperative else 0
        if min_units is not None or max_units is not None:
            units: dict = {}
            if min_units is not None:
                units["Minimum"] = int(min_units)
            if max_units is not None:
                units["Maximum"] = int(max_units)
            multi["TotalUnits"] = units
        if multi:
            building["Multifamily"] = multi
        year: dict = {}
        if year_built_min is not None:
            year["Minimum"] = str(int(year_built_min))
        if year_built_max is not None:
            year["Maximum"] = str(int(year_built_max))
        if year:
            building["YearBuilt"] = year
    if building:
        prop["Building"] = building
    criteria: dict = {"Property": prop, "ListingType": int(listing_type)}
    if geography:
        criteria["Geography"] = copy.deepcopy(dict(geography))
    if bbox:
        criteria["BoundingBox"] = copy.deepcopy(dict(bbox))
    return criteria


def sale_comp_criteria(
    *,
    bbox: Optional[Mapping[str, Any]] = None,
    geography: Optional[Mapping[str, Any]] = None,
    sold_since: Optional[str] = None,
    sale_statuses: Sequence[int] = (5, 4, 3, 2),
    listing_type: int = 0,
    exclude_non_arms_length: bool = True,
    return_portfolios_as_individuals: bool = True,
    property_types: Optional[Sequence[int]] = None,
    condos: Optional[bool] = None,
    cooperative: Optional[bool] = None,
) -> dict:
    """Build a Sale Comps search criteria object.

    ``SoldDate`` only supports ``Minimum`` in the observed schema (there is no
    maximum), so a bounded window is done by pulling since the start and
    filtering the rows by date.

    ``property_types`` adds ``Property.PropertyTypes`` (11 = Multifamily).
    ``condos`` / ``cooperative`` add
    ``Property.Building.Multifamily.Condos`` / ``Cooperative``.  On the
    sale-comps endpoint those two flags behaved as exclusions in the
    2026-12-30 NYC probe: ``Condos:1`` removed 78 of 2,691 multifamily comps,
    ``Cooperative:1`` removed 8, and both removed 86 (2,691 -> 2,605).  A
    residual handful of condo rows can remain, so also check the placard's
    ``IsAllCondos``.
    """
    sale_comp: dict = {
        "ReturnPortfoliosAsIndividuals": bool(return_portfolios_as_individuals),
        "ExcludeNonArmsLength": bool(exclude_non_arms_length),
        "SaleStatuses": [int(x) for x in sale_statuses],
    }
    if sold_since:
        sale_comp["SoldDate"] = {"Minimum": sold_since}
    criteria: dict = {
        "Sale": {"SaleComp": sale_comp},
        "ListingType": int(listing_type),
    }
    if property_types is not None:
        prop: dict = {"PropertyTypes": [int(x) for x in property_types]}
        if condos is not None or cooperative is not None:
            mf: dict = {}
            if condos is not None:
                mf["Condos"] = 1 if condos else 0
            if cooperative is not None:
                mf["Cooperative"] = 1 if cooperative else 0
            prop["Building"] = {"Multifamily": mf}
        criteria["Property"] = prop
    if geography:
        criteria["Geography"] = copy.deepcopy(dict(geography))
    if bbox:
        criteria["BoundingBox"] = copy.deepcopy(dict(bbox))
    return criteria


def deep_merge(*objects: Mapping[str, Any]) -> dict:
    """Recursively merge mapping criteria; later values win on scalar conflict."""
    out: dict = {}
    for obj in objects:
        for key, value in obj.items():
            if isinstance(value, Mapping) and isinstance(out.get(key), Mapping):
                out[key] = deep_merge(out[key], value)
            else:
                out[key] = copy.deepcopy(value)
    return out


def criteria_hash(criteria: Mapping[str, Any]) -> str:
    """Stable hash for cache keys and run-to-run criteria comparisons."""
    text = json.dumps(criteria, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(text.encode()).hexdigest()


def preferences(**overrides: Any) -> dict:
    out = dict(DEFAULT_PREFERENCES)
    out.update(overrides)
    return out
