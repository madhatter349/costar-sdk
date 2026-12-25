"""Field-level provenance and freshness for CoStar observations."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Iterable, Mapping, Optional


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def parse_datetime(value: Any) -> Optional[datetime]:
    if value is None or isinstance(value, datetime):
        return value
    text = str(value).strip()
    if not text:
        return None
    try:
        parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def isoformat(value: Optional[datetime]) -> Optional[str]:
    if value is None:
        return None
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


@dataclass(frozen=True)
class FieldProvenance:
    """Where one canonical field came from, and when."""

    field: str
    source: str
    endpoint: str
    method: str
    observed_at: datetime
    capture_id: Optional[str] = None
    raw_field: Optional[str] = None

    def age_seconds(self, now: Optional[datetime] = None) -> float:
        now = now or utcnow()
        if self.observed_at.tzinfo is None:
            then = self.observed_at.replace(tzinfo=timezone.utc)
        else:
            then = self.observed_at
        return max(0.0, (now - then).total_seconds())

    def is_fresh(self, ttl_seconds: float, now: Optional[datetime] = None) -> bool:
        return self.age_seconds(now) <= ttl_seconds

    def to_dict(self) -> dict:
        return {
            "field": self.field,
            "source": self.source,
            "endpoint": self.endpoint,
            "method": self.method,
            "observed_at": isoformat(self.observed_at),
            "capture_id": self.capture_id,
            "raw_field": self.raw_field,
        }


@dataclass(frozen=True)
class RecordProvenance:
    """A provenance map plus the record-level observation context."""

    source: str
    endpoint: str
    method: str
    observed_at: datetime
    capture_id: Optional[str] = None
    fields: Mapping[str, FieldProvenance] = field(default_factory=dict)

    def field(self, name: str) -> Optional[FieldProvenance]:
        return self.fields.get(name)

    def age_seconds(self, now: Optional[datetime] = None) -> float:
        now = now or utcnow()
        then = self.observed_at
        if then.tzinfo is None:
            then = then.replace(tzinfo=timezone.utc)
        return max(0.0, (now - then).total_seconds())

    def to_dict(self) -> dict:
        return {
            "source": self.source,
            "endpoint": self.endpoint,
            "method": self.method,
            "observed_at": isoformat(self.observed_at),
            "capture_id": self.capture_id,
            "fields": {k: v.to_dict() for k, v in sorted(self.fields.items())},
        }


def field_provenance(
    *,
    fields: Iterable[str],
    source: str,
    endpoint: str,
    method: str,
    observed_at: datetime,
    capture_id: Optional[str] = None,
    raw_fields: Optional[Mapping[str, str]] = None,
) -> Dict[str, FieldProvenance]:
    raw_fields = raw_fields or {}
    return {
        name: FieldProvenance(
            field=name,
            source=source,
            endpoint=endpoint,
            method=method,
            observed_at=observed_at,
            capture_id=capture_id,
            raw_field=raw_fields.get(name),
        )
        for name in fields
    }


def merge_provenance(*maps: Mapping[str, FieldProvenance]) -> Dict[str, FieldProvenance]:
    """Merge field maps, letting later observations replace earlier ones."""
    out: Dict[str, FieldProvenance] = {}
    for item in maps:
        out.update(item)
    return out


@dataclass(frozen=True)
class FreshnessPolicy:
    """TTL by canonical field prefix; no freshness policy is a hidden default."""

    default_ttl_seconds: float = 24 * 3600
    overrides: Mapping[str, float] = field(default_factory=dict)

    def ttl_for(self, field_name: str) -> float:
        if field_name in self.overrides:
            return self.overrides[field_name]
        prefix = field_name.split(".", 1)[0]
        return self.overrides.get(prefix, self.default_ttl_seconds)

    def is_fresh(self, meta: FieldProvenance, now: Optional[datetime] = None) -> bool:
        return meta.is_fresh(self.ttl_for(meta.field), now)

    def stale_fields(
        self,
        provenance: RecordProvenance,
        now: Optional[datetime] = None,
    ) -> tuple:
        return tuple(
            name for name, meta in provenance.fields.items()
            if not self.is_fresh(meta, now)
        )


def age_text(seconds: Optional[float]) -> str:
    if seconds is None:
        return "unknown"
    seconds = max(0, int(seconds))
    if seconds < 60:
        return "%ss" % seconds
    if seconds < 3600:
        return "%sm" % (seconds // 60)
    if seconds < 86400:
        return "%.1fh" % (seconds / 3600)
    return "%.1fd" % (seconds / 86400)
