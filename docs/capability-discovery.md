# Capability discovery — 592 definitions, classified

The registry in `data/capability_registry.json` is the single authority for
what the current CoStar web client can do. It was generated from the captured
`resources.client-C9gboa-A.js` chunk (SHA-256
`82b0d6128321556519812fe268ed623b8af5cead6af50c45bdaca981cc42c986`).

## Classification

Every one of the 592 method/path definitions has:

- `classification` — the four-way evidence label;
- `verification` — `verified` or `unverified`;
- `availability` — `normal_application`, `internal`, `region_limited`, or
  `unknown`;
- `observed_request_count` — exact captured path matches;
- `category`, `feature`, and an evidence sentence.

| Classification | Definitions | Meaning |
|---|---:|---|
| `observed_verified` | **77** | exercised in the V1/V2 Mac Chrome 159 captures |
| `available_through_normal_application` | **489** | client-defined in a category with captured UI surface; not individually exercised |
| `declared_unverified` | **16** | client-defined, no captured UI evidence yet |
| `restricted_or_unsupported` | **10** | internal maintenance/gateway or UK-region-only surfaces |

Secondary availability counts: `normal_application` 564, `unknown` 18,
`internal` 8, `region_limited` 2.

Three legacy `/bff2` routes are stored under `other_planes` as
`restricted_or_unsupported`: the current app makes zero `/bff2` calls, the old
count route ignored criteria, and Linux 159 got 403 from the legacy count.

## Definition count by category

| Category | Definitions | Observed |
|---|---:|---:|
| search | 161 | 21 |
| properties | 60 | 30 |
| users | 49 | 9 |
| sale-comps | 34 | 2 |
| for-sale | 32 | 1 |
| saved-searches | 31 | 0 |
| ref-data | 29 | 0 |
| analytics | 26 | 0 |
| news | 25 | 0 |
| exports | 17 | 5 |
| parcels | 15 | 0 |
| cmbs | 14 | 3 |
| lease-comps | 11 | 0 |
| spaces | 11 | 0 |
| comps | 10 | 0 |
| surveys | 10 | 1 |
| report-wrangler | 9 | 0 |
| favorites | 8 | 1 |
| funds | 7 | 1 |
| gateway | 5 | 0 |
| loans | 5 | 1 |
| email | 4 | 0 |
| admin | 3 | 0 |
| attachments | 2 | 0 |
| location-filter-preferences | 2 | 2 |
| lookups | 2 | 0 |
| maps | 2 | 0 |
| public-record-uk | 2 | 0 |
| space-confirmations | 2 | 0 |
| brokers | 1 | 0 |
| currency | 1 | 0 |
| events | 1 | 0 |
| postal-codes | 1 | 0 |

## Overlooked legitimate features

These are declared in the client bundle and exposed by normal application
functionality; they are the highest-leverage next capabilities, not probes to
run blindly.

### Saved searches and alerts

31 endpoints under `saved-searches`:
`GET /saved-searches`, `GET /saved-searches/detail/{searchId}`,
`GET /saved-searches/folders`, `POST /saved-searches/folders/create`,
`POST /saved-searches/update`, `POST /saved-searches/save-as-new`,
`POST /saved-searches/delete-forever`, `POST /saved-searches/restore`,
`POST /saved-searches/copy-to-folder`, `POST /saved-searches/suppress`,
`POST /saved-searches/renew-expiring-alerts`, and folder/sharing/contact
management. The toolbar also exposes **Save**, confirming this is a normal UI
feature. These are writes if used; the SDK keeps them outside the default
read-only tool set.

### Market analytics

26 endpoints under `analytics`: `POST /analytics/results/time-series`,
`POST /analytics/results/discrete-data`, `POST /analytics/results/data-export`,
`POST /analytics/results/csv-data-export`, `POST /analytics/cmbs/time-series`,
`POST /analytics/cmbs/discrete-data`, `POST /analytics/reports/request`,
`GET /analytics/reports/{requestId}/job-status`,
`POST /analytics/results/sale-comps-quick-stats`,
`POST /analytics/scatter-transactions`, and property/scatter/benchmark
surfaces. The captured Properties and Sale Comps view switchers include
**ANALYTICS**.

### Ownership networks and portfolio intelligence

- `search/properties/owners` was exercised: 584 owners for 1,074 properties,
  100 formatted rows/page, 584 `propertyOwnerData` rows.
- `POST /search/properties/owners/by-ids`,
  `POST /search/properties/owners/properties`,
  `POST /search/sale-comps/companies` (Buyers/Sellers/Buyer Brokers/Listing
  Brokers/Lenders tabs), `POST /search/sale-comps/list/by-key-ids`.
- `funds` (7): `GET /funds/{fundKey}/detail`, `/series`, `/raising`,
  `/manager-locations`, `/contact-summary`, `/user-contact`, `/acquisition-date`.
- `for-sale` (32): listing detail, contacts, brokers, loan, portfolio,
  properties, financials, documents, data-room, offering memorandum.
- `comps` (10): `POST /comps/search`, `/summary`, `/map`, `/grid`,
  `/property-lookup`, and company comp sets.

### Financing and transactions

- Observed: `loans/properties/{id}/overview`, `cmbs/properties/{id}/history`,
  `cmbs/properties/{id}/multi-loan`, `cmbs/financials`,
  `properties/sale`, `sale-comps/prior-sales`,
  `sale-comps/nearby-comparables`.
- Declared: `GET /loans/{propertyLoanId}`, `/contacts`, `/collaterals/...`;
  `GET /cmbs/loans/{propertyLoanId}/performance`, `/commentary`, `/contacts`,
  `/portfolio-collateral`, `/prepayment-periods`;
  `GET /cmbs/properties/{propertyId}/commentary`, `/notes`;
  `GET /sale-comps/{compId}/transaction`, `/contacts`, `/portfolio`,
  `/properties`, `/sale-conditions`.
- `GET /sale-comps/assessment-at-sale`, `/income-expenses`,
  `/tenants-at-sale`, `/unit-mix-at-sale` add transaction context.

### Construction events and property change history

- Observed: `GET /properties/{id}/header` (`constructionStatus`,
  `yearBuilt`, `units`), `POST /properties/building`
  (`building.construction`, `building.constructionBeginDate`,
  `constructionEvents[]` with `eventType`/`eventDate`), and
  `POST /properties/changes` (page size 20 observed).
- Declared: `POST /search/changes/list`,
  `POST /search/changes/list/by-keys`,
  `POST /search/changes/list/by-properties`,
  `POST /search/changes/participation-room`; property-level
  `GET /properties/{id}/detail-context`,
  `GET /properties/{id}/detail-page-context`, `GET /properties/{id}/similar`,
  `GET /properties/{id}/unit-mix/detail`, `GET /properties/{id}/stacking-plan`.
- `properties/leasing-activity` was observed (3 calls) and the property
  `lease-analysis`, `unit-mix`, `tenants` endpoints are in the 77 verified set.

### Customizable tables and supported exports

> Collection invariant (2026-12-26): `/exports/*` is a capability definition
> only. The live collection engine never calls it; no XLSX/CSV export jobs and
> no export-based fallbacks.

- `GET /users/me/list-view-layouts` was observed (5 calls) and
  `PUT /users/me/list-view-layouts` is the likely save endpoint; the dialog
  exposed 80 unique column labels, including construction start, loan
  origination/maturity, true/recorded owner, sale, and flood fields.
- Exports (17): observed `POST /exports/available-fields`,
  `/fields-lookup`, `/create`, `/static-reference-data`, `GET /exports/layouts`.
  Declared: `/exports/properties`, `/sale-comps`, `/property-owners`,
  `/for-sale`, `/prior-sales`, `/nearby-sales`, `/public-record`,
  `/sale-comps-companies`, `/unit-mix`, `/unit-mix-at-sale`,
  `/layouts/save`, `/layouts/delete`.
- V1 documented the **500-property export limit**; exports remain optional,
  not the primary read path.

### Other normal-app surfaces

- **News** (25): article search, company/property search, categories, regions,
  feed, top/most-viewed, market videos, saved searches.
- **Parcels/public record** (15): parcel detail, sales, taxes, transactions,
  image list, grid layouts, Canada property bridge.
- **Lease comps** (11): header, contacts, context, documents, images, market at
  lease, notes, space, tenant, terms, sources.
- **Spaces** (11), **surveys** (10), **report-wrangler** (9), **attachments**
  (2), **lookups/maps/email** and postal-code bounds.

## Deliberately not yet used

The 515 unobserved definitions are not silently treated as verified. The SDK
will add a capability to the observed set only after an authorized capture
exercises it. Existing `/bff2` routes are documented as legacy, not fallback.
