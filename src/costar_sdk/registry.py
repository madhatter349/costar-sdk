"""Loader and query surface for the authoritative capability registry."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Union


ROOT = Path(__file__).resolve().parents[2]
REGISTRY_PATH = ROOT / "data" / "capability_registry.json"


class CapabilityRegistry:
    def __init__(self, path: Union[str, Path] = REGISTRY_PATH):
        self.path = Path(path)
        self.data = json.loads(self.path.read_text())
        self._entries = self.data["entries"]
        self._by_id = {e["id"]: e for e in self._entries}
        self._by_endpoint = {
            (e["method"], e["path"]): e for e in self._entries
        }

    def __len__(self) -> int:
        return len(self._entries)

    def entries(self) -> List[dict]:
        return list(self._entries)

    def get(self, capability_id: str) -> dict:
        return self._by_id[capability_id]

    def endpoint(self, method: str, path: str) -> Optional[dict]:
        return self._by_endpoint.get((method.upper(), path))

    def is_observed(self, method: str, path: str) -> bool:
        entry = self.endpoint(method, path)
        return bool(entry and entry["observed_in_capture"])

    def by_classification(self, classification: str) -> List[dict]:
        return [e for e in self._entries if e["classification"] == classification]

    def by_category(self, category: str) -> List[dict]:
        return [e for e in self._entries if e["category"] == category]

    def by_availability(self, availability: str) -> List[dict]:
        return [e for e in self._entries if e["availability"] == availability]

    def search(self, text: str) -> List[dict]:
        needle = text.lower().strip()
        if not needle:
            return []
        return [
            e for e in self._entries
            if needle in e["path"].lower()
            or needle in e["category"].lower()
            or needle in e["feature"].lower()
        ]

    def counts(self) -> Dict[str, Any]:
        return {
            "total": len(self._entries),
            "classification": dict(Counter(e["classification"] for e in self._entries)),
            "availability": dict(Counter(e["availability"] for e in self._entries)),
            "categories": dict(Counter(e["category"] for e in self._entries)),
        }

    def verify(self) -> List[str]:
        errors = []
        if len(self._entries) != self.data["source"]["surface_definition_count"]:
            errors.append("entry count does not match source definition count")
        if len(self._by_id) != len(self._entries):
            errors.append("duplicate capability ids")
        expected = sum(self.data["classification_counts"].values())
        if expected != len(self._entries):
            errors.append("classification counts do not sum to entries")
        if len(self._by_endpoint) != len(self._entries):
            errors.append("duplicate method/path definitions")
        return errors
