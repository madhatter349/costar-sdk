"""Deterministic field-level change detection and history rows."""

from __future__ import annotations

import dataclasses
import json
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Iterable, List, Mapping, Optional, Sequence, Tuple

from .models import PropertySummary
from .provenance import isoformat, utcnow


def _value(value: Any) -> Any:
    if dataclasses.is_dataclass(value):
        return dataclasses.asdict(value)
    if isinstance(value, tuple):
        return [_value(v) for v in value]
    if isinstance(value, list):
        return [_value(v) for v in value]
    if isinstance(value, Mapping):
        return {str(k): _value(v) for k, v in value.items()}
    return value


def stable(value: Any) -> str:
    return json.dumps(_value(value), sort_keys=True, separators=(",", ":"), default=str)


@dataclass(frozen=True)
class FieldChange:
    field: str
    old: Any
    new: Any
    source: str = "web_api_v1"
    endpoint: Optional[str] = None
    observed_at: Optional[datetime] = None

    def to_row(self, run_id: str, property_id: Any) -> dict:
        return {
            "run_id": run_id,
            "observed_at": isoformat(self.observed_at) if self.observed_at else None,
            "property_id": str(property_id),
            "field": self.field,
            "old": _stringify(self.old),
            "new": _stringify(self.new),
            "layer": "canonical",
            "source": self.source,
        }

    def to_dict(self) -> dict:
        return {
            "field": self.field,
            "old": _value(self.old),
            "new": _value(self.new),
            "source": self.source,
            "endpoint": self.endpoint,
            "observed_at": isoformat(self.observed_at),
        }


@dataclass(frozen=True)
class ChangeSet:
    property_id: int
    observed_at: datetime
    changes: Tuple[FieldChange, ...]
    kind: str = "changed"
    address: Optional[str] = None
    previous_observed_at: Optional[datetime] = None

    @property
    def changed(self) -> bool:
        return bool(self.changes)

    @property
    def fields(self) -> Tuple[str, ...]:
        return tuple(c.field for c in self.changes)

    def to_rows(self, run_id: str) -> List[dict]:
        return [c.to_row(run_id, self.property_id) for c in self.changes]

    def to_dict(self) -> dict:
        return {
            "property_id": self.property_id,
            "observed_at": isoformat(self.observed_at),
            "kind": self.kind,
            "address": self.address,
            "previous_observed_at": isoformat(self.previous_observed_at),
            "changes": [c.to_dict() for c in self.changes],
        }


def _stringify(value: Any) -> Optional[str]:
    if value is None:
        return None
    if isinstance(value, (dict, list, tuple)):
        return json.dumps(_value(value), sort_keys=True)
    return str(value)


def diff_properties(
    before: PropertySummary,
    after: PropertySummary,
    *,
    fields: Optional[Sequence[str]] = None,
    observed_at: Optional[datetime] = None,
) -> ChangeSet:
    """Compare canonical fields only; raw payload/provenance never cause noise."""
    names = fields or [
        f.name for f in dataclasses.fields(PropertySummary)
        if f.name not in ("raw", "provenance")
    ]
    changes = []
    for name in names:
        old = getattr(before, name)
        new = getattr(after, name)
        if stable(old) == stable(new):
            continue
        provenance = after.provenance.field(name) if after.provenance else None
        changes.append(FieldChange(
            field=name,
            old=old,
            new=new,
            source=provenance.source if provenance else "web_api_v1",
            endpoint=provenance.endpoint if provenance else (
                after.provenance.endpoint if after.provenance else None
            ),
            observed_at=observed_at or (provenance.observed_at if provenance else after.provenance.observed_at if after.provenance else utcnow()),
        ))
    return ChangeSet(
        property_id=after.property_id,
        observed_at=observed_at or (after.provenance.observed_at if after.provenance else utcnow()),
        changes=tuple(changes),
        kind="changed" if changes else "unchanged",
        address=after.display_name,
        previous_observed_at=before.provenance.observed_at if before.provenance else None,
    )


def new_change_set(prop: PropertySummary) -> ChangeSet:
    observed_at = prop.provenance.observed_at if prop.provenance else utcnow()
    return ChangeSet(
        property_id=prop.property_id,
        observed_at=observed_at,
        changes=(FieldChange(
            field="new", old=None, new=prop.display_name,
            source="web_api_v1", endpoint="coverage", observed_at=observed_at,
        ),),
        kind="new",
        address=prop.display_name,
    )


class HistoryLog:
    """In-memory ordered history; persistence belongs to the host store."""

    def __init__(self) -> None:
        self._sets: List[ChangeSet] = []

    def append(self, change_set: ChangeSet) -> None:
        self._sets.append(change_set)

    def __len__(self) -> int:
        return len(self._sets)

    def timeline(self, property_id: int, limit: int = 50) -> List[dict]:
        rows = [
            c.to_dict() for s in reversed(self._sets)
            if s.property_id == property_id for c in s.changes
        ]
        return rows[:limit]

    def changesets(self, property_id: Optional[int] = None) -> List[ChangeSet]:
        return [
            s for s in self._sets
            if property_id is None or s.property_id == property_id
        ]

    def rows(self, run_id: str) -> List[dict]:
        return [row for s in self._sets for row in s.to_rows(run_id)]


def rows_for_history_db(change_sets: Iterable[ChangeSet], run_id: str) -> List[dict]:
    """Rows matching the canonical pipeline.history.changes columns."""
    return [row for s in change_sets for row in s.to_rows(run_id)]
