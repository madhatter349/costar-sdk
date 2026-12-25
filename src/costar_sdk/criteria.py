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
) -> dict:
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
