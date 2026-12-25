#!/usr/bin/env python3
"""Build sanitized, type-preserving API fixtures from local raw captures.

This is a maintenance helper: the committed fixtures are already generated.
It never prints values and keeps only structure/types plus first two array items.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from urllib.parse import urlsplit


def load_jsonl(path):
    out = []
    for line in Path(path).read_text().split("\n"):
        if line.strip():
            out.append(json.loads(line))
    return out


def scrub(value):
    if isinstance(value, dict):
        return {str(k): scrub(v) for k, v in value.items()}
    if isinstance(value, list):
        return [scrub(v) for v in value[:2]]
    if isinstance(value, bool) or value is None:
        return value
    if isinstance(value, (int, float)):
        return 0
    if isinstance(value, str):
        return "<string>"
    return None


def normalize_batch_path(path):
    import re
    return re.sub(r"/\d{3,}(?=/|$)", "/:id", path)


def direct_body(raw, path_suffix):
    for body in load_jsonl(Path(raw) / "bodies.jsonl"):
        if body.get("status") != 200 or body.get("body") is None:
            continue
        if urlsplit(body.get("url", "")).path.endswith(path_suffix):
            try:
                return json.loads(body["body"])
            except ValueError:
                continue
    raise LookupError(path_suffix)


def batch_body(raw, batch_key, property_id=None):
    events = load_jsonl(Path(raw) / "events.jsonl")
    posts = {}
    for event in events:
        if event.get("method") == "Network.requestWillBeSent":
            p = event.get("params", {})
            r = p.get("request", {})
            if "/__batch__" in r.get("url", ""):
                posts[p.get("requestId")] = r.get("postData")
    for body in load_jsonl(Path(raw) / "bodies.jsonl"):
        if "/__batch__" not in body.get("url", "") or not body.get("body"):
            continue
        try:
            reqs = json.loads(posts.get(body.get("requestId")) or "[]")
            responses = json.loads(body["body"])
        except ValueError:
            continue
        by_id = {x.get("id"): x for x in responses if isinstance(x, dict)}
        for item in reqs:
            spec = item.get("json") or {}
            method = spec.get("method") or ("POST" if "body" in spec else "GET")
            url = spec.get("url", "")
            key = f"{method} {normalize_batch_path(urlsplit(url).path)}"
            if key != batch_key:
                continue
            if property_id is not None:
                req_pid = (spec.get("body") or {}).get("propertyId")
                if req_pid is None:
                    parts = urlsplit(url).path.rstrip("/").split("/")
                    req_pid = next((int(x) for x in parts if x.isdigit()), None)
                if req_pid != property_id:
                    continue
            response = by_id.get(item.get("id"), {}).get("json", {}).get("body")
            if response is not None:
                return response
    raise LookupError(batch_key)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw-v1", required=True)
    ap.add_argument("--raw-v2", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    direct = {
        "search_properties_list": (args.raw_v2, "/home/api/v1/search/properties/list"),
        "search_properties_count": (args.raw_v2, "/home/api/v1/search/properties/count"),
        "search_properties_list_by_ids": (args.raw_v2, "/home/api/v1/search/properties/list/by-ids"),
        "search_property_owners": (args.raw_v2, "/home/api/v1/search/properties/owners"),
        "search_sale_comps_placards": (args.raw_v2, "/home/api/v1/search/sale-comps/placards"),
        "search_sale_comps_counts": (args.raw_v2, "/home/api/v1/search/sale-comps/counts"),
        "search_sale_comps_list_by_key_ids": (args.raw_v2, "/home/api/v1/search/sale-comps/list/by-key-ids"),
        "search_sale_comps_companies": (args.raw_v2, "/home/api/v1/search/sale-comps/companies"),
        "property_header": (args.raw_v1, "/home/api/v1/properties/10105615/header"),
        "property_changes": (args.raw_v1, "/home/api/v1/properties/changes"),
        "loans_property_overview": (args.raw_v1, "/home/api/v1/loans/properties/585229/overview"),
        "cmbs_property_history": (args.raw_v1, "/home/api/v1/cmbs/properties/585229/history"),
        "cmbs_property_multi_loan": (args.raw_v1, "/home/api/v1/cmbs/properties/585229/multi-loan"),
        "property_unit_mix": (args.raw_v1, "/home/api/v1/properties/13812202/unit-mix"),
        "property_market_conditions": (args.raw_v1, "/home/api/v1/properties/market-conditions"),
        "property_demographics": (args.raw_v1, "/home/api/v1/properties/demographics"),
        "property_traffic": (args.raw_v1, "/home/api/v1/properties/traffic"),
        "property_transit": (args.raw_v1, "/home/api/v1/properties/transit"),
        "property_assessment": (args.raw_v1, "/home/api/v1/properties/assessment"),
        "property_tenants": (args.raw_v1, "/home/api/v1/properties/10105615/tenants"),
        "geo_continents": (args.raw_v2, "/home/api/v1/search/geo/continents"),
        "geo_countries": (args.raw_v2, "/home/api/v1/search/geo/countries"),
        "geo_subcontinents": (args.raw_v2, "/home/api/v1/search/geo/subcontinents"),
    }
    for name, (raw, suffix) in direct.items():
        (out / f"{name}.json").write_text(
            json.dumps(scrub(direct_body(raw, suffix)), indent=2, ensure_ascii=False) + "\n"
        )
    batch = {
        "property_owners": "GET /home/api/v1/properties/:id/owners",
        "property_contacts": "POST /home/api/v1/properties/contacts",
        "property_sale": "POST /home/api/v1/properties/sale",
        "sale_comps_prior_sales": "GET /home/api/v1/sale-comps/prior-sales",
        "sale_comps_nearby_comparables": "GET /home/api/v1/sale-comps/nearby-comparables",
        "property_building": ("POST /home/api/v1/properties/building", 13812202),
        "property_land": "POST /home/api/v1/properties/land",
        "property_space": "POST /home/api/v1/properties/space",
        "property_amenities": "GET /home/api/v1/properties/:id/amenities",
        "property_documents": "GET /home/api/v1/properties/:id/documents",
        "property_location": "GET /home/api/v1/properties/:id/location",
    }
    for name, key in batch.items():
        if isinstance(key, tuple):
            key, pid = key
            body = batch_body(args.raw_v1, key, pid)
        else:
            body = batch_body(args.raw_v1, key)
        (out / f"{name}.json").write_text(
            json.dumps(scrub(body), indent=2, ensure_ascii=False) + "\n"
        )
    print(json.dumps({"fixtures": len(direct) + len(batch)}))


if __name__ == "__main__":
    main()
