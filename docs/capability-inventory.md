# CoStar `/home/api/v1` client capability inventory

Source: captured `resources.client-C9gboa-A.js` bundle, SHA-256 `82b0d6128321556519812fe268ed623b8af5cead6af50c45bdaca981cc42c986`.

- Definitions: **592**
- Observed in V1+V2: **77**
- Unobserved: **515**
- Base URL: `/home/api/v1`

`[x]` means the endpoint was exercised by the 2026-12-25 Mac captures. The machine-readable list is `evidence/api_client_surface.json`.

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

## search (161)

- [x] `POST /search/ads/geo`
- [ ] `POST /search/booklets/available-spaces`
- [ ] `POST /search/booklets/documents`
- [ ] `GET /search/booklets/for-sale/{forSaleId}/auction-sale`
- [ ] `GET /search/booklets/for-sale/{forSaleId}/contacts`
- [ ] `GET /search/booklets/for-sale/{forSaleId}/summary`
- [ ] `GET /search/booklets/properties/{propertyId}/amenities`
- [ ] `GET /search/booklets/properties/{propertyId}/auction-sale`
- [ ] `GET /search/booklets/properties/{propertyId}/building`
- [ ] `GET /search/booklets/properties/{propertyId}/hospitality`
- [ ] `GET /search/booklets/properties/{propertyId}/land`
- [ ] `GET /search/booklets/properties/{propertyId}/leasing-activity`
- [ ] `GET /search/booklets/properties/{propertyId}/property-contacts`
- [ ] `GET /search/booklets/properties/{propertyId}/sale-summary`
- [ ] `GET /search/booklets/properties/{propertyId}/tenants`
- [ ] `GET /search/booklets/properties/{propertyId}/unit-mix`
- [ ] `GET /search/booklets/sale-comps/{saleCompKeyId}/contacts`
- [ ] `GET /search/booklets/sale-comps/{saleCompKeyId}/entity-summary`
- [ ] `GET /search/booklets/sale-comps/{saleCompKeyId}/summary`
- [ ] `GET /search/booklets/sale-comps/{saleCompKeyId}/unit-mix`
- [ ] `GET /search/booklets/sales/{keyType}/{id}/condos`
- [ ] `GET /search/booklets/sales/{keyType}/{id}/properties`
- [ ] `POST /search/changes/list`
- [ ] `POST /search/changes/list/by-keys`
- [ ] `POST /search/changes/list/by-properties`
- [ ] `POST /search/changes/participation-room`
- [ ] `POST /search/criteria/generate`
- [x] `GET /search/datasets`
- [ ] `GET /search/datasets/{dataSetId}/fields`
- [ ] `POST /search/demographics/categories`
- [ ] `POST /search/demographics/category-fields`
- [ ] `POST /search/demographics/default-fields`
- [x] `GET /search/demographics/resources`
- [ ] `POST /search/demographics/subcategory`
- [ ] `POST /search/demographics/subcategory-labels`
- [ ] `POST /search/for-sale/counts`
- [ ] `POST /search/for-sale/favorites/add-by-keys`
- [ ] `POST /search/for-sale/ids/composite-keys`
- [ ] `POST /search/for-sale/keys-with-property-ids`
- [ ] `POST /search/for-sale/list`
- [ ] `POST /search/for-sale/list/added-removed`
- [ ] `POST /search/for-sale/list/by-key-ids`
- [ ] `POST /search/for-sale/listing-summaries`
- [ ] `POST /search/for-sale/lookup`
- [x] `POST /search/for-sale/pins`
- [ ] `POST /search/for-sale/pins/alerts`
- [ ] `POST /search/for-sale/placards`
- [ ] `POST /search/for-sale/placards/by-key-ids`
- [ ] `POST /search/for-sale/rows/by-key-ids`
- [x] `GET /search/geo/continents`
- [ ] `GET /search/geo/costar-markets`
- [x] `GET /search/geo/countries`
- [ ] `GET /search/geo/countries/{country}/markets`
- [ ] `GET /search/geo/countries/{country}/subdivisions`
- [x] `POST /search/geo/geographies`
- [ ] `GET /search/geo/markets/{id}/filters/{searchType}`
- [ ] `GET /search/geo/markets/{id}/submarket-filters/{searchType}`
- [ ] `GET /search/geo/mesa-markets`
- [ ] `GET /search/geo/regions`
- [ ] `GET /search/geo/research-market-metros/{researchMarketId}`
- [x] `POST /search/geo/search-filter`
- [ ] `GET /search/geo/street-grids/{marketId}`
- [ ] `POST /search/geo/streets`
- [x] `GET /search/geo/subcontinents`
- [ ] `GET /search/geo/subcontinents/{id}/countries`
- [ ] `GET /search/geo/subdivisions/{id}/filters/{searchType}`
- [ ] `GET /search/grid-layouts/{gridId}`
- [ ] `POST /search/listings/by-property-ids`
- [ ] `POST /search/lookups/add-for-sale-typeahead`
- [ ] `POST /search/lookups/add-property-typeahead`
- [ ] `POST /search/lookups/add-sale-comp-typeahead`
- [ ] `GET /search/lookups/building-parks/{id}/name`
- [ ] `POST /search/lookups/colleges`
- [ ] `POST /search/lookups/contact-typeahead`
- [ ] `POST /search/lookups/entity-names`
- [ ] `POST /search/lookups/fund-name`
- [ ] `POST /search/lookups/fund-typeahead`
- [ ] `POST /search/lookups/info`
- [ ] `GET /search/lookups/places/{placeId}`
- [ ] `GET /search/lookups/property-groups/{propertyGroupId}`
- [ ] `POST /search/lookups/retail-brand-typeahead`
- [ ] `GET /search/lookups/shopping-centers/{id}/name`
- [ ] `POST /search/lookups/store-brand-typeahead`
- [ ] `POST /search/lookups/store-brands/by-ids`
- [ ] `GET /search/lookups/store-types`
- [ ] `POST /search/lookups/store-types/by-ids`
- [ ] `GET /search/lookups/submarket-entities/{matchType}/{id}`
- [ ] `POST /search/lookups/tenant-typeahead`
- [x] `POST /search/lookups/typeahead`
- [ ] `POST /search/map-layers/building-footprints`
- [ ] `GET /search/map-layers/buxton/companies`
- [ ] `POST /search/map-layers/buxton/locations`
- [ ] `POST /search/map-layers/buxton/potentials`
- [ ] `POST /search/map-layers/buxton/types`
- [ ] `POST /search/map-layers/comp-info`
- [ ] `POST /search/map-layers/national-retailers`
- [ ] `GET /search/map-layers/parcels/{parcelId}/card`
- [ ] `POST /search/map-layers/planning/details`
- [ ] `POST /search/map-layers/planning/search`
- [ ] `GET /search/map-layers/planning/types`
- [ ] `POST /search/map-layers/property-groups`
- [ ] `GET /search/map-layers/shopping-centers/{id}`
- [ ] `POST /search/map-layers/traffic-counts`
- [ ] `GET /search/map-layers/travel-time-polygon`
- [ ] `POST /search/map-layers/uk-parcels/titles`
- [ ] `POST /search/map-layers/under-construction`
- [ ] `POST /search/market-share`
- [ ] `POST /search/market-share/property-types`
- [x] `POST /search/properties/count`
- [ ] `POST /search/properties/demographics`
- [ ] `POST /search/properties/demographics/by-ids`
- [ ] `POST /search/properties/lease-comps`
- [ ] `POST /search/properties/lease-comps/by-ids`
- [x] `POST /search/properties/list`
- [x] `POST /search/properties/list/by-ids`
- [x] `POST /search/properties/owners`
- [ ] `POST /search/properties/owners/by-ids`
- [ ] `POST /search/properties/owners/properties`
- [ ] `POST /search/properties/page`
- [ ] `POST /search/properties/pins`
- [x] `POST /search/properties/placards`
- [ ] `POST /search/properties/placards/by-ids`
- [ ] `POST /search/properties/sale-comps`
- [x] `POST /search/properties/sale-comps/by-ids`
- [ ] `POST /search/properties/shopping-centers`
- [ ] `POST /search/properties/sorted-pins`
- [ ] `POST /search/public-record/add-parcel-autocomplete`
- [ ] `POST /search/public-record/autocomplete`
- [ ] `POST /search/public-record/costar-properties`
- [ ] `POST /search/public-record/costar-properties/by-ids`
- [ ] `GET /search/public-record/counties/{countyId}/zoning-codes`
- [ ] `POST /search/public-record/hover-card`
- [ ] `POST /search/public-record/parcel-count`
- [ ] `POST /search/public-record/parcel-search`
- [ ] `POST /search/public-record/parcels`
- [ ] `POST /search/public-record/parcels/by-ids`
- [ ] `POST /search/public-record/pins`
- [ ] `POST /search/public-record/placards`
- [ ] `POST /search/public-record/placards/added-removed`
- [ ] `POST /search/public-record/placards/by-ids`
- [ ] `POST /search/public-record/transactions`
- [ ] `POST /search/public-record/transactions/by-ids`
- [ ] `POST /search/public-record/transactions/by-parcel-ids`
- [x] `POST /search/sale-comps/companies`
- [ ] `POST /search/sale-comps/companies/by-pins`
- [ ] `POST /search/sale-comps/companies/comps`
- [x] `POST /search/sale-comps/counts`
- [ ] `POST /search/sale-comps/favorites/add-by-keys`
- [ ] `POST /search/sale-comps/ids/by-key-ids`
- [ ] `POST /search/sale-comps/ids/composite-keys`
- [ ] `POST /search/sale-comps/list`
- [ ] `POST /search/sale-comps/list/added-removed`
- [x] `POST /search/sale-comps/list/by-key-ids`
- [ ] `POST /search/sale-comps/lookup`
- [ ] `POST /search/sale-comps/pins`
- [x] `POST /search/sale-comps/placards`
- [ ] `POST /search/sale-comps/placards/by-key-ids`
- [ ] `POST /search/sale-comps/rows/by-key-ids`
- [x] `POST /search/spaces`
- [ ] `POST /search/spaces/list`
- [ ] `POST /search/spaces/rows/by-ids`

## properties (60)

- [ ] `GET /properties/area-building-height`
- [x] `POST /properties/assessment`
- [x] `POST /properties/building`
- [x] `POST /properties/changes`
- [x] `POST /properties/contacts`
- [x] `POST /properties/demographics`
- [ ] `POST /properties/demographics/calculations`
- [x] `POST /properties/for-sale-highlights`
- [x] `POST /properties/land`
- [ ] `POST /properties/leases`
- [x] `POST /properties/leasing-activity`
- [x] `POST /properties/market-conditions`
- [ ] `POST /properties/market-conditions/hospitality`
- [x] `POST /properties/sale`
- [x] `POST /properties/shopping-center`
- [x] `POST /properties/space`
- [ ] `GET /properties/subscriptions`
- [ ] `GET /properties/tenants/{tenantId}/transactions`
- [x] `POST /properties/traffic`
- [x] `POST /properties/transit`
- [x] `GET /properties/{propertyId}/amenities`
- [x] `GET /properties/{propertyId}/building-notes`
- [ ] `GET /properties/{propertyId}/carousel-images`
- [x] `GET /properties/{propertyId}/contact-details`
- [ ] `GET /properties/{propertyId}/contact-details/email-subject`
- [ ] `GET /properties/{propertyId}/custom-rent-comps/lightweight`
- [ ] `GET /properties/{propertyId}/data-center`
- [ ] `GET /properties/{propertyId}/detail-context`
- [ ] `GET /properties/{propertyId}/detail-page-context`
- [x] `GET /properties/{propertyId}/documents`
- [x] `GET /properties/{propertyId}/flood-risk`
- [x] `GET /properties/{propertyId}/for-lease`
- [x] `GET /properties/{propertyId}/for-lease-highlights`
- [x] `GET /properties/{propertyId}/header`
- [x] `GET /properties/{propertyId}/header/vacancy`
- [ ] `GET /properties/{propertyId}/hospitality`
- [ ] `GET /properties/{propertyId}/image-alley-images`
- [ ] `GET /properties/{propertyId}/images`
- [ ] `GET /properties/{propertyId}/land-for-lease`
- [x] `GET /properties/{propertyId}/lease-analysis`
- [ ] `GET /properties/{propertyId}/lease-comps`
- [ ] `GET /properties/{propertyId}/leases-at-date`
- [ ] `GET /properties/{propertyId}/listing-ids`
- [x] `GET /properties/{propertyId}/location`
- [x] `GET /properties/{propertyId}/owners`
- [x] `GET /properties/{propertyId}/page-header`
- [ ] `GET /properties/{propertyId}/parcel-pins`
- [ ] `GET /properties/{propertyId}/sale-comp-header`
- [ ] `GET /properties/{propertyId}/shopping-center/demographics/drive-time`
- [ ] `GET /properties/{propertyId}/shopping-center/demographics/radius`
- [ ] `GET /properties/{propertyId}/shopping-center/details`
- [ ] `GET /properties/{propertyId}/shopping-center/properties`
- [ ] `GET /properties/{propertyId}/shopping-center/tenants`
- [ ] `GET /properties/{propertyId}/similar`
- [ ] `GET /properties/{propertyId}/stacking-plan`
- [x] `GET /properties/{propertyId}/tenants`
- [x] `GET /properties/{propertyId}/undisclosed-availability`
- [x] `GET /properties/{propertyId}/unit-mix`
- [ ] `GET /properties/{propertyId}/unit-mix/detail`
- [ ] `GET /properties/{propertyId}/university`

## users (49)

- [ ] `GET /users/me/app-features`
- [ ] `POST /users/me/cases`
- [ ] `GET /users/me/contact-company`
- [ ] `GET /users/me/contact-info`
- [ ] `GET /users/me/contact-profile`
- [ ] `GET /users/me/contact-roles`
- [ ] `GET /users/me/contact-summary`
- [x] `GET /users/me/costar-contacts`
- [ ] `GET /users/me/country`
- [ ] `GET /users/me/cs-tracks`
- [ ] `POST /users/me/cs-tracks/set`
- [ ] `PUT /users/me/demographic-radii`
- [ ] `GET /users/me/demographics-list-view-layouts`
- [ ] `PUT /users/me/demographics-list-view-layouts`
- [ ] `POST /users/me/email`
- [ ] `GET /users/me/email-signature`
- [ ] `GET /users/me/entities/group`
- [ ] `POST /users/me/entities/group/add`
- [ ] `POST /users/me/entities/group/delete`
- [ ] `GET /users/me/entities/instance`
- [ ] `POST /users/me/entities/instance/delete`
- [ ] `POST /users/me/entities/instance/set`
- [ ] `GET /users/me/export-limit`
- [x] `POST /users/me/export-limits`
- [ ] `POST /users/me/feedback`
- [ ] `GET /users/me/lease-analysis/contact-has-models`
- [ ] `GET /users/me/lease-analysis/non-subscriber-has-models`
- [ ] `GET /users/me/legal-disclaimer`
- [ ] `POST /users/me/legal-disclaimer`
- [x] `GET /users/me/list-view-layouts`
- [x] `PUT /users/me/list-view-layouts`
- [ ] `POST /users/me/list-view-layouts/reset`
- [ ] `GET /users/me/map-location`
- [ ] `GET /users/me/preferences/entries`
- [ ] `POST /users/me/preferences/set`
- [ ] `GET /users/me/preferences/values`
- [ ] `GET /users/me/recents`
- [x] `POST /users/me/recents/set`
- [ ] `GET /users/me/report-wrangler/unopened-count`
- [x] `GET /users/me/storage`
- [ ] `POST /users/me/storage/put-key`
- [ ] `GET /users/me/subdivisions`
- [ ] `GET /users/me/subscriptions`
- [x] `GET /users/me/tenant-templates`
- [x] `POST /users/me/tenant-templates`
- [ ] `DELETE /users/me/tenant-templates/{templateId}`
- [x] `GET /users/me/terms-of-use`
- [ ] `POST /users/me/terms-of-use/accept`
- [ ] `POST /users/me/training-requests`

## sale-comps (34)

- [ ] `GET /sale-comps/assessment-at-sale`
- [ ] `POST /sale-comps/detail-context`
- [ ] `GET /sale-comps/entities/{compEntityId}/condo`
- [ ] `GET /sale-comps/entities/{compEntityId}/summary`
- [ ] `GET /sale-comps/entities/{compEntityId}/unit-mix`
- [ ] `GET /sale-comps/entities/{compEntityId}/unit-mix-at-sale`
- [ ] `GET /sale-comps/income-expenses`
- [ ] `GET /sale-comps/key-id`
- [ ] `GET /sale-comps/keys/{compKeyId}/id-and-type`
- [ ] `GET /sale-comps/keys/{saleCompKeyId}/carousel-images`
- [ ] `POST /sale-comps/kpi-header`
- [ ] `GET /sale-comps/my-data-sets`
- [ ] `GET /sale-comps/my-data-sets/{dataSetId}/fields`
- [ ] `GET /sale-comps/my-notes`
- [ ] `PUT /sale-comps/my-notes`
- [x] `GET /sale-comps/nearby-comparables`
- [ ] `POST /sale-comps/page-header`
- [x] `GET /sale-comps/prior-sales`
- [ ] `GET /sale-comps/stacking-plan-at-sale`
- [ ] `GET /sale-comps/tenants-at-sale`
- [ ] `GET /sale-comps/tenants-at-sale/detail`
- [ ] `GET /sale-comps/university-at-sale`
- [ ] `GET /sale-comps/{compId}/condos`
- [ ] `GET /sale-comps/{compId}/contacts`
- [ ] `GET /sale-comps/{compId}/contacts-tab`
- [ ] `GET /sale-comps/{compId}/documents`
- [ ] `GET /sale-comps/{compId}/images`
- [ ] `GET /sale-comps/{compId}/notes`
- [ ] `GET /sale-comps/{compId}/portfolio`
- [ ] `GET /sale-comps/{compId}/properties`
- [ ] `GET /sale-comps/{compId}/sale-conditions`
- [ ] `GET /sale-comps/{compId}/transaction`
- [ ] `GET /sale-comps/{saleCompId}/email-subject`
- [ ] `GET /sale-comps/{saleCompId}/sources-research`

## for-sale (32)

- [ ] `POST /for-sale/auctions/gallery-banner`
- [ ] `POST /for-sale/confidential-info-registrations`
- [ ] `POST /for-sale/confidentiality-agreement-signatures`
- [ ] `POST /for-sale/images`
- [ ] `GET /for-sale/keys/{forSaleKeyId}/carousel-images`
- [ ] `GET /for-sale/keys/{forSaleKeyId}/context`
- [ ] `GET /for-sale/keys/{forSaleKeyId}/entity-context`
- [ ] `POST /for-sale/kpi-header`
- [ ] `GET /for-sale/listings/{listingId}/access`
- [ ] `GET /for-sale/listings/{listingId}/confidentiality-agreement`
- [ ] `GET /for-sale/listings/{listingId}/data-room`
- [ ] `GET /for-sale/listings/{listingId}/financials`
- [ ] `GET /for-sale/listings/{listingId}/offering-memorandum`
- [ ] `GET /for-sale/listings/{listingId}/tenants`
- [ ] `POST /for-sale/page-header`
- [ ] `GET /for-sale/properties/{propertyId}/also-for-sale-as`
- [x] `GET /for-sale/properties/{propertyId}/listings`
- [ ] `POST /for-sale/tenx-auction-header`
- [ ] `GET /for-sale/{forSaleId}/auction-contacts`
- [ ] `GET /for-sale/{forSaleId}/condos`
- [ ] `GET /for-sale/{forSaleId}/condos/{propertyId}`
- [ ] `GET /for-sale/{forSaleId}/contacts`
- [ ] `GET /for-sale/{forSaleId}/documents`
- [ ] `GET /for-sale/{forSaleId}/entity-context`
- [ ] `GET /for-sale/{forSaleId}/highlights`
- [ ] `GET /for-sale/{forSaleId}/income-expenses`
- [ ] `GET /for-sale/{forSaleId}/info`
- [ ] `GET /for-sale/{forSaleId}/listing-brokers`
- [ ] `GET /for-sale/{forSaleId}/loan`
- [ ] `GET /for-sale/{forSaleId}/notes`
- [ ] `GET /for-sale/{forSaleId}/portfolio`
- [ ] `GET /for-sale/{forSaleId}/properties`

## saved-searches (31)

- [ ] `GET /saved-searches`
- [ ] `POST /saved-searches/add-public-record-to-folder`
- [ ] `POST /saved-searches/add-to-folder`
- [ ] `POST /saved-searches/alert-email-opened`
- [ ] `POST /saved-searches/copy-to-folder`
- [ ] `POST /saved-searches/created-by-names`
- [ ] `POST /saved-searches/delete-forever`
- [ ] `GET /saved-searches/deleted`
- [ ] `GET /saved-searches/detail/{searchId}`
- [ ] `GET /saved-searches/folders`
- [ ] `POST /saved-searches/folders/client`
- [ ] `POST /saved-searches/folders/contacts/create`
- [ ] `POST /saved-searches/folders/contacts/delete`
- [ ] `POST /saved-searches/folders/contacts/update`
- [ ] `POST /saved-searches/folders/create`
- [ ] `POST /saved-searches/folders/delete`
- [ ] `GET /saved-searches/folders/{folderId}`
- [ ] `GET /saved-searches/folders/{folderId}/contacts`
- [ ] `GET /saved-searches/folders/{folderId}/sharing-contacts`
- [ ] `POST /saved-searches/portfolio-wide`
- [ ] `POST /saved-searches/renew-expiring-alerts`
- [ ] `POST /saved-searches/restore`
- [ ] `POST /saved-searches/save-as-new`
- [ ] `GET /saved-searches/sharing-contacts`
- [ ] `POST /saved-searches/sharing-contacts`
- [ ] `POST /saved-searches/sharing-contacts/lookup`
- [ ] `POST /saved-searches/suppress`
- [ ] `POST /saved-searches/suppress-alerts`
- [ ] `POST /saved-searches/suppress-many`
- [ ] `POST /saved-searches/un-share`
- [ ] `POST /saved-searches/update`

## ref-data (29)

- [ ] `GET /ref-data/geography/cbsa-submarket-clusters`
- [ ] `GET /ref-data/geography/cbsa-submarkets`
- [ ] `GET /ref-data/geography/cbsas-by-subdivision`
- [ ] `GET /ref-data/geography/cities`
- [ ] `GET /ref-data/geography/colleges-by-cbsa`
- [ ] `GET /ref-data/geography/colleges-by-research-market`
- [ ] `GET /ref-data/geography/colleges-by-state`
- [ ] `GET /ref-data/geography/continents`
- [ ] `GET /ref-data/geography/costar-markets`
- [ ] `GET /ref-data/geography/costar-research-markets`
- [ ] `GET /ref-data/geography/counties-by-cbsa`
- [ ] `GET /ref-data/geography/counties-by-costar-market`
- [ ] `GET /ref-data/geography/counties-by-research-market`
- [ ] `GET /ref-data/geography/counties-by-subdivision`
- [ ] `GET /ref-data/geography/countries`
- [ ] `GET /ref-data/geography/markets`
- [ ] `POST /ref-data/geography/names`
- [ ] `GET /ref-data/geography/post-codes`
- [ ] `GET /ref-data/geography/regions-by-country`
- [ ] `GET /ref-data/geography/research-submarket-clusters`
- [ ] `GET /ref-data/geography/research-submarkets`
- [ ] `GET /ref-data/geography/street-grids-by-market`
- [ ] `GET /ref-data/geography/subcontinents`
- [ ] `GET /ref-data/geography/subdivision-countries`
- [ ] `GET /ref-data/geography/subdivisions`
- [ ] `GET /ref-data/geography/subdivisions-by-region`
- [ ] `GET /ref-data/geography/subdivisions-hml`
- [ ] `GET /ref-data/geography/submarket-clusters`
- [ ] `GET /ref-data/geography/submarkets`

## analytics (26)

- [ ] `GET /analytics/cache/{cacheKey}`
- [ ] `POST /analytics/cmbs/discrete-data`
- [ ] `POST /analytics/cmbs/time-series`
- [ ] `POST /analytics/data-scatter-plot`
- [ ] `POST /analytics/property-addresses`
- [ ] `POST /analytics/property-detail`
- [ ] `POST /analytics/reports/excel-request`
- [ ] `POST /analytics/reports/request`
- [ ] `GET /analytics/reports/{requestId}/job-status`
- [ ] `GET /analytics/reports/{requestId}/status/{lane}`
- [ ] `POST /analytics/results/building-level-slice-count`
- [ ] `POST /analytics/results/csv-data-export`
- [ ] `POST /analytics/results/data-export`
- [ ] `POST /analytics/results/discrete-data`
- [ ] `POST /analytics/results/mode`
- [ ] `POST /analytics/results/sale-comps-quick-stats`
- [ ] `POST /analytics/results/time-series`
- [ ] `POST /analytics/results/undisclosed-availability`
- [ ] `POST /analytics/sale-comp-twelve-month`
- [ ] `POST /analytics/scatter-transactions`
- [ ] `POST /analytics/secure-property/benchmarking-segmentation-trend`
- [ ] `POST /analytics/secure-property/benchmarking-trend`
- [ ] `POST /analytics/secure-property/hospitality-day-of-week`
- [ ] `POST /analytics/secure-property/hospitality-geography-context`
- [ ] `POST /analytics/secure-property/hospitality-historical-daily`
- [ ] `POST /analytics/secure-property/hospitality-segmentation-monthly`

## news (25)

- [ ] `POST /news/articles/combined-search`
- [ ] `POST /news/articles/search`
- [ ] `GET /news/articles/{articleId}`
- [ ] `GET /news/authors/{authorId}`
- [ ] `GET /news/categories`
- [ ] `POST /news/companies/search`
- [ ] `POST /news/email`
- [ ] `POST /news/feed`
- [ ] `GET /news/home/belt`
- [ ] `GET /news/home/categories`
- [ ] `GET /news/home/market-videos`
- [ ] `GET /news/home/powerbroker`
- [ ] `GET /news/home/top`
- [ ] `POST /news/home/top-cached`
- [ ] `POST /news/impressions`
- [ ] `GET /news/markets`
- [ ] `GET /news/most-viewed`
- [ ] `GET /news/previews/{previewId}`
- [ ] `POST /news/properties/search`
- [ ] `GET /news/properties/{propertyId}`
- [ ] `GET /news/regions`
- [ ] `GET /news/saved-searches`
- [ ] `POST /news/saved-searches`
- [ ] `DELETE /news/saved-searches/{id}`
- [ ] `GET /news/saved-searches/{id}`

## exports (17)

- [x] `POST /exports/available-fields`
- [x] `POST /exports/create`
- [x] `POST /exports/fields-lookup`
- [ ] `POST /exports/for-sale`
- [x] `GET /exports/layouts`
- [ ] `POST /exports/layouts/delete`
- [ ] `POST /exports/layouts/save`
- [ ] `POST /exports/nearby-sales`
- [ ] `POST /exports/prior-sales`
- [ ] `POST /exports/properties`
- [ ] `POST /exports/property-owners`
- [ ] `POST /exports/public-record`
- [ ] `POST /exports/sale-comps`
- [ ] `POST /exports/sale-comps-companies`
- [x] `POST /exports/static-reference-data`
- [ ] `POST /exports/unit-mix`
- [ ] `POST /exports/unit-mix-at-sale`

## parcels (15)

- [ ] `GET /parcels/canada/properties/{propertyId}`
- [ ] `PUT /parcels/grid-layouts`
- [ ] `GET /parcels/grid-layouts/{groupTag}`
- [ ] `DELETE /parcels/grid-layouts/{groupTag}/{subgroupTag}/{i}`
- [ ] `POST /parcels/image-alley-images`
- [ ] `POST /parcels/image-list`
- [ ] `POST /parcels/search-details`
- [ ] `POST /parcels/taxes`
- [ ] `POST /parcels/transactions`
- [ ] `POST /parcels/transactions/ids`
- [ ] `GET /parcels/{parcelId}`
- [ ] `GET /parcels/{parcelId}/carousel-images`
- [ ] `GET /parcels/{parcelId}/sales`
- [ ] `GET /parcels/{parcelId}/taxes`
- [ ] `GET /parcels/{parcelId}/title`

## cmbs (14)

- [ ] `GET /cmbs/collaterals/{propertyLoanCollateralId}`
- [ ] `GET /cmbs/collaterals/{propertyLoanCollateralId}/with-tenants`
- [ ] `POST /cmbs/contacts`
- [x] `POST /cmbs/financials`
- [ ] `GET /cmbs/loans/{propertyLoanId}`
- [ ] `GET /cmbs/loans/{propertyLoanId}/commentary`
- [ ] `GET /cmbs/loans/{propertyLoanId}/contacts`
- [ ] `GET /cmbs/loans/{propertyLoanId}/performance`
- [ ] `GET /cmbs/loans/{propertyLoanId}/portfolio-collateral`
- [ ] `GET /cmbs/loans/{propertyLoanId}/prepayment-periods`
- [ ] `GET /cmbs/properties/{propertyId}/commentary`
- [x] `GET /cmbs/properties/{propertyId}/history`
- [x] `GET /cmbs/properties/{propertyId}/multi-loan`
- [ ] `GET /cmbs/properties/{propertyId}/notes`

## lease-comps (11)

- [ ] `GET /lease-comps/{leaseCompId}/contacts`
- [ ] `GET /lease-comps/{leaseCompId}/context`
- [ ] `GET /lease-comps/{leaseCompId}/documents`
- [ ] `GET /lease-comps/{leaseCompId}/header`
- [ ] `GET /lease-comps/{leaseCompId}/images`
- [ ] `GET /lease-comps/{leaseCompId}/market-at-lease`
- [ ] `GET /lease-comps/{leaseCompId}/notes`
- [ ] `GET /lease-comps/{leaseCompId}/space`
- [ ] `GET /lease-comps/{leaseCompId}/tenant`
- [ ] `GET /lease-comps/{leaseCompId}/terms`
- [ ] `GET /lease-comps/{leaseDealId}/sources`

## spaces (11)

- [ ] `GET /spaces/{spaceId}/detail`
- [ ] `GET /spaces/{spaceId}/documents`
- [ ] `GET /spaces/{spaceId}/floor-plan-images`
- [ ] `GET /spaces/{spaceId}/floor-plans`
- [ ] `GET /spaces/{spaceId}/highlights`
- [ ] `GET /spaces/{spaceId}/images`
- [ ] `GET /spaces/{spaceId}/leasing-contacts`
- [ ] `GET /spaces/{spaceId}/notes`
- [ ] `GET /spaces/{spaceId}/photos`
- [ ] `GET /spaces/{spaceId}/prior-tenant`
- [ ] `GET /spaces/{spaceId}/update-info`

## comps (10)

- [ ] `POST /comps/grid`
- [ ] `POST /comps/map`
- [ ] `GET /comps/properties/{propertyId}/company-comp-sets`
- [ ] `GET /comps/properties/{propertyId}/context`
- [ ] `GET /comps/properties/{propertyId}/info`
- [ ] `POST /comps/property-lookup`
- [ ] `POST /comps/search`
- [ ] `POST /comps/summary`
- [ ] `GET /comps/surveys`
- [ ] `PATCH /comps/surveys`

## surveys (10)

- [x] `GET /surveys`
- [ ] `GET /surveys/criteria`
- [ ] `GET /surveys/filter-mode`
- [ ] `POST /surveys/open`
- [ ] `GET /surveys/public-record`
- [ ] `GET /surveys/public-record/criteria`
- [ ] `POST /surveys/public-record/open`
- [ ] `POST /surveys/public-record/save`
- [ ] `POST /surveys/save`
- [ ] `POST /surveys/save-by-property-ids`

## report-wrangler (9)

- [ ] `POST /report-wrangler/generate`
- [ ] `GET /report-wrangler/jobs/{jobId}/download`
- [ ] `GET /report-wrangler/jobs/{jobId}/status`
- [ ] `POST /report-wrangler/print`
- [ ] `POST /report-wrangler/print-xlsx`
- [ ] `DELETE /report-wrangler/report-builder/opt-in-status`
- [ ] `GET /report-wrangler/report-builder/opt-in-status`
- [ ] `PUT /report-wrangler/report-builder/opt-in-status`
- [ ] `POST /report-wrangler/wizard/generate`

## favorites (8)

- [x] `GET /favorites`
- [ ] `POST /favorites/add`
- [ ] `POST /favorites/clear`
- [ ] `GET /favorites/for-sale`
- [ ] `POST /favorites/for-sale/add`
- [ ] `POST /favorites/for-sale/clear`
- [ ] `POST /favorites/for-sale/remove`
- [ ] `POST /favorites/remove`

## funds (7)

- [ ] `GET /funds/{fundKey}/acquisition-date`
- [ ] `GET /funds/{fundKey}/contact-summary`
- [x] `GET /funds/{fundKey}/detail`
- [ ] `GET /funds/{fundKey}/manager-locations`
- [ ] `GET /funds/{fundKey}/raising`
- [ ] `GET /funds/{fundKey}/series`
- [ ] `GET /funds/{fundKey}/user-contact`

## gateway (5)

- [ ] `GET /gateway/bob-intercept`
- [ ] `DELETE /gateway/client-logos/{clientId}`
- [ ] `GET /gateway/client-logos/{clientId}`
- [ ] `POST /gateway/product-cookie`
- [ ] `POST /gateway/search-criteria`

## loans (5)

- [ ] `GET /loans/properties/{propertyId}`
- [x] `GET /loans/properties/{propertyId}/overview`
- [ ] `GET /loans/{propertyLoanId}`
- [ ] `GET /loans/{propertyLoanId}/collaterals/{propertyLoanCollateralId}/properties`
- [ ] `GET /loans/{propertyLoanId}/contacts`

## email (4)

- [ ] `GET /email/recipient-suggestions/lease-comps/{leaseCompId}`
- [ ] `GET /email/recipient-suggestions/properties/{propertyId}`
- [ ] `GET /email/recipient-suggestions/sale-comps/{saleCompId}`
- [ ] `GET /email/recipient-suggestions/spaces/{spaceId}`

## admin (3)

- [ ] `GET /admin/cache/reset`
- [ ] `GET /admin/location-filter-preferences/clear`
- [ ] `GET /admin/terms-of-use-acceptance/clear`

## attachments (2)

- [ ] `GET /attachments/{attachmentId}/types/{attachmentTypeId}/download`
- [ ] `GET /attachments/{attachmentId}/types/{attachmentTypeId}/image-alley`

## location-filter-preferences (2)

- [x] `GET /location-filter-preferences`
- [x] `PUT /location-filter-preferences`

## lookups (2)

- [ ] `GET /lookups/hotel-brands`
- [ ] `GET /lookups/hotel-parent-companies`

## maps (2)

- [ ] `GET /maps/location-analytics-tile`
- [ ] `POST /maps/print-request`

## public-record-uk (2)

- [ ] `GET /public-record-uk/parcel-groups/{key}`
- [ ] `GET /public-record-uk/properties/{propertyId}/parcel-groups`

## space-confirmations (2)

- [ ] `POST /space-confirmations`
- [ ] `POST /space-confirmations/preview`

## brokers (1)

- [ ] `GET /brokers/locations/{locationId}`

## currency (1)

- [ ] `GET /currency/daily-conversion-rates`

## events (1)

- [ ] `POST /events`

## postal-codes (1)

- [ ] `GET /postal-codes/{postCodeId}/bounds`
