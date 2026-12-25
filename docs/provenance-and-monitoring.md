# Provenance, freshness, and incremental monitoring

## Field provenance

`normalize_property` maps observed list-row fields into `PropertySummary` and
records a `FieldProvenance` for every canonical field:

| Property | Example |
|---|---|
| source | `web_api_v1` |
| endpoint | `POST /home/api/v1/search/properties/list` |
| method | `POST` |
| observed_at | `2026-12-25T15:50:50Z` |
| capture_id | `v1v2` / a future run id |
| raw_field | `BuildingAddress` for `address` |

The raw row remains on `PropertySummary.raw`. `raw` and `provenance` are
excluded from diff comparison so a transport detail never creates a false
change.

`FreshnessPolicy(default_ttl_seconds=..., overrides={"units": 86400})` decides
field freshness. `RecordProvenance.age_seconds()` and
`FieldProvenance.is_fresh()` make age explicit; the SDK never silently treats
an old value as current.

## Deterministic diff

`diff_properties(before, after)` compares typed fields only. A `ChangeSet`
contains `FieldChange(field, old, new, source, endpoint, observed_at)`, and
`to_rows(run_id)` emits rows matching the existing
`pipeline.history.changes` columns:

```text
run_id, observed_at, property_id, field, old, new, layer, source
```

`HistoryLog` is the in-memory ordered history. The host may append these rows
to the permanent SQLite history without changing its schema.

## Efficient monitoring plan

`Monitor.plan(observed_ids, complete=True, max_age_seconds=...)` returns:

- `new_ids`: observed ids not in local state;
- `missing_ids`: local ids absent from a complete membership snapshot;
- `stale_ids`: known ids older than `max_age_seconds`;
- `fetch_ids`: new + stale, the only ids worth hydrating.

The typical run:

1. search/count and read `searchResult.Pins` (page size 100; Pins cap 2,000);
2. build the id set; if saturated above 2,000, partition first;
3. `Monitor.plan(...)`;
4. `get_properties_by_ids(plan.fetch_ids)` in chunks of 100;
5. `Monitor.observe` each property;
6. persist changed rows and deliver only changed/new outcomes.

Existing properties are not fetched again merely because they are still in the
result set. `Monitor.observe` returns `unchanged` without emitting a change.

## Delivery

`delivery_bundle(change_sets)` returns:

- `whatsapp_text`: phone-readable message with before/after values and CoStar
  property links, capped at 3,400 chars;
- `hub_events`: events matching the Hub `/api/intel` activity shape
  (`at`, `property_id`, `field`, `old`, `new`, `layer`, `source`);
- `counts`.

No network call or email is made in `delivery.py`.
