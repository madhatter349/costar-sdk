# CoStar SDK — one shared read-only contract

> **Pinned collection invariant (2026-12-26): exports are forbidden.** Never
> call CoStar's XLSX/CSV export functionality for collection or enrichment. Use
> authorized direct application surfaces only; report a field as a limitation
> if it cannot be collected directly. `/exports/*` remains a capability
> definition, not a collection path.

Shared Python SDK and authoritative capability registry for CoStar property
intelligence. It is the single source for:

- typed property/ownership/financing/sales/construction/market models;
- the `/home/api/v1` transport and stable errors;
- criteria builders, pagination, Pins-cap partitioning, id batching and cache;
- field-level provenance, freshness and deterministic change detection;
- incremental monitoring plans and WhatsApp/Hub delivery payloads;
- the 592-definition capability registry used by monitoring, MCP and docs.

It is built from the sanitized Mac Chrome 159 V1+V2 evidence in
[`madhatter349/costar-mobile-cook`](https://github.com/madhatter349/costar-mobile-cook)
at `f3a055e`, plus the MCP blueprint in
[`madhatter349/costar-mcp`](https://github.com/madhatter349/costar-mcp) at
`4efec41`.

No credentials, cookies, or real property values are in this repository.

## Install

```sh
python3 -m pip install -e ".[test]"
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

The package is pure stdlib at runtime. `jsonschema` is only needed by tests.

## Quickstart (offline)

```python
from costar_sdk import (
    CoStarClient, FixtureTransport, property_criteria, sale_comp_criteria,
)

transport = FixtureTransport.from_directory("data/fixtures/api")
client = CoStarClient(transport)

page = client.search_properties(property_criteria(has_loan=True), page_size=100)
print(page.count, len(page.properties), page.page.exhaustive)

owners = client.get_property_ownership(page.properties[0].property_id)
financing = client.get_property_financing(page.properties[0].property_id)
```

## Quickstart (bridge)

```python
from costar_sdk import BridgeTransport, CoStarClient

client = CoStarClient(BridgeTransport("https://costar-bridge.example", token="…"))
page = client.search_properties(property_criteria())
```

The bridge is the home-IP, browser-owned adapter. The SDK never holds a CoStar
cookie or JWT; it sends only a logical `/home/api/v1` request.

## Measured collection limits (Linux live, 2026-12-25)

- `search/properties/list` accepted `pageSize: 2000` (332-row slice in one
  request; 2,000 global rows in one request). `pageNumber > 1` returned 0 rows
  on a Pins-capped result, so large scopes need partitioning.
- `search/properties/list/by-ids` accepted 2,000 ids in one request.
- `__batch__` accepted 10 subrequests (11+ returned 413), with
  `orpc-batch: buffered` and a detail-summary referrer.
- `search/changes/list` is the list-view bulk change feed; status is
  `OK`, `NoResults`, or `TooMany`; pageSize 100 worked, 1000 was rejected.
  It does not include ownership or financing changes.

See the canonical repo's `docs/collection-maxx-20261225.md` for full measured
numbers, field coverage, budgets and refresh frequencies.

## Modules

| Module | Responsibility |
|---|---|
| `transport.py` | `Request`/`Response`, `BridgeTransport`, deterministic `FixtureTransport`, recording wrapper |
| `errors.py` | stable error codes, HTTP status mapping, no-retry 403 envelope |
| `criteria.py` | observed filter builders, deep merge, canonical criteria hash |
| `pagination.py` | list page size 2,000, Pins cap 2,000, by-ids 2,000, batch 10, legacy export 500, page-2 pin slicing |
| `models.py` | typed `PropertySummary`, owner refs, pins, search/detail/aggregate pages |
| `normalize.py` | raw list row -> canonical property + field provenance |
| `provenance.py` | `FieldProvenance`, `RecordProvenance`, `FreshnessPolicy` |
| `cache.py` | TTL cache keyed by logical request |
| `history.py` | field-level `ChangeSet`, deterministic diff, history rows |
| `monitor.py` | new/missing/stale id plans, new/changed/unchanged outcomes |
| `delivery.py` | WhatsApp text and Hub `/api/intel` activity events |
| `registry.py` | loader/query for the authoritative capability registry |
| `client.py` | read-only high-level methods used by monitoring and MCP |

## Capability registry

`data/capability_registry.json` covers **all 592** captured client definitions:

| Classification | Count |
|---|---:|
| observed and verified | **77** |
| available through normal application functionality | **489** |
| declared but unverified | **16** |
| restricted or unsupported | **10** |

Legacy `/bff2` routes are recorded separately as superseded. See
[`docs/capability-discovery.md`](docs/capability-discovery.md).

## Non-negotiables

- All production CoStar traffic originates from the Linux laptop at
  `24.44.21.56` through a browser-owned session.
- No cookie transplant, token replay, fingerprint spoof, `/bff2` fallback, or
  restriction bypass.
- A 403 stops the call; no blind retries.
- Never send email.
- No unobserved endpoint is called verified until a capture exercises it.

## Verification

```sh
./scripts/verify.sh
```

The gate compiles the package and runs the offline unit suite: registry,
fixtures/schemas, typed client, transport/error mapping, normalization,
provenance/freshness, history/monitor, delivery, and Linux recovery contract.
