# Unification map

This repository replaces duplicated pieces across the two prior repos.

| Old location | Shared owner now |
|---|---|
| `costar-mcp/evidence/api_client_surface.json` | `costar-sdk/data/evidence/` + `data/capability_registry.json` |
| `costar-mcp/schemas/api/*` | `costar-sdk/data/schemas/*` |
| `costar-mcp/fixtures/api/*` | `costar-sdk/data/fixtures/api/*` |
| `costar-mcp` capability/observed-endpoint docs | `costar-sdk/docs/capability-discovery.md` |
| `costar-mcp` framework and auth docs | MCP repo keeps MCP-specific server/tool docs; shared capability/registry docs move here |
| `costar-mobile-cook` legacy `/bff2` transport | SDK owns the current `/home/api/v1` transport; legacy route is a compatibility adapter only |
| `cook/pipeline/transport.py` hard-coded `/bff2` | SDK `BridgeTransport` + `Request` for `/home/api/v1` |
| `cook/pipeline/notify.py` and `cook/pipeline/notify.py` duplicated formatting | SDK `delivery.py` for shared message/Hub event shapes; host transports remain |
| `cook/app/cdp.py` missing fetch templates | Restored generic `fetch_request` (GET/POST) |
| `cook/app/server.py` `/bff2` only | Added `/web/refresh` and `/web` for `/home/api/v1`; old `/bff2` remains |

## Repo roles after unification

- **costar-sdk**: package, authoritative registry, shared schemas/fixtures,
  shared docs, deterministic tests.
- **costar-mobile-cook**: bridge and production adapters (cook/hub/laptop),
  existing mobile BFF tracker, thin `pipeline/omni.py` integration.
- **costar-mcp**: thin MCP tool surface over `costar_sdk`; no duplicate
  registry, evidence, or API fixtures.

## Compatibility rule

The old `/bff2` route stays available while the tracker is paused, but the SDK
does not fall back to it. A future verified Linux run uses the current
`/home/api/v1` route through `/web/refresh` + `/web`.
