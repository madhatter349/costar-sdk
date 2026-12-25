# Architecture — one SDK, four consumers

```text
                         ┌──────────────────────────┐
                         │ CoStar browser session   │
                         │ Linux Chrome · home IP   │
                         └────────────┬─────────────┘
                                      │ /home/api/v1
                         ┌────────────▼─────────────┐
                         │ costar-cook bridge       │
                         │ /web + /web/refresh      │
                         └────────────┬─────────────┘
                                      │ Request/Response
                         ┌────────────▼─────────────┐
                         │ costar-sdk               │
                         │ transport · registry ·   │
                         │ models · provenance ·    │
                         │ monitor · history ·      │
                         │ delivery                 │
                         └──┬──────┬──────┬──────┬──┘
                            │      │      │      │
                   ┌────────▼┐ ┌───▼───┐ ┌▼─────┐ ┌▼─────────┐
                   │monitor  │ │ MCP   │ │history│ │Hub + WA  │
                   └─────────┘ └───────┘ └───────┘ └──────────┘
```

## Boundaries

### Browser bridge

- Owns the session cookies and signed request context.
- `/web/refresh` loads the current list-view route and watches the app's own
  `/home/api/v1` calls; it fails closed if the search page or property call is
  refused.
- `/web` accepts one logical request `{method, path, body}` for
  `/home/api/v1/*` and runs it with `fetch()` inside that page.
- It never returns cookies or raw headers to MCP callers.
- It keeps the old `/bff2` route for compatibility but the SDK never uses it.

### SDK transport

`BridgeTransport` is the only live transport. It sends a logical request,
auto-refreshes the web context once, maps HTTP status to a typed error, and
returns a `Response` with `observed_at`, optional `capture_id`, and elapsed ms.
`FixtureTransport` implements the same protocol from sanitized JSON, which
makes every test deterministic.

### Domain layer

`CoStarClient` is read-only. It owns endpoint paths, request bodies, response
shape checks and normalization. It has no authentication logic, no login
automation and no side-effect endpoints.

### Capability layer

`CapabilityRegistry` answers what exists, what was exercised, and what is only
declared. It is the single source for MCP tool discovery, monitoring priorities
and documentation. No other repository should maintain a second copy of the
592-definition surface.

### Provenance layer

Every normalized property keeps `FieldProvenance` for each canonical field:
source, endpoint, method, observed_at, capture id and raw field. `FreshnessPolicy`
decides whether a field is stale. Raw payloads stay available for audit, but
`raw` and `provenance` are excluded from change comparison.

### Monitoring/history layer

`Monitor.plan` turns a membership snapshot into `new_ids`, `missing_ids` and
`stale_ids`; only `fetch_ids` should be hydrated. `Monitor.observe` returns
new/changed/unchanged outcomes. `diff_properties` compares typed canonical
fields only. `HistoryLog` and `rows_for_history_db` emit the existing
`pipeline.history` row shape, so the permanent SQLite store can accept SDK
changes without a second schema.

### Delivery layer

`delivery.whatsapp_message` builds the phone text; `delivery.hub_events` emits
events matching the Hub `/api/intel` activity shape; `delivery_bundle` returns
both. Delivery is pure and has no email path.

## Request flow

1. Search: `POST /search/properties/list` (page size <= 100) and optionally
   `POST /search/properties/count`.
2. Page 2+: slice `searchResult.Pins` and call
   `POST /search/properties/list/by-ids` with <=100 ids.
3. Detail: ownership, financing, sales, construction, changes and market
   context are separate SDK methods, each returning typed snapshots with
   provenance.
4. Monitor: compare `PropertySummary` fields; emit `ChangeSet`s.
5. Deliver: build WhatsApp text and Hub events; the host decides whether to
   push. No email.

## Compatibility

- Current Mac Chrome 159: native identity, `/home/api/v1`, 0 `/bff2`, 0 403s.
- Linux 149: native Linux but `navigator.webdriver = true`, old `/bff2` app.
- Linux 159: Mac spoof over Linux TLS, old `/bff2` referer.
- Target: native Linux Chrome, current list-view route, browser-owned session,
  home IP `24.44.21.56`, no cookie transplant.
- `data/evidence/linux_recovery_contract.json` is the one-probe fixture.

## Non-goals

- No login inside the SDK.
- No session storage.
- No email.
- No write/save/export endpoint in the default tool set.
- No fallback to legacy `/bff2`.
- No claim that the 515 unobserved definitions are verified.
