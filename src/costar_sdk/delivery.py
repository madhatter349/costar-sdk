"""Pure Hub + WhatsApp delivery payloads for a ChangeSet list.

No network calls live here. The host decides whether to send; the SDK never
sends email and never claims a delivery succeeded without a caller result.
"""

from __future__ import annotations

import json
from typing import Any, Dict, Iterable, List, Optional, Sequence

from .history import ChangeSet
from .provenance import isoformat


MAX_WHATSAPP_CHARS = 3400

# Fields that change the origination thesis first: ownership, financing, sale,
# construction, delivery, units and building facts. Rent/occupancy/space churn
# stays in the same alert but is ordered after these when space is tight.
ALERT_PRIORITY_FIELDS = frozenset({
    "removed", "true_owner", "recorded_owner", "property_manager",
    "developer_name", "loan_type", "origination_amount", "origination_date",
    "originator", "maturity_date", "interest_rate", "interest_rate_type",
    "sale_status", "sale_price", "last_sale_price", "last_sale_date",
    "sale_method", "sales_company", "construction_status",
    "construction_begin_date", "month_built", "year_built",
    "year_built_renovated", "units", "building_status", "building_class",
    "stories", "land_acres",
})


def has_high_signal(change_sets: Sequence[ChangeSet]) -> bool:
    """True when the set contains a new/removed property or a priority field.

    Rent, occupancy and availability churn stays in the Hub feed but does not
    wake the phone on its own.
    """
    for item in change_sets:
        if item.kind in ("new", "removed"):
            return True
        if any(change.field in ALERT_PRIORITY_FIELDS for change in item.changes):
            return True
    return False


def _alert_rank(item: ChangeSet) -> tuple:
    """New properties first, then high-signal field changes, then the rest."""
    if item.kind == "new":
        return (0, 0, 0)
    fields = {change.field for change in item.changes}
    high = sum(1 for field in fields if field in ALERT_PRIORITY_FIELDS)
    return (0 if high else 1, -high, -len(fields))


def property_link(property_id: Any) -> str:
    return "https://product.costar.com/redir/Default.aspx?ProductMode=Property&eid=%s" % property_id


def _short(value: Any, limit: int = 28) -> str:
    if value is None:
        return "∅"
    text = str(value)
    return text if len(text) <= limit else text[:limit - 1] + "…"


def _address(change_set: ChangeSet) -> str:
    return change_set.address or str(change_set.property_id)


def whatsapp_message(
    change_sets: Sequence[ChangeSet],
    *,
    subject: str = "CoStar change",
    max_chars: int = MAX_WHATSAPP_CHARS,
) -> str:
    """Phone-readable alert; no email, no side effects."""
    lines = ["*%s*" % subject]
    if not change_sets:
        lines.append("No property changes.")
        return "\n".join(lines)
    ordered = sorted(change_sets, key=lambda item: (_alert_rank(item), item.property_id))
    for item in ordered[:8]:
        if item.kind == "new":
            lines.append("• 🆕 *%s*" % _address(item))
            lines.append("   %s" % property_link(item.property_id))
            continue
        lines.append("• *%s*" % _address(item))
        for change in item.changes[:6]:
            lines.append("   %s: %s → %s" % (
                change.field, _short(change.old), _short(change.new),
            ))
        lines.append("   %s" % property_link(item.property_id))
    if len(change_sets) > 8:
        lines.append("… +%d more properties" % (len(change_sets) - 8))
    text = "\n".join(lines)
    if len(text) > max_chars:
        text = text[:max_chars - 20] + "\n… (truncated)"
    return text


def hub_events(change_sets: Iterable[ChangeSet]) -> List[dict]:
    """Events matching the Hub /api/intel activity shape."""
    events = []
    for item in change_sets:
        at = isoformat(item.observed_at)
        if item.kind == "new" and not item.changes:
            events.append({
                "at": at,
                "property_id": str(item.property_id),
                "field": "new",
                "old": None,
                "new": _address(item),
                "layer": "canonical",
                "source": "web_api_v1",
            })
            continue
        for change in item.changes:
            events.append({
                "at": isoformat(change.observed_at) or at,
                "property_id": str(item.property_id),
                "field": change.field,
                "old": _json_value(change.old),
                "new": _json_value(change.new),
                "layer": "canonical",
                "source": change.source,
                "endpoint": change.endpoint,
            })
    return events


def _json_value(value: Any) -> Any:
    if isinstance(value, (dict, list, tuple)):
        return json.loads(json.dumps(value, default=str))
    return value


def delivery_bundle(
    change_sets: Sequence[ChangeSet],
    *,
    subject: str = "CoStar change",
) -> dict:
    return {
        "whatsapp_text": whatsapp_message(change_sets, subject=subject),
        "hub_events": hub_events(change_sets),
        "counts": {
            "properties": len(change_sets),
            "events": len(hub_events(change_sets)),
        },
    }
