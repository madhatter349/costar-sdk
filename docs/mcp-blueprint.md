# CoStar MCP blueprint

## Design goal

Expose the authorized, loaded-data surface of CoStar as a small set of
read-only MCP tools without making the MCP server responsible for CoStar
authentication or browser state.

The hard forensic work is already done: the current data plane is
`/home/api/v1/*`, the signed request context is known, and the limits are
documented. This repository freezes those contracts before any server
implementation starts.

## Layers

```text
MCP host
  │  tools/call
  ▼
costar-mcp (this repo)
  │  validated tool request (no CoStar secrets)
  ▼
local read-only bridge (existing cook/browser adapter)
  │  same-origin fetch inside the authenticated page
  ▼
product.costar.com  /home/api/v1/*
```

### 1. Browser layer

- Native stable Chrome on the Linux laptop, home IP `24.44.21.56`.
- One browser-owned CoStar session. No cookie transplant, no token replay.
- The browser is the only place where session cookies and signed headers live.

### 2. Bridge layer

- Receives a typed endpoint request from the MCP server.
- Executes a same-origin fetch inside the logged-in page.
- Adds the captured app context:
  `csappfeaturescontrol`, `csformattingprefs`, `csbuild`, plus a search-page
  Referer.
- Returns HTTP status and parsed JSON only. It does not return cookies or
  headers to MCP clients.
- Fails closed when the new app context is absent. No `/bff2` fallback.
- Does not log in, refresh, retry refused requests, or send email.

### 3. MCP server layer

- Python 3.11+, one small module per domain:
  `search`, `property`, `ownership`, `financing`, `sales`, `construction`,
  `changes`, `market`, `geo`.
- Tool functions validate input, call the bridge, check response keys, and
  normalize pagination.
- The server is stateless except for an optional read-through cache keyed by
  endpoint + criteria hash. Cache must not hide a refusal.
- `readOnlyHint: true` on every tool. No mutation endpoints in v1.

### 4. Host

- Any MCP client. Transport: stdio for the first local implementation;
  Streamable HTTP can be added later without changing tool contracts.

## Request flow

### Search properties

1. `costar_search_properties` calls
   `POST /home/api/v1/search/properties/list` with `page_size <= 100`.
2. If requested, it calls `POST /home/api/v1/search/properties/count`.
3. It returns `properties` (<=100), `pins` (up to 2,000), count, and
   pagination metadata.
4. For page 2, the current UI does not call `list` again; it slices
   `searchResult.Pins` and calls `list/by-ids`. The MCP contract exposes the
   same primitive: `costar_get_properties_by_ids` with <=100 ids.

### Property intelligence

| Tool | Underlying endpoints |
|---|---|
| `costar_get_property_ownership` | `GET /properties/{id}/owners`, `POST /properties/contacts` |
| `costar_get_property_financing` | `GET /loans/properties/{id}/overview`, `GET /cmbs/properties/{id}/history`, `GET /cmbs/properties/{id}/multi-loan` |
| `costar_get_property_sales` | `POST /properties/sale`, `GET /sale-comps/prior-sales`, `GET /sale-comps/nearby-comparables` |
| `costar_get_property_construction` | `GET /properties/{id}/header`, `POST /properties/building`, `GET /properties/{id}/unit-mix`, `POST /properties/land` |
| `costar_get_property_changes` | `POST /properties/changes` |
| `costar_get_property_market_context` | `POST /properties/market-conditions`, `/properties/demographics`, `/properties/traffic`, `/properties/transit`, `/properties/assessment` |

### Aggregated ownership / sales intelligence

| Tool | Underlying endpoint |
|---|---|
| `costar_search_property_owners` | `POST /search/properties/owners` |
| `costar_search_sale_comps` | `POST /search/sale-comps/placards`, `POST /search/sale-comps/counts` |
| `costar_get_sale_comps_by_key_ids` | `POST /search/sale-comps/list/by-key-ids` |
| `costar_search_sale_comp_companies` | `POST /search/sale-comps/companies` |
| `costar_get_geo_hierarchy` | `GET /search/geo/{continents,countries,subcontinents}?productId=1` |

## Pagination and bounds

- `page_size`: observed maximum 100.
- `searchResult.Pins`: observed cap 2,000. Below the cap, pins are exact.
- If a count is greater than 2,000, partition the criteria (bounding box,
  geography, or another supported filter) before claiming exhaustive results.
- `list/by-ids`: observed 100 ids in -> 100 rows out.
- Owners: 100 formatted rows per page; `maxPropertyOwnerPageCount` is returned.
- Sale comps: 100 placards/page; 100 key ids -> 100 rows.
- Export: 500-property limit, not the primary path.
- Every response is read from the current `/home/api/v1` contract. Do not use
  `/bff2` fallbacks; the legacy count route ignored criteria on 2026-12-25.

## Response and error contract

Success is the tool-specific `outputSchema` in
[`schemas/tool-contracts.json`](../schemas/tool-contracts.json). On failure,
return an MCP tool error (`isError: true`) with a structured JSON text body:

```json
{
  "ok": false,
  "error": {
    "code": "ACCESS_REFUSED",
    "http_status": 403,
    "endpoint": "POST /home/api/v1/search/properties/count",
    "message": "CoStar refused the read-only request",
    "retryable": false
  }
}
```

Suggested error codes:

| Code | Meaning |
|---|---|
| `VALIDATION_ERROR` | MCP input failed schema or limit check |
| `AUTH_REQUIRED` | Bridge has no usable CoStar session |
| `ACCESS_REFUSED` | CoStar returned 403; stop and report |
| `NOT_FOUND` | 404 or missing property |
| `RATE_LIMITED` | 429; do not retry more than the bridge budget |
| `UPSTREAM_ERROR` | 5xx or malformed response |
| `SCHEMA_DRIFT` | Expected response key missing |
| `BRIDGE_UNAVAILABLE` | No local browser bridge |

## Implementation order

1. **Static layer (this repo):** contracts, schemas, fixtures, tests.
2. **Bridge adapter:** one method to execute a typed `/home/api/v1` request in
   the Linux browser; harvest headers from the app's own call.
3. **Search tools:** search properties, by ids, count.
4. **Core property tools:** ownership, financing, sales, construction, changes.
5. **Aggregate tools:** owners, sale comps, sale-comp companies, geo hierarchy.
6. **Market context:** market conditions, demographics, traffic, transit,
   assessment.
7. **Later, only after verification:** `search/changes/list*`,
   `search/for-sale/*`, `lease-comps`, `analytics`, `news`, `parcels`, saved
   searches. The full client surface is already inventoried.

## Non-goals

- No login flow inside the MCP server.
- No cookie storage or token replay.
- No email.
- No production collection changes.
- No writes, saved-search changes, exports, or file downloads in the default
  tool set.
- No speculative `/bff2` fallback.
