# Sale Comps search — 2026 NYC multifamily probe

Live probe on 2026-12-30 through the VPS browser bridge, using
`POST /home/api/v1/search/sale-comps/placards` and
`POST /home/api/v1/search/sale-comps/list/by-key-ids`.

## Criteria that worked

```json
{
  "BoundingBox": {"UpperLeft": {"Latitude": 40.882, "Longitude": -74.022},
                  "LowerRight": {"Latitude": 40.698, "Longitude": -73.906}},
  "ListingType": 0,
  "Property": {
    "PropertyTypes": [11],
    "Building": {"Multifamily": {"Condos": 1, "Cooperative": 1}}
  },
  "Sale": {
    "SaleComp": {
      "ReturnPortfoliosAsIndividuals": true,
      "ExcludeNonArmsLength": true,
      "SaleStatuses": [5],
      "SoldDate": {"Minimum": "2026-01-01T00:00:00.000Z"}
    }
  }
}
```

- `Sale.SaleComp` accepts `ReturnPortfoliosAsIndividuals`, `ExcludeNonArmsLength`,
  `SaleStatuses`, and `SoldDate`.
- **`SoldDate` supports `Minimum` only** (no `Maximum` in the observed schema).
  A bounded window is pulled "since start" and filtered by row date.
- `SaleStatuses: [5]` = Sold (completed). The UI default is `[5,4,3,2]`.
- `Property.PropertyTypes: [11]` (Multifamily) works on the sale-comps search.
- `Property.Building.Multifamily.Condos` / `Cooperative` are accepted. In the
  NYC 2026 probe they behaved as **exclusions**: baseline 2,691 multifamily
  comps, `Condos:1` → 2,613, `Cooperative:1` → 2,683, both → 2,605. A residual
  handful of rows still carry the placard's `IsAllCondos=true`, so drop those
  client-side too.

## Limits observed

- `search/sale-comps/placards` accepted `pageSize: 2000` (2,000-pin cap).
- `search/sale-comps/list/by-key-ids` accepted **2,000 ids** in one request
  (2,227 rows hydrated in one call). The tool contract previously said 100.
- The per-sale-comp detail routes (`/sale-comps/{id}/transaction`,
  `/sale-comps/{id}/contacts`, `/sale-comps/{id}/sale-conditions`) returned
  **403 Forbidden** on this account, including inside `__batch__`.
- `POST /properties/contacts` (`{"propertyId": id}`) works and returns
  `developer`, `ownerType`, `propertyManager`, `architect`, `saleBroker`,
  `freeHolder`; it can be batched **10 properties per `__batch__` HTTP call**.

## Result

Four borough bounding boxes, filtered to `County ∈ {New York, Kings, Bronx,
Queens}`, deduped by `SaleCompKeyId`: **2,108** multifamily sales in 2026
(Brooklyn 965, Manhattan 486, Queens 391, Bronx 266).

## Bridge note

The bridge's `_WEB_HEADERS` is cleared at the start of `/web/refresh` and only
restored on a successful harvest; a failed refresh leaves it empty and every
`/web` call then returns 503. The browser tab is also shared, so other jobs can
navigate it away mid-call. Re-run `/web/refresh` before a batch and open a fresh
tab before each call.
