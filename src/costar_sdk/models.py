"""Typed, reusable CoStar models. Raw payloads stay available for audit."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Mapping, Optional, Tuple

from .pagination import PageInfo
from .provenance import RecordProvenance


@dataclass(frozen=True)
class OwnerRef:
    name: Optional[str] = None
    id: Optional[str] = None
    key: Optional[str] = None
    type: Optional[str] = None

    @classmethod
    def from_mapping(cls, raw: Mapping[str, Any]) -> "OwnerRef":
        return cls(
            name=_str(raw.get("name")),
            id=_str(raw.get("id")),
            key=_str(raw.get("key")),
            type=_str(raw.get("type")),
        )


@dataclass(frozen=True)
class Pin:
    property_id: int
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    raw: Mapping[str, Any] = field(default_factory=dict, compare=False)


@dataclass(frozen=True)
class PropertySummary:
    property_id: int
    address: Optional[str] = None
    building_name: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip: Optional[str] = None
    county: Optional[str] = None
    market: Optional[str] = None
    submarket: Optional[str] = None
    market_segment: Optional[str] = None
    property_type: Optional[str] = None
    property_type_id: Optional[int] = None
    secondary_type: Optional[str] = None
    star_rating: Optional[str] = None
    building_class: Optional[str] = None
    building_status: Optional[str] = None
    construction_status: Optional[str] = None
    construction_begin_date: Optional[str] = None
    month_built: Optional[str] = None
    month_renovated: Optional[str] = None
    year_built: Optional[int] = None
    year_renovated: Optional[int] = None
    building_area_sf: Optional[float] = None
    land_area: Optional[float] = None
    units: Optional[int] = None
    stories: Optional[float] = None
    sale_status: Optional[str] = None
    sale_price: Optional[float] = None
    last_sale_price: Optional[float] = None
    last_sale_date: Optional[str] = None
    cap_rate: Optional[float] = None
    vacancy: Optional[float] = None
    availability_percent: Optional[float] = None
    true_owner: Tuple[OwnerRef, ...] = ()
    recorded_owner: Tuple[OwnerRef, ...] = ()
    property_manager: Optional[str] = None
    landlord_contact: Optional[str] = None
    landlord_rep: Optional[str] = None
    developer_name: Optional[str] = None
    loan_type: Optional[str] = None
    origination_amount: Optional[float] = None
    origination_date: Optional[str] = None
    originator: Optional[str] = None
    maturity_date: Optional[str] = None
    interest_rate: Optional[float] = None
    interest_rate_type: Optional[str] = None
    collateral_type: Optional[str] = None
    fund: Optional[str] = None
    sale_method: Optional[str] = None
    sales_company: Optional[str] = None
    sales_contact: Optional[str] = None
    sales_company_optional: Optional[str] = None
    sales_contact_optional: Optional[str] = None
    price_per_sf: Optional[float] = None
    price_per_unit: Optional[float] = None
    price_per_ac: Optional[float] = None
    days_on_market: Optional[int] = None
    available_sf: Optional[float] = None
    average_asking_per_unit: Optional[float] = None
    average_asking_per_sf: Optional[float] = None
    average_effective_per_unit: Optional[float] = None
    average_effective_per_sf: Optional[float] = None
    average_concession: Optional[float] = None
    average_unit_sf: Optional[float] = None
    asking_rent_per_year: Optional[float] = None
    rent_per_area_unit_per_time_period: Optional[float] = None
    rent_type: Optional[str] = None
    affordable_type: Optional[str] = None
    parking_spaces: Optional[int] = None
    parking_spaces_per_unit: Optional[float] = None
    parking_ratio: Optional[float] = None
    flood_risk: Optional[str] = None
    flood_zone: Optional[str] = None
    zoning: Optional[str] = None
    country_code: Optional[str] = None
    fund_key: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    building_park: Optional[str] = None
    ceiling_height: Optional[str] = None
    condo: Optional[str] = None
    continent: Optional[str] = None
    country_name: Optional[str] = None
    docks: Optional[str] = None
    drive_ins: Optional[str] = None
    electric_utility: Optional[str] = None
    fema_map_date: Optional[str] = None
    fema_map_identifier: Optional[str] = None
    firm_id: Optional[str] = None
    firm_panel_number: Optional[str] = None
    flood_plain_area: Optional[str] = None
    green_rating: Optional[Mapping[str, Any]] = None
    hotel_expansion_number_of_rooms: Optional[str] = None
    hotel_scale: Optional[str] = None
    institution_name: Optional[str] = None
    is_power_listing: Optional[bool] = None
    location_type: Optional[str] = None
    map_page: Optional[str] = None
    num_of_beds: Optional[str] = None
    percent_four_bed: Optional[str] = None
    percent_one_bed: Optional[str] = None
    percent_studios: Optional[str] = None
    percent_three_bed: Optional[str] = None
    percent_two_bed: Optional[str] = None
    sewer: Optional[str] = None
    sfha: Optional[str] = None
    style: Optional[str] = None
    subcontinent: Optional[str] = None
    submarket_cluster: Optional[str] = None
    tmi: Optional[str] = None
    total_buildings: Optional[str] = None
    typical_floor_size_sf: Optional[str] = None
    year_built_renovated: Optional[str] = None
    raw: Mapping[str, Any] = field(default_factory=dict, compare=False)
    provenance: Optional[RecordProvenance] = field(default=None, compare=False)

    @property
    def display_name(self) -> str:
        return self.address or self.building_name or str(self.property_id)


@dataclass(frozen=True)
class PropertyListPage:
    properties: Tuple[PropertySummary, ...]
    pins: Tuple[Pin, ...]
    result_id: Optional[str]
    count: Optional[int]
    page: PageInfo
    provenance: Optional[RecordProvenance] = None


@dataclass(frozen=True)
class PropertyBatch:
    properties: Tuple[PropertySummary, ...]
    result_id: Optional[str]
    provenance: Optional[RecordProvenance] = None


@dataclass(frozen=True)
class CountResult:
    property_count: Optional[int]
    unit_count: Optional[int] = None
    shopping_center_count: Optional[int] = None
    space_count: Optional[int] = None
    raw: Mapping[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class OwnershipSnapshot:
    property_id: int
    owners: Mapping[str, Any]
    contacts: Mapping[str, Any]
    provenance: Optional[RecordProvenance] = None


@dataclass(frozen=True)
class FinancingSnapshot:
    property_id: int
    overview: Mapping[str, Any]
    history: Mapping[str, Any]
    multi_loan: Mapping[str, Any]
    provenance: Optional[RecordProvenance] = None


@dataclass(frozen=True)
class SalesSnapshot:
    property_id: int
    sale: Mapping[str, Any]
    prior_sales: Mapping[str, Any]
    nearby_comparables: Mapping[str, Any]
    provenance: Optional[RecordProvenance] = None


@dataclass(frozen=True)
class ConstructionSnapshot:
    property_id: int
    header: Mapping[str, Any]
    building: Mapping[str, Any]
    unit_mix: Mapping[str, Any]
    land: Mapping[str, Any]
    provenance: Optional[RecordProvenance] = None


@dataclass(frozen=True)
class ExportResult:
    """Binary XLSX returned by an observed /exports/create call."""
    content: bytes
    content_type: str = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    status: int = 200
    provenance: Optional[RecordProvenance] = None

    @property
    def size(self) -> int:
        return len(self.content)


@dataclass(frozen=True)
class BatchResult:
    """One __batch__ HTTP call, with items aligned to the caller's request order."""
    status: int
    items: Tuple[Any, ...]
    raw: Tuple[Mapping[str, Any], ...]
    provenance: Optional[RecordProvenance] = None

    def __len__(self) -> int:
        return len(self.items)


@dataclass(frozen=True)
class BulkChangesPage:
    """The list-view /search/changes/list bulk change feed."""
    status: str
    change_keys: Tuple[str, ...]
    changes: Tuple[Mapping[str, Any], ...]
    property_ids: Tuple[int, ...]
    property_count: int
    space_count: int
    pins: Tuple[Pin, ...]
    result_id: Optional[str]
    provenance: Optional[RecordProvenance] = None


@dataclass(frozen=True)
class ChangesPage:
    property_id: int
    status: Optional[str]
    changes: Tuple[Mapping[str, Any], ...]
    total_count: int
    change_keys: Tuple[str, ...]
    provenance: Optional[RecordProvenance] = None


@dataclass(frozen=True)
class MarketContext:
    property_id: int
    market_conditions: Mapping[str, Any]
    demographics: Mapping[str, Any]
    traffic: Mapping[str, Any]
    transit: Mapping[str, Any]
    assessment: Mapping[str, Any]
    provenance: Optional[RecordProvenance] = None


@dataclass(frozen=True)
class PropertySaleCompPage:
    result_id: Optional[str]
    status: Optional[str]
    sale_comp_key_ids: Tuple[int, ...]
    sale_comps: Tuple[Mapping[str, Any], ...]
    sale_comp_count: int
    provenance: Optional[RecordProvenance] = None


@dataclass(frozen=True)
class OwnerSearchPage:
    result_id: Optional[str]
    status: Optional[str]
    property_owners_count: int
    property_count: int
    max_page_count: int
    owners: Tuple[Mapping[str, Any], ...]
    owner_data: Tuple[Mapping[str, Any], ...]
    location_ids: Tuple[Any, ...]
    is_mf_owner_included: bool
    provenance: Optional[RecordProvenance] = None


@dataclass(frozen=True)
class SaleCompSearchPage:
    placards: Tuple[Mapping[str, Any], ...]
    pins: Tuple[Pin, ...]
    counts: Optional[Mapping[str, Any]]
    search_result: Mapping[str, Any]
    page: PageInfo
    provenance: Optional[RecordProvenance] = None


@dataclass(frozen=True)
class SaleCompListPage:
    sale_comps: Tuple[Mapping[str, Any], ...]
    result_id: Optional[str]
    provenance: Optional[RecordProvenance] = None


@dataclass(frozen=True)
class CompanySearchPage:
    companies: Tuple[Mapping[str, Any], ...]
    company_pins: Tuple[Mapping[str, Any], ...]
    result_id: Optional[str]
    provenance: Optional[RecordProvenance] = None


@dataclass(frozen=True)
class GeoHierarchy:
    continents: Tuple[Mapping[str, Any], ...]
    countries: Tuple[Mapping[str, Any], ...]
    subcontinents: Tuple[Mapping[str, Any], ...]
    provenance: Optional[RecordProvenance] = None


def _str(value: Any) -> Optional[str]:
    if value is None:
        return None
    text = str(value).strip()
    return text or None
