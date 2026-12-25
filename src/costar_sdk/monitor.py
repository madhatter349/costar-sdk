"""Incremental monitoring primitives: plan new/stale ids, diff observations."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

from .history import ChangeSet, diff_properties, new_change_set
from .models import PropertySummary
from .provenance import isoformat, parse_datetime, utcnow
from .normalize import normalize_property


@dataclass(frozen=True)
class MonitorPlan:
    new_ids: Tuple[int, ...]
    missing_ids: Tuple[int, ...]
    stale_ids: Tuple[int, ...]
    known_count: int

    @property
    def fetch_ids(self) -> Tuple[int, ...]:
        return tuple(dict.fromkeys(self.new_ids + self.stale_ids))

    def to_dict(self) -> dict:
        return {
            "new_ids": list(self.new_ids),
            "missing_ids": list(self.missing_ids),
            "stale_ids": list(self.stale_ids),
            "fetch_ids": list(self.fetch_ids),
            "known_count": self.known_count,
        }


@dataclass(frozen=True)
class MonitorOutcome:
    kind: str
    change_set: Optional[ChangeSet]
    property: PropertySummary

    def to_dict(self) -> dict:
        return {
            "kind": self.kind,
            "change_set": self.change_set.to_dict() if self.change_set else None,
            "property_id": self.property.property_id,
            "address": self.property.display_name,
        }


class Monitor:
    """Incremental property state with no network side effects.

    A search gives the membership/pins. New ids and ids older than max_age are
    the only ones that need hydration; existing ids are diffed when re-observed.
    """

    def __init__(
        self,
        known: Optional[Mapping[int, PropertySummary]] = None,
        last_seen: Optional[Mapping[int, datetime]] = None,
    ):
        self.known: Dict[int, PropertySummary] = dict(known or {})
        self.last_seen: Dict[int, datetime] = dict(last_seen or {})

    def plan(
        self,
        observed_ids: Iterable[int],
        *,
        complete: bool = True,
        max_age_seconds: Optional[float] = None,
        now: Optional[datetime] = None,
    ) -> MonitorPlan:
        now = now or utcnow()
        ids = [int(i) for i in observed_ids]
        id_set = set(ids)
        new_ids = tuple(i for i in ids if i not in self.known)
        missing = tuple(i for i in self.known if i not in id_set) if complete else ()
        stale = []
        if max_age_seconds is not None:
            cutoff = now - timedelta(seconds=max_age_seconds)
            for pid in ids:
                if pid not in self.known:
                    continue
                seen = self.last_seen.get(pid)
                if seen is None:
                    stale.append(pid)
                    continue
                if seen.tzinfo is None:
                    seen = seen.replace(tzinfo=timezone.utc)
                if seen < cutoff:
                    stale.append(pid)
        return MonitorPlan(
            new_ids=tuple(dict.fromkeys(new_ids)),
            missing_ids=missing,
            stale_ids=tuple(dict.fromkeys(stale)),
            known_count=len(self.known),
        )

    def observe(
        self,
        prop: PropertySummary,
        *,
        now: Optional[datetime] = None,
    ) -> MonitorOutcome:
        now = now or utcnow()
        previous = self.known.get(prop.property_id)
        self.known[prop.property_id] = prop
        self.last_seen[prop.property_id] = (
            prop.provenance.observed_at if prop.provenance else now
        )
        if previous is None:
            return MonitorOutcome("new", new_change_set(prop), prop)
        change_set = diff_properties(previous, prop, observed_at=now)
        kind = "changed" if change_set.changed else "unchanged"
        return MonitorOutcome(kind, change_set if change_set.changed else None, prop)

    def ingest(
        self,
        properties: Iterable[PropertySummary],
        *,
        now: Optional[datetime] = None,
    ) -> List[MonitorOutcome]:
        return [self.observe(p, now=now) for p in properties]

    def remove_missing(self, ids: Iterable[int]) -> Tuple[int, ...]:
        removed = tuple(i for i in ids if i in self.known)
        for pid in removed:
            self.known.pop(pid, None)
            self.last_seen.pop(pid, None)
        return removed

    def state(self) -> dict:
        return {
            "known_count": len(self.known),
            "known_ids": sorted(self.known),
            "last_seen": {
                str(pid): isoformat(ts) for pid, ts in sorted(self.last_seen.items())
            },
        }

    def to_dict(self) -> dict:
        """Full serializable state: raw rows + observation timestamps."""
        known = {}
        for pid, prop in sorted(self.known.items()):
            prov = prop.provenance
            known[str(pid)] = {
                "raw": dict(prop.raw),
                "observed_at": isoformat(prov.observed_at) if prov else isoformat(self.last_seen.get(pid) or utcnow()),
                "capture_id": prov.capture_id if prov else None,
                "source": prov.source if prov else "web_api_v1",
                "endpoint": prov.endpoint if prov else "POST /home/api/v1/search/properties/list",
            }
        return {
            "version": 1,
            "known": known,
            "last_seen": {str(pid): isoformat(ts) for pid, ts in sorted(self.last_seen.items())},
        }

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "Monitor":
        known = {}
        last_seen = {}
        for pid, item in (data.get("known") or {}).items():
            raw = item.get("raw") or {}
            observed_at = parse_datetime(item.get("observed_at")) or utcnow()
            prop = normalize_property(
                raw, source=item.get("source") or "web_api_v1",
                endpoint=item.get("endpoint") or "POST /home/api/v1/search/properties/list",
                observed_at=observed_at, capture_id=item.get("capture_id"),
            )
            known[int(pid)] = prop
            last_seen[int(pid)] = observed_at
        for pid, ts in (data.get("last_seen") or {}).items():
            parsed = parse_datetime(ts)
            if parsed is not None:
                last_seen[int(pid)] = parsed
        return cls(known=known, last_seen=last_seen)
