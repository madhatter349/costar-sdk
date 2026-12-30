"""Read-only /home/api/v1 client built on one transport and one model layer."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, Mapping, Optional, Sequence, Tuple

from .cache import TTLCache, cache_key
from .criteria import DEFAULT_PREFERENCES, deep_merge
from .errors import SchemaDrift, ValidationError
from .models import (
    BatchResult,
    BulkChangesPage,
    ExportResult,
    CompanySearchPage,
    ConstructionSnapshot,
    CountResult,
    FinancingSnapshot,
    GeoHierarchy,
    MarketContext,
    OwnershipSnapshot,
    OwnerSearchPage,
    PropertyBatch,
    PropertyListPage,
    PropertySaleCompPage,
    PropertySummary,
    SaleCompListPage,
    SaleCompSearchPage,
    SalesSnapshot,
    ChangesPage,
)
from .normalize import normalize_pins, normalize_properties, normalize_property
from .pagination import (
    BATCH_MAX_SUBREQUESTS,
    BY_IDS_MAX,
    OWNER_PAGE_SIZE_MAX,
    PAGE_SIZE_MAX,
    PINS_CAP,
    PROPERTY_PAGE_SIZE_MAX,
    SALE_COMP_PAGE_SIZE_MAX,
    PageInfo,
    assert_bounds,
    page_info,
)
from .provenance import FieldProvenance, RecordProvenance, field_provenance
from .transport import Request, Response, Transport


def _require(data: Any, *keys: str) -> Any:
    current = data
    for key in keys:
        if not isinstance(current, Mapping) or key not in current:
            raise SchemaDrift("missing expected response key: %s" % ".".join(keys))
        current = current[key]
    return current


class CoStarClient:
    """Typed read-only client for the current browser-owned /home/api/v1 API."""

    def __init__(self, transport: Transport, cache: Optional[TTLCache] = None):
        self.transport = transport
        self.cache = cache
        self._summaries: Dict[int, PropertySummary] = {}
        self._pins: Dict[int, Mapping[str, Any]] = {}

    # -- transport -----------------------------------------------------
    def _request(self, method: str, path: str, body: Any = None, *,
                 binary: bool = False) -> Response:
        if binary:
            response = self.transport.request(
                Request(method.upper(), path, body, binary=True))
            response.raise_for_status()
            return response
        key = cache_key(method, path, body)
        if self.cache is not None:
            entry = self.cache.get(key)
            if entry is not None:
                return Response(
                    status=200, data=entry.value, observed_at=entry.observed_at,
                    capture_id=entry.capture_id, request=Request(method, path, body),
                )
        response = self.transport.request(Request(method.upper(), path, body))
        response.raise_for_status()
        if response.data is None and response.status not in (200, 204):
            raise SchemaDrift("empty response from %s %s" % (method, path))
        if response.data is None and response.status == 200 and (response.text or "").strip() not in ("", "null"):
            raise SchemaDrift("empty response from %s %s" % (method, path))
        if self.cache is not None and response.data is not None:
            self.cache.set(key, response.data, endpoint="%s %s" % (method, path),
                           observed_at=response.observed_at,
                           capture_id=response.capture_id)
        return response

    def _record_provenance(self, response: Response, fields: Sequence[str]) -> RecordProvenance:
        request = response.request
        endpoint = request.endpoint() if request else "unknown"
        method = request.method if request else ""
        return RecordProvenance(
            source="web_api_v1",
            endpoint=endpoint,
            method=method,
            observed_at=response.observed_at,
            capture_id=response.capture_id,
            fields=field_provenance(
                fields=fields,
                source="web_api_v1",
                endpoint=endpoint,
                method=method,
                observed_at=response.observed_at,
                capture_id=response.capture_id,
            ),
        )

    def _remember(self, page: PropertyListPage) -> None:
        for prop in page.properties:
            self._summaries[prop.property_id] = prop
        for pin in page.pins:
            self._pins[pin.property_id] = dict(pin.raw)

    def _detail_context(self, property_id: int) -> Optional[dict]:
        summary = self._summaries.get(property_id)
        if summary is None:
            return None
        pin = self._pins.get(property_id) or {}
        coords = pin.get("c") if isinstance(pin, Mapping) else None
        latitude = summary.latitude
        longitude = summary.longitude
        if (latitude is None or longitude is None) and isinstance(coords, (list, tuple)) and len(coords) >= 2:
            latitude, longitude = coords[0], coords[1]
        return {
            "propertyTypeId": summary.property_type_id,
            "countryCode": summary.country_code,
            "latitude": latitude,
            "longitude": longitude,
            "fundKey": summary.fund_key,
        }

    def _detail_body(self, property_id: int, detail_context: Optional[Mapping[str, Any]] = None) -> dict:
        body = {"propertyId": int(property_id)}
        context = dict(detail_context) if detail_context is not None else self._detail_context(property_id)
        if context:
            body["detailContext"] = context
        return body

    # -- search --------------------------------------------------------
    def count_properties(self, criteria: Mapping[str, Any], *,
                         preferences: Optional[Mapping[str, Any]] = None) -> CountResult:
        body = {"criteria": dict(criteria)}
        if preferences:
            body["preferences"] = dict(preferences)
        response = self._request("POST", "/home/api/v1/search/properties/count", body)
        _require(response.data, "PropertyCount")
        data = response.data
        return CountResult(
            property_count=data.get("PropertyCount"),
            unit_count=data.get("UnitCount"),
            shopping_center_count=data.get("ShoppingCenterCount"),
            space_count=data.get("SpaceCount"),
            raw=dict(data),
        )

    def search_properties(
        self,
        criteria: Mapping[str, Any],
        *,
        page_size: int = PROPERTY_PAGE_SIZE_MAX,
        page_number: int = 1,
        preferences: Optional[Mapping[str, Any]] = None,
        include_count: bool = True,
        include_pins: bool = True,
    ) -> PropertyListPage:
        assert_bounds(page_size=page_size, page_size_max=PROPERTY_PAGE_SIZE_MAX)
        if page_number < 1:
            raise ValidationError("page_number must be >= 1")
        body = {
            "criteria": dict(criteria),
            "pageSize": page_size,
            "pageNumber": page_number,
            "preferences": dict(preferences or DEFAULT_PREFERENCES),
            "alerts": {"alertedFirst": False, "alertedPropertyIds": []},
        }
        response = self._request("POST", "/home/api/v1/search/properties/list", body)
        data = response.data
        if not isinstance(data, Mapping) or not isinstance(data.get("properties"), list):
            raise SchemaDrift("search/properties/list response missing properties")
        properties = normalize_properties(
            data["properties"], endpoint="POST /home/api/v1/search/properties/list",
            observed_at=response.observed_at, capture_id=response.capture_id,
        )
        search_result = data.get("searchResult") or {}
        raw_pins = list(search_result.get("Pins") or []) if include_pins else []
        pins = normalize_pins(raw_pins)
        count = None
        if include_count:
            count = self.count_properties(criteria, preferences=preferences).property_count
        info = page_info(
            page_size=page_size, page_number=page_number,
            returned=len(properties), pins_returned=len(pins), count=count,
        )
        page = PropertyListPage(
            properties=properties, pins=pins,
            result_id=data.get("resultId"),
            count=count, page=info,
            provenance=self._record_provenance(response, ("properties", "searchResult", "resultId")),
        )
        self._remember(page)
        return page

    def get_properties_by_ids(
        self,
        ids: Sequence[int],
        *,
        preferences: Optional[Mapping[str, Any]] = None,
    ) -> PropertyBatch:
        ids = [int(i) for i in ids]
        if not ids or len(ids) > BY_IDS_MAX:
            raise ValidationError("ids must contain 1..%d values" % BY_IDS_MAX)
        body = {"ids": ids, "preferences": dict(preferences or DEFAULT_PREFERENCES)}
        response = self._request("POST", "/home/api/v1/search/properties/list/by-ids", body)
        data = response.data
        if not isinstance(data, Mapping) or not isinstance(data.get("properties"), list):
            raise SchemaDrift("list/by-ids response missing properties")
        properties = normalize_properties(
            data["properties"], endpoint="POST /home/api/v1/search/properties/list/by-ids",
            observed_at=response.observed_at, capture_id=response.capture_id,
        )
        for prop in properties:
            self._summaries[prop.property_id] = prop
        return PropertyBatch(
            properties=properties,
            result_id=data.get("resultId"),
            provenance=self._record_provenance(response, ("properties", "resultId")),
        )

    # -- bulk batch ----------------------------------------------------
    def batch(self, requests: Sequence[Request]) -> BatchResult:
        """Send up to 10 subrequests in one observed /__batch__ HTTP call.

        Response items can arrive in any order; the result aligns them to the
        caller's request order. The browser bridge adds the observed
        ``orpc-batch: buffered`` header.
        """
        if not requests or len(requests) > BATCH_MAX_SUBREQUESTS:
            raise ValidationError(
                "batch must contain 1..%d subrequests" % BATCH_MAX_SUBREQUESTS)
        payload = []
        for index, request in enumerate(requests, 1):
            item = {
                "method": request.method.upper(),
                "url": request.path,
            }
            if request.body is not None:
                item["body"] = request.body
            payload.append({
                "id": str(index), "kind": "request", "json": item,
            })
        response = self._request("POST", "/home/api/v1/__batch__", payload)
        data = response.data
        if not isinstance(data, list):
            raise SchemaDrift("__batch__ response is not a list")
        mapped: Dict[str, Any] = {}
        raw: Dict[str, Mapping[str, Any]] = {}
        for item in data:
            if not isinstance(item, Mapping):
                raise SchemaDrift("__batch__ item is not an object")
            key = str(item.get("id"))
            mapped[key] = (item.get("json") or {}).get("body")
            raw[key] = item
        expected = [str(i) for i in range(1, len(requests) + 1)]
        if any(key not in mapped for key in expected):
            raise SchemaDrift("__batch__ response missing subrequest ids")
        return BatchResult(
            status=response.status,
            items=tuple(mapped[key] for key in expected),
            raw=tuple(raw[key] for key in expected),
            provenance=self._record_provenance(response, ("__batch__",)),
        )

    # -- bulk export ---------------------------------------------------
    def export_properties(
        self,
        entity_ids: Sequence[int],
        field_ids: Sequence[str],
        *,
        file_type: int = 2,
        product_id: int = 1,
        export_mode_id: int = 1,
        product_mode: int = 11,
    ) -> ExportResult:
        """Create one supported XLSX export (observed 500-property limit)."""
        ids = [int(i) for i in entity_ids]
        if not ids or len(ids) > 500:
            raise ValidationError("export entity_ids must contain 1..500 values")
        body = {
            "entityIds": ids,
            "fieldIds": [str(f) for f in field_ids],
            "fileType": int(file_type),
            "productId": int(product_id),
            "exportModeId": int(export_mode_id),
            "productMode": int(product_mode),
        }
        response = self._request(
            "POST", "/home/api/v1/exports/create", body, binary=True)
        import base64
        try:
            content = base64.b64decode(response.text or "", validate=False)
        except Exception as exc:
            raise SchemaDrift("export response was not valid base64") from exc
        if not content.startswith(b"PK"):
            raise SchemaDrift("export response was not an XLSX zip")
        return ExportResult(
            content=content, status=response.status,
            provenance=self._record_provenance(response, ("export",)),
        )

    # -- bulk changes --------------------------------------------------
    def search_property_changes(
        self,
        criteria: Mapping[str, Any],
        *,
        from_date: str,
        page_size: int = PAGE_SIZE_MAX,
        page_number: int = 1,
        change_type: int = 0,
    ) -> BulkChangesPage:
        """Bulk list-view change feed; status is OK, NoResults, or TooMany."""
        assert_bounds(page_size=page_size)
        if page_number < 1:
            raise ValidationError("page_number must be >= 1")
        body = {
            "request": {
                "criteria": dict(criteria),
                "changeType": int(change_type),
                "fromDate": from_date,
                "pageNumber": int(page_number),
                "pageSize": int(page_size),
            },
            "alerts": {"alertedFirst": False, "alertedPropertyIds": []},
        }
        response = self._request("POST", "/home/api/v1/search/changes/list", body)
        data = response.data
        if not isinstance(data, Mapping) or "changesKeys" not in data:
            raise SchemaDrift("search/changes/list response missing changesKeys")
        search_result = data.get("searchResult") or {}
        raw_pins = list(search_result.get("Pins") or [])
        pins = normalize_pins(raw_pins)
        return BulkChangesPage(
            status=str(data.get("status") or ""),
            change_keys=tuple(str(k) for k in (data.get("changesKeys") or ())),
            changes=tuple(data.get("changesData") or ()),
            property_ids=tuple(int(i) for i in (data.get("propertyIds") or ())),
            property_count=int(data.get("PropertyCount") or 0),
            space_count=int(data.get("SpaceCount") or 0),
            pins=tuple(pins),
            result_id=data.get("resultId"),
            provenance=self._record_provenance(response, (
                "status", "changesKeys", "changesData", "propertyIds",
                "PropertyCount", "searchResult", "resultId",
            )),
        )

    # -- per-property detail ------------------------------------------
    def get_property_ownership(
        self,
        property_id: int,
        *,
        detail_context: Optional[Mapping[str, Any]] = None,
    ) -> OwnershipSnapshot:
        owners_resp = self._request("GET", "/home/api/v1/properties/%d/owners" % property_id)
        contacts_resp = self._request(
            "POST", "/home/api/v1/properties/contacts",
            self._detail_body(property_id, detail_context),
        )
        return OwnershipSnapshot(
            property_id=int(property_id),
            owners=dict(owners_resp.data or {}),
            contacts=dict(contacts_resp.data or {}),
            provenance=self._record_provenance(owners_resp, ("owners",)),
        )

    def get_property_financing(self, property_id: int) -> FinancingSnapshot:
        overview = self._request("GET", "/home/api/v1/loans/properties/%d/overview" % property_id)
        history = self._request("GET", "/home/api/v1/cmbs/properties/%d/history" % property_id)
        multi = self._request("GET", "/home/api/v1/cmbs/properties/%d/multi-loan" % property_id)
        return FinancingSnapshot(
            property_id=int(property_id),
            overview=dict(overview.data or {}),
            history=dict(history.data or {}),
            multi_loan=dict(multi.data or {}),
            provenance=self._record_provenance(overview, ("overview", "history", "multi_loan")),
        )

    def get_property_sales(
        self,
        property_id: int,
        *,
        include_prior_sales: bool = True,
        include_nearby_comparables: bool = True,
        detail_context: Optional[Mapping[str, Any]] = None,
    ) -> SalesSnapshot:
        sale = self._request(
            "POST", "/home/api/v1/properties/sale",
            self._detail_body(property_id, detail_context),
        )
        prior = self._request(
            "GET", "/home/api/v1/sale-comps/prior-sales?propertyId=%d" % property_id
        ) if include_prior_sales else None
        nearby = self._request(
            "GET", "/home/api/v1/sale-comps/nearby-comparables?propertyId=%d" % property_id
        ) if include_nearby_comparables else None
        return SalesSnapshot(
            property_id=int(property_id),
            sale=dict(sale.data or {}),
            prior_sales=dict(prior.data or {}) if prior else {},
            nearby_comparables=dict(nearby.data or {}) if nearby else {},
            provenance=self._record_provenance(sale, ("sale", "prior_sales", "nearby_comparables")),
        )

    def get_property_construction(
        self,
        property_id: int,
        *,
        detail_context: Optional[Mapping[str, Any]] = None,
    ) -> ConstructionSnapshot:
        header = self._request("GET", "/home/api/v1/properties/%d/header" % property_id)
        building = self._request(
            "POST", "/home/api/v1/properties/building", {"propertyId": int(property_id)}
        )
        unit_mix = self._request("GET", "/home/api/v1/properties/%d/unit-mix" % property_id)
        land = self._request(
            "POST", "/home/api/v1/properties/land",
            self._detail_body(property_id, detail_context),
        )
        return ConstructionSnapshot(
            property_id=int(property_id),
            header=dict(header.data or {}),
            building=dict(building.data or {}),
            unit_mix=dict(unit_mix.data or {}),
            land=dict(land.data or {}),
            provenance=self._record_provenance(header, ("header", "building", "unit_mix", "land")),
        )

    def get_property_changes(
        self,
        property_id: int,
        *,
        from_date: str = "1969-12-31",
        to_date: Optional[str] = None,
        change_type: int = 0,
        page_size: int = 20,
        page_number: int = 1,
        sort_field: str = "ChangeDate",
        sort_order: int = 1,
    ) -> ChangesPage:
        assert_bounds(page_size=page_size)
        if page_number < 1:
            raise ValidationError("page_number must be >= 1")
        to_date = to_date or datetime.now(timezone.utc).date().isoformat()
        body = {
            "propertyId": int(property_id),
            "request": {
                "changeType": int(change_type),
                "fromDate": from_date,
                "toDate": to_date,
                "sortOption": {"order": int(sort_order), "sortField": sort_field},
                "pageNumber": int(page_number),
                "pageSize": int(page_size),
            },
        }
        response = self._request("POST", "/home/api/v1/properties/changes", body)
        data = response.data
        if not isinstance(data, Mapping) or not isinstance(data.get("changes"), list):
            raise SchemaDrift("properties/changes response missing changes")
        return ChangesPage(
            property_id=int(property_id),
            status=data.get("status"),
            changes=tuple(data.get("changes") or ()),
            total_count=int(data.get("totalCount") or 0),
            change_keys=tuple(str(x) for x in (data.get("changeKeys") or ())),
            provenance=self._record_provenance(response, ("status", "changes", "totalCount", "changeKeys")),
        )

    def get_property_market_context(
        self,
        property_id: int,
        *,
        detail_context: Optional[Mapping[str, Any]] = None,
    ) -> MarketContext:
        body = self._detail_body(property_id, detail_context)
        responses = {}
        for name, path in (
            ("market_conditions", "/home/api/v1/properties/market-conditions"),
            ("demographics", "/home/api/v1/properties/demographics"),
            ("traffic", "/home/api/v1/properties/traffic"),
            ("transit", "/home/api/v1/properties/transit"),
            ("assessment", "/home/api/v1/properties/assessment"),
        ):
            payload = {"propertyId": int(property_id)} if name == "transit" else body
            responses[name] = self._request("POST", path, payload)
        first = next(iter(responses.values()))
        return MarketContext(
            property_id=int(property_id),
            market_conditions=dict(responses["market_conditions"].data or {}),
            demographics=dict(responses["demographics"].data or {}),
            traffic=dict(responses["traffic"].data or {}),
            transit=dict(responses["transit"].data or {}),
            assessment=dict(responses["assessment"].data or {}),
            provenance=self._record_provenance(first, tuple(responses)),
        )

    # -- aggregate search ---------------------------------------------
    def search_property_owners(
        self,
        criteria: Mapping[str, Any],
        *,
        page_size: int = OWNER_PAGE_SIZE_MAX,
        page_number: int = 1,
        owner_super_type: int = 0,
        sort_field: str = "NumUnits",
        sort_order: int = 1,
        product_mode: int = 11,
    ) -> OwnerSearchPage:
        assert_bounds(page_size=page_size, page_size_max=OWNER_PAGE_SIZE_MAX)
        if page_number < 1:
            raise ValidationError("page_number must be >= 1")
        body = {
            "criteria": dict(criteria),
            "pageSize": page_size,
            "pageNumber": page_number,
            "ownerSuperType": int(owner_super_type),
            "sortOption": {"Order": int(sort_order), "SortField": sort_field},
            "alerts": {"alertedFirst": False, "alertedPropertyIds": []},
            "productMode": int(product_mode),
        }
        response = self._request("POST", "/home/api/v1/search/properties/owners", body)
        data = response.data
        if not isinstance(data, Mapping) or not isinstance(data.get("formattedPropertyOwners"), list):
            raise SchemaDrift("owners response missing formattedPropertyOwners")
        return OwnerSearchPage(
            result_id=data.get("resultId"),
            status=data.get("status"),
            property_owners_count=int(data.get("propertyOwnersCount") or 0),
            property_count=int(data.get("propertyCount") or 0),
            max_page_count=int(data.get("maxPropertyOwnerPageCount") or 0),
            owners=tuple(data.get("formattedPropertyOwners") or ()),
            owner_data=tuple(data.get("propertyOwnerData") or ()),
            location_ids=tuple(data.get("locationIds") or ()),
            is_mf_owner_included=bool(data.get("isMFOwnerIncluded")),
            provenance=self._record_provenance(response, (
                "resultId", "status", "formattedPropertyOwners", "propertyOwnerData",
            )),
        )

    def search_property_sale_comps(
        self,
        property_ids: Sequence[int],
        *,
        from_date: str,
        page_size: int = SALE_COMP_PAGE_SIZE_MAX,
        page_number: int = 1,
        preferences: Optional[Mapping[str, Any]] = None,
    ) -> PropertySaleCompPage:
        """Bulk sale-comp intelligence for many subject properties in one call."""
        ids = [int(i) for i in property_ids]
        if not ids:
            raise ValidationError("property_ids must be non-empty")
        assert_bounds(page_size=page_size, page_size_max=SALE_COMP_PAGE_SIZE_MAX)
        body = {
            "propertyIds": ids,
            "pageNumber": int(page_number),
            "pageSize": int(page_size),
            "fromDate": from_date,
            "preferences": dict(preferences or DEFAULT_PREFERENCES),
        }
        response = self._request(
            "POST", "/home/api/v1/search/properties/sale-comps/by-ids", body)
        data = response.data
        if not isinstance(data, Mapping) or not isinstance(data.get("saleComps"), list):
            raise SchemaDrift("property sale comps response missing saleComps")
        return PropertySaleCompPage(
            result_id=data.get("resultId"),
            status=data.get("status"),
            sale_comp_key_ids=tuple(int(i) for i in (data.get("saleCompKeyIds") or ())),
            sale_comps=tuple(data.get("saleComps") or ()),
            sale_comp_count=int(data.get("saleCompCount") or 0),
            provenance=self._record_provenance(response, (
                "status", "saleCompKeyIds", "saleComps", "saleCompCount",
            )),
        )

    def search_sale_comps(
        self,
        criteria: Mapping[str, Any],
        *,
        page_size: int = PAGE_SIZE_MAX,
        page_number: int = 1,
        preferences: Optional[Mapping[str, Any]] = None,
        include_counts: bool = True,
    ) -> SaleCompSearchPage:
        assert_bounds(page_size=page_size, page_size_max=SALE_COMP_PAGE_SIZE_MAX)
        if page_number < 1:
            raise ValidationError("page_number must be >= 1")
        body = {
            "criteria": dict(criteria),
            "preferences": dict(preferences or DEFAULT_PREFERENCES),
            "pageSize": page_size,
            "pageNumber": page_number,
        }
        response = self._request("POST", "/home/api/v1/search/sale-comps/placards", body)
        data = response.data
        if not isinstance(data, Mapping) or not isinstance(data.get("placards"), list):
            raise SchemaDrift("sale-comps/placards response missing placards")
        search_result = data.get("searchResult") or {}
        pins = normalize_pins(search_result.get("Pins") or [])
        counts = None
        if include_counts:
            count_resp = self._request(
                "POST", "/home/api/v1/search/sale-comps/counts",
                {"criteria": dict(criteria)},
            )
            counts = dict(count_resp.data)
        return SaleCompSearchPage(
            placards=tuple(data.get("placards") or ()),
            pins=pins,
            counts=counts,
            search_result=dict(search_result),
            page=page_info(
                page_size=page_size, page_number=page_number,
                returned=len(data.get("placards") or []), pins_returned=len(pins),
                count=(counts or {}).get("EntityCount"),
            ),
            provenance=self._record_provenance(response, ("placards", "searchResult")),
        )

    def get_sale_comps_by_key_ids(
        self,
        ids: Sequence[int],
        *,
        preferences: Optional[Mapping[str, Any]] = None,
    ) -> SaleCompListPage:
        ids = [int(i) for i in ids]
        if not ids or len(ids) > BY_IDS_MAX:
            raise ValidationError("ids must contain 1..%d values" % BY_IDS_MAX)
        prefs = dict(preferences or DEFAULT_PREFERENCES)
        prefs.setdefault("ChildCompMode", True)
        response = self._request(
            "POST", "/home/api/v1/search/sale-comps/list/by-key-ids",
            {"ids": ids, "preferences": prefs},
        )
        data = response.data
        if not isinstance(data, Mapping) or not isinstance(data.get("saleComps"), list):
            raise SchemaDrift("sale-comps list response missing saleComps")
        return SaleCompListPage(
            sale_comps=tuple(data.get("saleComps") or ()),
            result_id=data.get("resultId"),
            provenance=self._record_provenance(response, ("saleComps", "resultId")),
        )

    def search_sale_comp_companies(
        self,
        criteria: Mapping[str, Any],
        *,
        association_type: int = 1,
        page_size: int = PAGE_SIZE_MAX,
        page_number: int = 1,
        sort_field: str = "SaleValue",
        sort_order: int = 1,
        preferences: Optional[Mapping[str, Any]] = None,
    ) -> CompanySearchPage:
        assert_bounds(page_size=page_size)
        if page_number < 1:
            raise ValidationError("page_number must be >= 1")
        criteria = deep_merge(criteria, {"SortOptions": [
            {"SortField": sort_field, "Order": int(sort_order)}
        ]})
        body = {
            "criteria": dict(criteria),
            "pageSize": page_size,
            "pageNumber": page_number,
            "preferences": dict(preferences or DEFAULT_PREFERENCES),
            "associationType": int(association_type),
        }
        response = self._request("POST", "/home/api/v1/search/sale-comps/companies", body)
        data = response.data
        if not isinstance(data, Mapping) or not isinstance(data.get("companies"), list):
            raise SchemaDrift("sale-comps/companies response missing companies")
        return CompanySearchPage(
            companies=tuple(data.get("companies") or ()),
            company_pins=tuple(data.get("companyPins") or ()),
            result_id=data.get("resultId"),
            provenance=self._record_provenance(response, ("companies", "companyPins", "resultId")),
        )

    def get_geo_hierarchy(self, product_id: int = 1) -> GeoHierarchy:
        parts = {}
        for name in ("continents", "countries", "subcontinents"):
            response = self._request(
                "GET", "/home/api/v1/search/geo/%s?productId=%d" % (name, product_id)
            )
            data = response.data
            if not isinstance(data, Mapping) or not isinstance(data.get("Items"), list):
                raise SchemaDrift("geo/%s response missing Items" % name)
            parts[name] = (response, data)
        first = parts["continents"][0]
        return GeoHierarchy(
            continents=tuple(parts["continents"][1].get("Items") or ()),
            countries=tuple(parts["countries"][1].get("Items") or ()),
            subcontinents=tuple(parts["subcontinents"][1].get("Items") or ()),
            provenance=self._record_provenance(first, ("continents", "countries", "subcontinents")),
        )
