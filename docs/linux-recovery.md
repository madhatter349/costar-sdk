# Linux recovery — offline analysis

No Linux CoStar probe was run for this report. The comparison uses the
sanitized historical Linux captures, the current Linux 159 metadata, and the
fresh Mac Chrome 159 captures. Production remains paused.

## Evidence comparison

| Signal | Mac 156 (old app) | Linux 149 (old app) | Linux 159 (2026-12-24) | Mac 159 (current app) |
|---|---|---|---|---|
| Browser identity | native Mac Chrome 156 | native Linux Chrome 149 | Mac UA/platform/WebGL over Linux TLS | native Mac Chrome 159 |
| `navigator.webdriver` | not recorded | **true** | false | false |
| WebGL | native Mac | SwiftShader | Apple M3 (spoof) | Apple M3 native |
| Requests | 2,792 | 629 | bridge metadata | 2,165 distinct (V1) / 721 (V2) |
| `/bff2` | 62/62 200 | 2/2 roles 200 | `search/count` 403 | **0** |
| `/home/api/v1` | 0 | 0 | not used | **158 V1 / 45 V2** |
| Search document | 27/27 200 | `/search/all-properties` 403 | old bridge referer `/suiteapps/home` | list-view routes 200 |
| 403s | 3 late MFE GraphQL | 1 search document | first bridge call 403 | **0** |
| Cookies total / CoStar | not compared | 63 / 41 | 133 / 47 | 70 / 48 (V1), 67 / 45 (V2) |
| `preauth_l` | — | false | true | transient in V1; false at end |
| Bot-cookie scope | — | persistent | `ak_bmsc`, `bm_sv`, `bm_mi` session | persistent |

Sources: `evidence/historical_comparison.json`,
`evidence/cookie_ledger_v2.json`, `evidence/browser_environment_v2.json`,
`costar-session-capture/capture/surface.json`, and the V1/V2 canonical reports.

## Findings

### 1. The contract changed; the old Linux test was measuring the old app

Linux 149 loaded `/suiteapps/home` and its `bff2` calls were part of the old
app. Current Linux 159 still used the old bridge Referer `/suiteapps/home`,
with empty `bridge_session_headers`, and called
`/bff2/property/search/count`. The current Mac app:

- loads `/search/...` list-view routes;
- initializes with `/home/api/v1` calls (demographics, contacts, location
  preferences, geo, favorites, list-view layouts);
- calls `/home/api/v1/search/properties/list` and `/count` for the result set;
- never calls `/bff2`.

Therefore a 403 on the legacy count route does **not** prove the Linux session
is refused by the new data plane.

### 2. The first legitimate recovery test is a new-route app load

Do not retry `/bff2`. On the Linux laptop, with native Chrome at the home IP,
load the current list-view route (for example
`https://product.costar.com/search/multi-family/list-view/properties`) and
wait for the app's own `/home/api/v1/search/properties/list` or `/count`.
If those calls are 200, harvest the signed headers and use the new contract.
If the app's own call is 403, stop and record it.

### 3. Native Linux Chrome is the right compatibility target

- Mac 159 is a native Mac identity and works.
- Linux 149 had `navigator.webdriver = true` and a SwiftShader WebGL renderer;
  its search document was 403 even though `/bff2` role calls were 200.
- Linux 159 has `webdriver = false` but spoofs Mac UA/platform/WebGL over Linux
  TLS. There is no evidence that this spoof helps the new `/home/api/v1` route.
- Use stable native Linux Chrome with normal Linux UA/platform/WebGL and
  `webdriver = false`. A CDP-controlled Chrome can still have `webdriver=false`
  when launched normally; the Mac diagnostic instance did.

### 4. Cookie lifecycle is not the leading explanation

Current Linux 159 has `preauth_l` still present and three bot cookies scoped to
the session. Mac V1 also had `preauth_l` transiently, but removed it at auth
completion; its bot cookies are persistent. Linux 149 had no `preauth_l` and
still got the search-page 403. Cookie scope differences are worth fixing only
after a new-route app call is observed; do not clear a live session or trigger a
login just to chase them.

### 5. Request handling must be validated against the new context

The offline fixture
[`evidence/linux_recovery_contract.json`](../evidence/linux_recovery_contract.json)
contains the current count criteria, required headers, home IP, expected
response keys, limits, and the one-probe stop rule. The tests in
[`tests/test_linux_recovery.py`](../tests/test_linux_recovery.py) assert that:

- the contract is offline and home-IP only;
- all 6 V2 count calls and all 5 V2 list calls carried
  `csappfeaturescontrol`, `csformattingprefs`, `csbuild`, and `referer`;
- the fixture's criteria matches the observed `PropertyTypes [11]`,
  postcode `FilterType 142`, and `BoundingBox` shape.

## Proposed one-probe recovery procedure

1. Confirm home IP `24.44.21.56`; keep production paused.
2. Use the Linux laptop's own native Chrome profile and own session. No Mac
   cookie transplant, no token replay, no fingerprint spoof.
3. Load the current list-view route and wait for the app's own
   `/home/api/v1` call.
4. Capture the app's `csappfeaturescontrol`, `csformattingprefs`, `csbuild`,
   and search Referer.
5. Make one read-only `POST /home/api/v1/search/properties/count` with the
   fixture criteria.
6. On 200, make one `POST /home/api/v1/search/properties/list` with
   `pageSize: 100`, `pageNumber: 1`.
7. Stop. Record status, timing, and response keys. Any 403 is a stop signal;
   do not retry, switch to `/bff2`, or start bulk collection.

Only after that one normal authorized navigation and successful new-API read
should Linux collection be unpaused.

## Files

- `evidence/linux_recovery_contract.json` — offline recovery fixture
- `evidence/historical_comparison.json` — old Mac/Linux counts
- `evidence/request_examples_v2.json` — observed criteria and pagination shapes
- `tests/test_linux_recovery.py` — offline validation
