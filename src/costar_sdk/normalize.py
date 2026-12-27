"""Normalize observed /home/api/v1 rows into stable canonical models."""

from __future__ import annotations

import re
from datetime import datetime
from typing import Any, Dict, Iterable, Mapping, Optional, Sequence, Tuple

from .models import OwnerRef, Pin, PropertySummary
from .provenance import FieldProvenance, RecordProvenance, field_provenance, utcnow


#: canonical field -> raw list-row field. Keep this explicit: no hidden aliases.
PROPERTY_FIELD_MAP = {
    "address": "BuildingAddress",
    "building_name": "BuildingName",
    "city": "City",
    "state": "StateCode",
    "zip": "PostalCode",
    "county": "County",
    "market": "Market",
    "submarket": "Submarket",
    "market_segment": "MarketSegment",
    "property_type": "PropertyType",
    "property_type_id": "PropertyTypeId",
    "secondary_type": "SecondaryType",
    "star_rating": "StarRating",
    "building_class": "BuildingClass",
    "building_status": "BuildingStatus",
    "construction_status": "ConstructionStatus",
    "construction_begin_date": "ConstructionBeginDate",
    "month_built": "MonthBuilt",
    "month_renovated": "MonthRenovated",
    "year_built": "YearBuilt",
    "year_renovated": "YearRenovated",
    "building_area_sf": "BuildingAreaTotal",
    "land_area": "LandArea",
    "units": "Units",
    "stories": "NumberOfStories",
    "sale_status": "SaleStatus",
    "sale_price": "SalePrice",
    "last_sale_price": "LastSalePrice",
    "last_sale_date": "LastSaleDate",
    "cap_rate": "CapRate",
    "vacancy": "Vacancy",
    "availability_percent": "AvailabilityPercent",
    "property_manager": "PropertyManager",
    "landlord_contact": "LandlordContact",
    "landlord_rep": "LandlordRep",
    "developer_name": "DeveloperName",
    "loan_type": "LoanType",
    "origination_amount": "OriginationAmount",
    "origination_date": "OriginationDate",
    "originator": "Originator",
    "maturity_date": "MaturityDate",
    "interest_rate": "InterestRate",
    "interest_rate_type": "InterestRateType",
    "collateral_type": "CollateralType",
    "fund": "Fund",
    "sale_method": "SaleMethod",
    "sales_company": "SalesCompany",
    "sales_contact": "SalesContact",
    "sales_company_optional": "SalesCompanyOptional",
    "sales_contact_optional": "SalesContactOptional",
    "price_per_sf": "PricePerSF",
    "price_per_unit": "PricePerUnit",
    "price_per_ac": "PricePerAC",
    "days_on_market": "DaysOnMarket",
    "available_sf": "AvailableSF",
    "average_asking_per_unit": "AverageAskingPerUnit",
    "average_asking_per_sf": "AverageAskingPerSqFt",
    "average_effective_per_unit": "AverageEffectivePerUnit",
    "average_effective_per_sf": "AverageEffectivePerSqFt",
    "average_concession": "AverageConcession",
    "average_unit_sf": "AverageUnitSF",
    "asking_rent_per_year": "AskingRentPerYear",
    "rent_per_area_unit_per_time_period": "RentPerAreaUnitPerTimePeriod",
    "rent_type": "RentType",
    "affordable_type": "AffordableType",
    "parking_spaces": "ParkingSpaces",
    "parking_spaces_per_unit": "ParkingSpacesPerUnit",
    "parking_ratio": "ParkingRatio",
    "flood_risk": "FloodRisk",
    "flood_zone": "FloodZone",
    "zoning": "Zoning",
    "country_code": "Country",
    "fund_key": "FundKey",
    "latitude": "Latitude",
    "longitude": "Longitude",
    "building_park": "BuildingPark",
    "ceiling_height": "CeilingHeight",
    "condo": "Condo",
    "continent": "Continent",
    "country_name": "CountryName",
    "docks": "Docks",
    "drive_ins": "DriveIns",
    "electric_utility": "ElectricUtility",
    "fema_map_date": "FemaMapDate",
    "fema_map_identifier": "FemaMapIdentifier",
    "firm_id": "FirmId",
    "firm_panel_number": "FirmPanelNumber",
    "flood_plain_area": "FloodPlainArea",
    "green_rating": "GreenRating",
    "hotel_expansion_number_of_rooms": "HotelExpansionNumberOfRooms",
    "hotel_scale": "HotelScale",
    "institution_name": "InstitutionName",
    "is_power_listing": "IsPowerListing",
    "location_type": "LocationType",
    "map_page": "MapPage",
    "num_of_beds": "NumOfBeds",
    "percent_four_bed": "PercentFourBed",
    "percent_one_bed": "PercentOneBed",
    "percent_studios": "PercentStudios",
    "percent_three_bed": "PercentThreeBed",
    "percent_two_bed": "PercentTwoBed",
    "sewer": "Sewer",
    "sfha": "Sfha",
    "style": "Style",
    "subcontinent": "Subcontinent",
    "submarket_cluster": "SubmarketCluster",
    "tmi": "TMI",
    "total_buildings": "TotalBuildings",
    "typical_floor_size_sf": "TypicalFloorSizeSF",
    "year_built_renovated": "YearBuiltRenovated",
}

_NUMBER_RE = re.compile(r"[-+]?\d[\d,]*(?:\.\d+)?")


def _text(value: Any) -> Optional[str]:
    if value is None:
        return None
    text = str(value).strip()
    return text or None


def _number(value: Any) -> Optional[float]:
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    match = _NUMBER_RE.search(str(value).replace("$", ""))
    if not match:
        return None
    try:
        return float(match.group(0).replace(",", ""))
    except ValueError:
        return None


def _int(value: Any) -> Optional[int]:
    number = _number(value)
    return int(number) if number is not None else None


def _bool(value: Any) -> Optional[bool]:
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        text = value.strip().lower()
        if text in ("true", "1", "yes", "y"):
            return True
        if text in ("false", "0", "no", "n"):
            return False
    return None


def _owners(value: Any) -> Tuple[OwnerRef, ...]:
    if not isinstance(value, list):
        return ()
    out = []
    for item in value:
        if isinstance(item, Mapping):
            ref = OwnerRef.from_mapping(item)
            if ref.name or ref.id or ref.key:
                out.append(ref)
    return tuple(out)


def normalize_pin(raw: Mapping[str, Any]) -> Optional[Pin]:
    pid = raw.get("i", raw.get("id", raw.get("propertyId")))
    if pid is None:
        return None
    lat = lon = None
    coords = raw.get("c")
    if isinstance(coords, (list, tuple)) and len(coords) >= 2:
        lat, lon = _number(coords[0]), _number(coords[1])
    return Pin(property_id=int(pid), latitude=lat, longitude=lon, raw=dict(raw))


def normalize_pins(values: Iterable[Mapping[str, Any]]) -> Tuple[Pin, ...]:
    out = []
    for raw in values or []:
        pin = normalize_pin(raw) if isinstance(raw, Mapping) else None
        if pin is not None:
            out.append(pin)
    return tuple(out)


def normalize_property(
    row: Mapping[str, Any],
    *,
    source: str = "web_api_v1",
    endpoint: str = "POST /home/api/v1/search/properties/list",
    method: str = "POST",
    observed_at: Optional[datetime] = None,
    capture_id: Optional[str] = None,
) -> PropertySummary:
    if not isinstance(row, Mapping):
        raise TypeError("property row must be a mapping")
    observed_at = observed_at or utcnow()
    pid = row.get("PropertyId", row.get("propertyId", row.get("id")))
    if pid is None:
        raise ValueError("property row missing PropertyId")
    values: Dict[str, Any] = {"property_id": int(pid)}
    for canonical, raw_name in PROPERTY_FIELD_MAP.items():
        raw = row.get(raw_name)
        if raw is None and canonical == "year_renovated":
            raw = row.get("YearRenovated")
        values[canonical] = raw
    for canonical in ("property_type_id", "year_built", "year_renovated", "units", "days_on_market", "parking_spaces"):
        values[canonical] = _int(values.get(canonical))
    for canonical in (
        "building_area_sf", "land_area", "stories", "sale_price",
        "last_sale_price", "cap_rate", "vacancy", "availability_percent",
        "origination_amount", "interest_rate", "latitude", "longitude",
        "price_per_sf", "price_per_unit", "price_per_ac", "available_sf",
        "average_asking_per_unit", "average_asking_per_sf",
        "average_effective_per_unit", "average_effective_per_sf",
        "average_concession", "average_unit_sf", "asking_rent_per_year",
        "rent_per_area_unit_per_time_period", "parking_spaces_per_unit",
        "parking_ratio",
    ):
        values[canonical] = _number(values.get(canonical))
    for canonical in (
        "address", "building_name", "city", "state", "zip", "county", "market",
        "submarket", "market_segment", "property_type", "secondary_type",
        "star_rating", "building_class", "building_status", "construction_status",
        "construction_begin_date", "month_built", "month_renovated",
        "landlord_contact", "landlord_rep", "developer_name", "originator",
        "sale_method", "sales_company", "sales_contact",
        "sales_company_optional", "sales_contact_optional", "rent_type",
        "affordable_type",
        "sale_status", "last_sale_date", "origination_date", "maturity_date",
        "interest_rate_type", "collateral_type", "fund", "flood_risk",
        "flood_zone", "zoning", "property_manager", "loan_type", "country_code", "fund_key",
        "building_park", "ceiling_height", "condo", "continent", "country_name", "docks",
        "drive_ins", "electric_utility", "fema_map_date", "fema_map_identifier", "firm_id",
        "firm_panel_number", "flood_plain_area", "hotel_expansion_number_of_rooms",
        "hotel_scale", "institution_name", "location_type", "map_page", "num_of_beds",
        "percent_four_bed", "percent_one_bed", "percent_studios", "percent_three_bed",
        "percent_two_bed", "sewer", "sfha", "style", "subcontinent", "submarket_cluster",
        "tmi", "total_buildings", "typical_floor_size_sf", "year_built_renovated",
    ):
        values[canonical] = _text(values.get(canonical))
    values["is_power_listing"] = _bool(values.get("is_power_listing"))
    if not isinstance(values.get("green_rating"), Mapping):
        values["green_rating"] = None
    values["true_owner"] = _owners(row.get("TrueOwner"))
    values["recorded_owner"] = _owners(row.get("RecordedOwner"))

    raw_fields = dict(PROPERTY_FIELD_MAP)
    raw_fields["true_owner"] = "TrueOwner"
    raw_fields["recorded_owner"] = "RecordedOwner"
    fields = [name for name in values if name != "property_id"]
    fields.append("property_id")
    provenance_fields = field_provenance(
        fields=fields,
        source=source,
        endpoint=endpoint,
        method=method,
        observed_at=observed_at,
        capture_id=capture_id,
        raw_fields=raw_fields,
    )
    provenance = RecordProvenance(
        source=source,
        endpoint=endpoint,
        method=method,
        observed_at=observed_at,
        capture_id=capture_id,
        fields=provenance_fields,
    )
    return PropertySummary(raw=dict(row), provenance=provenance, **values)


def normalize_properties(
    rows: Iterable[Mapping[str, Any]],
    *,
    source: str = "web_api_v1",
    endpoint: str = "POST /home/api/v1/search/properties/list",
    method: str = "POST",
    observed_at: Optional[datetime] = None,
    capture_id: Optional[str] = None,
) -> Tuple[PropertySummary, ...]:
    return tuple(
        normalize_property(
            row, source=source, endpoint=endpoint, method=method,
            observed_at=observed_at, capture_id=capture_id,
        )
        for row in rows
        if isinstance(row, Mapping)
    )
