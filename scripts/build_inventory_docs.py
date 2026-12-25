#!/usr/bin/env python3
"""Render capability and observed-endpoint Markdown from sanitized evidence."""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
D = json.loads((ROOT / "data" / "evidence" / "api_client_surface.json").read_text())

by = defaultdict(list)
for endpoint in D["endpoints"]:
    by[endpoint["category"]].append(endpoint)

lines = [
    "# CoStar `/home/api/v1` client capability inventory",
    "",
    f"Source: captured `resources.client-C9gboa-A.js` bundle, SHA-256 `{D['bundle_sha256']}`.",
    "",
    f"- Definitions: **{D['definition_count']}**",
    f"- Observed in V1+V2: **{D['observed_definition_count']}**",
    f"- Unobserved: **{D['unobserved_definition_count']}**",
    "- Base URL: `/home/api/v1`",
    "",
    "`[x]` means the endpoint was exercised by the 2026-12-25 Mac captures. "
    "The machine-readable list is `evidence/api_client_surface.json`.",
    "",
    "| Category | Definitions | Observed |",
    "|---|---:|---:|",
]
for category in sorted(by, key=lambda c: (-len(by[c]), c)):
    rows = by[category]
    lines.append(f"| {category} | {len(rows)} | {sum(1 for x in rows if x['observed_in_capture'])} |")
for category in sorted(by, key=lambda c: (-len(by[c]), c)):
    lines += ["", f"## {category} ({len(by[category])})", ""]
    for endpoint in by[category]:
        mark = "x" if endpoint["observed_in_capture"] else " "
        lines.append(f"- [{mark}] `{endpoint['method']} {endpoint['path']}`")
(ROOT / "docs" / "capability-inventory.md").write_text("\n".join(lines) + "\n")

observed = [e for e in D["endpoints"] if e["observed_in_capture"]]
lines = [
    "# Observed `/home/api/v1` endpoints",
    "",
    "Observed in the 2026-12-25 V1 and V2 Mac captures, including batch subrequests. "
    "Counts are observed request-path matches; no property values.",
    "",
    "| Category | Method + path | Observed calls |",
    "|---|---|---:|",
]
for endpoint in sorted(observed, key=lambda e: (e["category"], e["path"], e["method"])):
    lines.append(
        f"| {endpoint['category']} | `{endpoint['method']} {endpoint['path']}` | "
        f"{endpoint['observed_request_count']} |"
    )
(ROOT / "docs" / "observed-endpoints.md").write_text("\n".join(lines) + "\n")
print(json.dumps({"definitions": len(D["endpoints"]), "observed": len(observed)}))
