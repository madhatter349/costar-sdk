"""CoStar SDK — one shared read-only contract for monitoring, MCP and delivery."""

from .cache import CacheEntry, TTLCache, cache_key
from .client import CoStarClient
from .criteria import (
    DEFAULT_PREFERENCES,
    bounding_box,
    criteria_hash,
    deep_merge,
    geography_filter,
    postcode_filter,
    preferences,
    property_criteria,
    sale_comp_criteria,
)
from .delivery import (
    MAX_WHATSAPP_CHARS,
    delivery_bundle,
    has_high_signal,
    hub_events,
    property_link,
    whatsapp_message,
)
from .errors import (
    AccessRefused,
    AuthRequired,
    BridgeUnavailable,
    CoStarError,
    NotFound,
    NotSupported,
    RateLimited,
    SchemaDrift,
    UpstreamError,
    ValidationError,
    error_for_status,
)
from .history import (
    ChangeSet,
    FieldChange,
    HistoryLog,
    diff_properties,
    new_change_set,
    rows_for_history_db,
    stable,
)
from .models import (
    BatchResult,
    BulkChangesPage,
    ChangesPage,
    CompanySearchPage,
    ConstructionSnapshot,
    ExportResult,
    CountResult,
    FinancingSnapshot,
    GeoHierarchy,
    MarketContext,
    OwnerRef,
    OwnerSearchPage,
    OwnershipSnapshot,
    Pin,
    PropertyBatch,
    PropertySaleCompPage,
    PropertyListPage,
    PropertySummary,
    SaleCompListPage,
    SaleCompSearchPage,
    SalesSnapshot,
)
from .monitor import Monitor, MonitorOutcome, MonitorPlan
from .normalize import PROPERTY_FIELD_MAP, normalize_pin, normalize_property
from .pagination import (
    BATCH_MAX_SUBREQUESTS,
    BY_IDS_MAX,
    EXPORT_LIMIT,
    OWNER_PAGE_SIZE_MAX,
    PAGE_SIZE_MAX,
    PINS_CAP,
    PROPERTY_PAGE_SIZE_MAX,
    SALE_COMP_PAGE_SIZE_MAX,
    PageInfo,
    assert_bounds,
    by_ids_for_page,
    chunks,
    needs_partition,
    page_info,
    pin_saturated,
)
from .provenance import (
    FieldProvenance,
    FreshnessPolicy,
    RecordProvenance,
    age_text,
    field_provenance,
    isoformat,
    merge_provenance,
    parse_datetime,
    utcnow,
)
from .registry import CapabilityRegistry, REGISTRY_PATH
from .xlsx import parse_xlsx
from .transport import (
    BridgeTransport,
    FixtureTransport,
    RecordingTransport,
    Request,
    Response,
    Transport,
)

__version__ = "0.2.0"

__all__ = [
    "CoStarClient", "CapabilityRegistry", "REGISTRY_PATH", "BridgeTransport",
    "FixtureTransport", "RecordingTransport", "Request", "Response",
    "PropertySummary", "PropertyListPage", "PropertyBatch", "CountResult",
    "OwnerRef", "Pin", "Monitor", "MonitorPlan", "MonitorOutcome",
    "ChangeSet", "FieldChange", "diff_properties", "HistoryLog",
    "BatchResult", "BulkChangesPage", "ExportResult", "parse_xlsx", "PropertySaleCompPage",
    "FieldProvenance", "RecordProvenance", "FreshnessPolicy",
    "whatsapp_message", "hub_events", "delivery_bundle", "has_high_signal",
]
