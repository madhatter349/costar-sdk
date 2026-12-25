"""Small, deterministic TTL cache keyed by logical CoStar requests."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional

from .provenance import isoformat, parse_datetime, utcnow


def cache_key(method: str, path: str, body: Any = None) -> str:
    text = json.dumps({"method": method.upper(), "path": path, "body": body},
                      sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(text.encode()).hexdigest()


@dataclass(frozen=True)
class CacheEntry:
    key: str
    value: Any
    observed_at: datetime
    endpoint: str
    source: str = "web_api_v1"
    capture_id: Optional[str] = None

    def is_fresh(self, now: Optional[datetime] = None, ttl_seconds: float = 3600) -> bool:
        now = now or utcnow()
        then = self.observed_at
        if then.tzinfo is None:
            then = then.replace(tzinfo=timezone.utc)
        return (now - then).total_seconds() <= ttl_seconds

    def to_dict(self) -> dict:
        return {
            "key": self.key,
            "value": self.value,
            "observed_at": isoformat(self.observed_at),
            "endpoint": self.endpoint,
            "source": self.source,
            "capture_id": self.capture_id,
        }


class TTLCache:
    """In-memory read-through cache; never hides a 403 or writes back on error."""

    def __init__(self, ttl_seconds: float = 3600, max_entries: int = 256):
        self.ttl_seconds = ttl_seconds
        self.max_entries = max_entries
        self._data: Dict[str, CacheEntry] = {}
        self.hits = 0
        self.misses = 0
        self.stale = 0

    def get(self, key: str, now: Optional[datetime] = None) -> Optional[CacheEntry]:
        entry = self._data.get(key)
        if entry is None:
            self.misses += 1
            return None
        if not entry.is_fresh(now, self.ttl_seconds):
            self.stale += 1
            self._data.pop(key, None)
            return None
        self.hits += 1
        return entry

    def set(self, key: str, value: Any, *, endpoint: str,
            observed_at: Optional[datetime] = None,
            source: str = "web_api_v1",
            capture_id: Optional[str] = None) -> CacheEntry:
        entry = CacheEntry(
            key=key,
            value=value,
            observed_at=observed_at or utcnow(),
            endpoint=endpoint,
            source=source,
            capture_id=capture_id,
        )
        if len(self._data) >= self.max_entries and key not in self._data:
            oldest = min(self._data, key=lambda k: self._data[k].observed_at)
            self._data.pop(oldest, None)
        self._data[key] = entry
        return entry

    def invalidate(self, key: Optional[str] = None) -> None:
        if key is None:
            self._data.clear()
        else:
            self._data.pop(key, None)

    def __len__(self) -> int:
        return len(self._data)

    def stats(self) -> dict:
        return {
            "entries": len(self._data),
            "hits": self.hits,
            "misses": self.misses,
            "stale": self.stale,
            "ttl_seconds": self.ttl_seconds,
        }
