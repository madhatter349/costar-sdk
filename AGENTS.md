# costar-sdk working agreements

## Pinned collection invariant: exports are forbidden (2026-12-26)

Never use CoStar's export functionality for collection or enrichment. No XLSX
exports, no CSV exports, no export jobs, no export-based fallbacks. All fields
must come from authorized direct scraping and existing application data
surfaces. If a field cannot be collected directly, report the limitation.
`/exports/*` remains a capability definition, not a collection path. The live
monitoring engine has no export stage and its config declares
`collection.exports: false`.
