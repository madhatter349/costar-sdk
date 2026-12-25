#!/usr/bin/env python3
"""Build the authoritative capability registry from the captured API surface.

The registry is deliberately conservative: every one of the 592 captured
client definitions gets a classification, but only definitions exercised by a
capture are called observed/verified. UI-reachable categories are marked
available-through-normal-application; no unobserved endpoint is called verified.
"""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SURFACE = ROOT / "data" / "evidence" / "api_client_surface.json"
OUT = ROOT / "data" / "capability_registry.json"

# Categories with direct evidence in the captured authenticated UI: the
# Properties/Sales/Leasing/News/Public Record navigation, the search tabs and
# view switchers, Save/Reports/Export toolbar, loan filters, etc.
NORMAL_APP = {
    "search", "properties", "users", "sale-comps", "for-sale", "saved-searches",
    "analytics", "news", "exports", "cmbs", "lease-comps", "comps", "funds",
    "loans", "surveys", "report-wrangler", "favorites", "spaces", "ref-data",
    "parcels",
}
# Internal/maintenance or region-limited surfaces. They are client-defined but
# not part of the general read-only property intelligence path.
RESTRICTED = {"admin", "gateway", "public-record-uk"}

FEATURE = {
    "admin": "Maintenance / cache",
    "analytics": "Market analytics",
    "attachments": "Attachments and documents",
    "brokers": "Broker locations",
    "cmbs": "CMBS and loan performance",
    "comps": "Comparable-property research",
    "currency": "Currency reference",
    "email": "Email recipient suggestions",
    "events": "Client telemetry",
    "exports": "Supported exports",
    "favorites": "Favorites",
    "for-sale": "For-sale listings",
    "funds": "Funds and portfolio intelligence",
    "gateway": "Gateway / internal",
    "lease-comps": "Lease comps",
    "loans": "Financing and loan detail",
    "location-filter-preferences": "Location-filter preferences",
    "lookups": "Lookups and typeahead",
    "maps": "Map analytics",
    "news": "News and market intelligence",
    "parcels": "Parcels and public record",
    "postal-codes": "Postal-code bounds",
    "properties": "Property detail",
    "public-record-uk": "UK public record",
    "ref-data": "Reference data",
    "report-wrangler": "Report builder",
    "sale-comps": "Sale comps and transactions",
    "saved-searches": "Saved searches and alerts",
    "search": "Search, filters and pagination",
    "space-confirmations": "Space availability confirmations",
    "spaces": "Space and leasing inventory",
    "surveys": "Saved surveys",
    "users": "User layouts, preferences and contacts",
}


def classify(entry):
    if entry["observed_in_capture"]:
        return "observed_verified"
    if entry["category"] in RESTRICTED:
        return "restricted_or_unsupported"
    if entry["category"] in NORMAL_APP:
        return "available_through_normal_application"
    return "declared_unverified"


def availability(category):
    if category in ("admin", "gateway"):
        return "internal"
    if category == "public-record-uk":
        return "region_limited"
    if category in NORMAL_APP:
        return "normal_application"
    return "unknown"


def main():
    surface = json.loads(SURFACE.read_text())
    entries = []
    for endpoint in surface["endpoints"]:
        classification = classify(endpoint)
        entry = {
            "id": f"web_api_v1:{endpoint['method']}:{endpoint['path']}",
            "plane": "web_api_v1",
            "method": endpoint["method"],
            "path": endpoint["path"],
            "category": endpoint["category"],
            "feature": FEATURE.get(endpoint["category"], endpoint["category"]),
            "classification": classification,
            "verification": "verified" if endpoint["observed_in_capture"] else "unverified",
            "observed_in_capture": endpoint["observed_in_capture"],
            "observed_request_count": endpoint["observed_request_count"],
            "availability": availability(endpoint["category"]),
        }
        if classification == "observed_verified":
            entry["evidence"] = "exercised in V1 and/or V2 Mac Chrome 159 capture"
        elif classification == "available_through_normal_application":
            entry["evidence"] = "client-defined; category has captured UI surface"
        elif classification == "restricted_or_unsupported":
            entry["evidence"] = "internal/region-limited category; not general read-only path"
        else:
            entry["evidence"] = "client-defined; no captured UI evidence"
        entries.append(entry)

    counts = Counter(e["classification"] for e in entries)
    availability_counts = Counter(e["availability"] for e in entries)
    category_counts = Counter(e["category"] for e in entries)
    observed_counts = Counter(e["category"] for e in entries if e["observed_in_capture"])

    registry = {
        "schema_version": "1.0",
        "generated": "2026-12-25",
        "source": {
            "repo": "madhatter349/costar-mobile-cook",
            "commit": "f3a055ea4d9b547c7dcc79b1f93821e8f9e14752",
            "bundle_sha256": surface["bundle_sha256"],
            "surface_definition_count": surface["definition_count"],
        },
        "planes": {
            "web_api_v1": {
                "base_url": "/home/api/v1",
                "status": "current",
                "definitions": surface["definition_count"],
                "observed": surface["observed_definition_count"],
                "unobserved": surface["unobserved_definition_count"],
                "notes": "Mac Chrome 159 V1+V2: 0 /bff2, 0 403; session browser-owned.",
            },
            "legacy_bff2": {
                "status": "superseded",
                "definitions_known": 3,
                "notes": "Current app makes 0 calls; count route ignored criteria; Linux 159 count 403.",
            },
            "mobile_bff": {
                "status": "alternate",
                "notes": "Separate costarmobile.costar.com /bff/* auth plane; retained by tracker while web API is verified.",
            },
        },
        "classification_counts": dict(sorted(counts.items())),
        "availability_counts": dict(sorted(availability_counts.items())),
        "category_counts": dict(sorted(category_counts.items())),
        "observed_by_category": dict(sorted(observed_counts.items())),
        "feature_groups": {
            category: {
                "label": FEATURE.get(category, category),
                "definitions": category_counts[category],
                "observed": observed_counts.get(category, 0),
            }
            for category in sorted(category_counts)
        },
        "other_planes": [
            {
                "id": "legacy_bff2:POST:/bff2/property/search/count",
                "plane": "legacy_bff2",
                "method": "POST",
                "path": "/bff2/property/search/count",
                "classification": "restricted_or_unsupported",
                "notes": "Returned global 9,138,782 and ignored current/historical criteria; Linux 159 403.",
            },
            {
                "id": "legacy_bff2:POST:/bff2/property/search/list-properties",
                "plane": "legacy_bff2",
                "method": "POST",
                "path": "/bff2/property/search/list-properties",
                "classification": "restricted_or_unsupported",
                "notes": "Old desktop tracker route; superseded by /home/api/v1.",
            },
            {
                "id": "legacy_bff2:POST:/bff2/property/results/list-properties",
                "plane": "legacy_bff2",
                "method": "POST",
                "path": "/bff2/property/results/list-properties",
                "classification": "restricted_or_unsupported",
                "notes": "Old desktop bulk route; superseded by /home/api/v1/list and by-ids.",
            },
        ],
        "entries": entries,
    }
    OUT.write_text(json.dumps(registry, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({
        "definitions": len(entries),
        "classification_counts": dict(counts),
        "availability_counts": dict(availability_counts),
    }))


if __name__ == "__main__":
    main()
