# Evidence

Sanitized snapshots copied from the canonical CoStar forensics repository.
No cookies, JWTs, emails, credentials, or property values are included.

| File | Source |
|---|---|
| `api_client_surface.json` | 592 `/home/api/v1` definitions extracted from captured `resources.client-C9gboa-A.js`; 77 observed across V1+V2 |
| `endpoint_inventory_v1.json` | V1 capture endpoint/status/timing inventory |
| `endpoint_inventory_v2.json` | V2 follow-up endpoint/status/timing inventory |
| `api_schemas_v1.json`, `api_schemas_v2.json` | Type-only request/response schemas for JSON endpoints |
| `batch_endpoint_inventory_v1.json`, `batch_api_schemas_v1.json` | `/__batch__` subrequests and their schemas |
| `property_fields_v2.json` | 134 flattened list-row fields with presence counts |
| `limits.json` | Observed page sizes, Pins caps, owner/sale-comp counts, export limit |
| `request_examples_v2.json` | Observed filter, pagination, owner and sale-comp request shapes |
| `ui_capabilities.json`, `filters_panel.txt`, `modify_table.txt` | Filter and field-selection capability evidence |
| `historical_comparison.json` | Mac 156 / Linux 149 / Linux 159 / Mac 159 baseline counts |
| `linux_recovery_contract.json` | Offline Linux recovery request/response fixture |
| `cookie_ledger_v2.json`, `browser_environment_v2.json` | Session metadata and browser diagnostics |
| `network_summary_v2.json` | V2 counts: 0 `/bff2`, 45 `/home/api/v1`, 0 403s |
| `secret_scan.json` | Zero-finding scan of this repository against the V2 raw capture |

Canonical reports:

- `cook/docs/mac-xhr-forensics-20261225.md`
- `cook/docs/mac-xhr-forensics-v2-20261225.md`

Canonical commit: `700ebbbc48dbe7a6141ebea44f95ec210e90e101` (V2 capability data at `f8f39e6`).
