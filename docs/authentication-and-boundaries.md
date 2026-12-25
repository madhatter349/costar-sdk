# Authentication, access boundaries, and errors

## Authentication requirements

The MCP server does not authenticate to CoStar. It calls a local bridge that
executes a request inside the already logged-in browser page.

| Requirement | Evidence / rule |
|---|---|
| Session owner | Native Chrome on the Linux laptop at home IP `24.44.21.56` |
| Session storage | Browser only; never copy the Mac jar or export cookies |
| Login | Performed by the normal browser flow, never by an MCP tool |
| Required app headers | `csappfeaturescontrol`, `csformattingprefs`, `csbuild` |
| Required Referer | A current search page, e.g. `https://product.costar.com/search/multi-family/list-view/properties` |
| Origin | `https://product.costar.com` |
| Base URL | `/home/api/v1` |
| `/bff2` | Not used by the current app; no fallback |

In V2, all 6 `search/properties/count` calls and all 5
`search/properties/list` calls carried all three signed headers and a Referer.
The headers are minted by the app's own request; the bridge should harvest
them from the app's own `/home/api/v1` call and fail closed if absent.

## Access boundaries

### Read-only by default

Allowed in the core tool set:

- search/list/count/by-ids
- property owners and contacts
- loan overview, CMBS history, multi-loan
- property sale, prior sales, nearby comparables
- building/header/unit-mix/land/construction events
- property changes
- market conditions, demographics, traffic, transit, assessment
- owner aggregation and sale-comp searches

Explicitly outside the default read-only tool set:

- saved-search create/update/delete
- favorites add/remove
- exports and downloads
- notes, feedback, email
- login/logout/refresh
- any `PUT`, `PATCH`, or `DELETE`

### Request budget

- One tool call makes at most its documented endpoint calls (1–5).
- `page_size` maximum 100.
- `by-ids` and sale-comp key ids maximum 100 per call.
- No retries after a 403.
- No background polling.
- No parallel fan-out against the same CoStar session.

### Home-IP and browser boundaries

- All production collection must originate from the Linux laptop through home
  IP `24.44.21.56`.
- Do not route CoStar traffic through the VPS.
- Use native Linux Chrome with a normal Linux identity; no Mac UA/platform/WebGL
  spoof and no session transplantation.
- Keep the Mac diagnostic session open until the Linux handoff is complete, but
  do not use Mac cookies on Linux.

### Data boundaries

- No raw cookies, JWTs, OTPs, or property values in GitHub.
- Sanitized fixtures use `<string>` / `0` placeholders.
- MCP output is the API payload; do not persist it outside the host unless the
  host explicitly chooses to.

## Error handling

| Condition | MCP error code | Retry? | Action |
|---|---|---|---|
| Input fails schema | `VALIDATION_ERROR` | no | fix caller |
| 401 or no session | `AUTH_REQUIRED` | no | report; normal login is a separate confirmed flow |
| 403 from CoStar | `ACCESS_REFUSED` | **no** | stop immediately, report endpoint |
| 404 / missing property | `NOT_FOUND` | no | return not found |
| 429 | `RATE_LIMITED` | at most once | only within bridge budget |
| 5xx / malformed JSON | `UPSTREAM_ERROR` | no | report; do not loop |
| Missing expected key | `SCHEMA_DRIFT` | no | stop; update capture |
| No bridge | `BRIDGE_UNAVAILABLE` | no | report |

An MCP tool failure should use `isError: true` and a structured text payload:

```json
{
  "ok": false,
  "error": {
    "code": "ACCESS_REFUSED",
    "http_status": 403,
    "endpoint": "POST /home/api/v1/search/properties/count",
    "retryable": false
  }
}
```

The response is read-only, but a 403 is an account signal: **stop, do not
switch endpoints, do not retry, and do not attempt a legacy `/bff2` call**.
