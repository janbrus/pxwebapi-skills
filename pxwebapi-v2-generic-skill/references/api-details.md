# API details (PxWebApi v2)

For the json-stat2 response format (Dataset structure, indexing, status codes) — see `json-stat2.md`. This file covers PxWebApi-specific configuration.

---

## Checking API configuration

Use `GET {base_url}/config` to see current limits. The response shape is the same across installations, but the concrete values are installation-specific. Full response, verified 2026-08-30 (this one from SSB — yours will differ):

```json
{
  "apiVersion": "2.3.2",
  "appVersion": "2.5.0+build.30",
  "languages": [{"id": "no", "label": "Norsk"}, {"id": "en", "label": "English"}],
  "defaultLanguage": "no",
  "maxDataCells": 800000,
  "maxCallsPerTimeWindow": 0,
  "timeWindow": 0,
  "license": "https://www.ssb.no/en/diverse/lisens",
  "sourceReferences": [
    {"language": "en", "text": "Source: Statistics Norway"},
    {"language": "no", "text": "Kilde: Statistisk sentralbyrå"}
  ],
  "defaultDataFormat": "json-stat2",
  "dataFormats": ["json-stat2", "csv", "px", "xlsx", "html", "json-px", "parquet"],
  "features": [{"id": "CORS", "params": [{"key": "enabled", "value": "True"}]}]
}
```

Three things are worth acting on:

- **`sourceReferences` gives you the agency's own citation string, per language.** Use it verbatim in the source line instead of inventing a wording — it is what the agency wants to be cited as.
- **`maxDataCells` varies by 100×** across the known installations (Oslo kommune 1 000 000, SSB 800 000, SCB 150 000, Latvia and the Faroe beta 10 000). Never carry a limit across installations.
- **`defaultDataFormat` and `dataFormats` are per installation.** SSB, SCB and Oslo kommune default to `json-stat2`; **Latvia defaults to `px`**. SSB and Latvia serve `parquet`; SCB and Oslo kommune do not. Read the list before offering a format — and read it critically: Latvia's list contains duplicates and v1-era names (`json_stat2`, `csv3`, `html5_table`) that return 400 when used, and leaves out `parquet`, which works (2026-10-28).

## Verified differences between installations

The SSB, SCB and Latvia columns were observed live on 2026-09-08, except two rows checked on 2026-10-13 and 2026-10-14: `discontinued` and raw UTF-8. The Faroe beta column was measured on 2026-11-02, the Oslo kommune column on 2026-11-26 (all 186 tables in its catalogue). The two xlsx rows were measured on 2026-12-09. The table is the evidence behind every "varies by installation" in `SKILL.md` and behind the per-installation profiles in `installations.md`, which say the same per installation, without the evidence. Search-operator row: `population region` returned 199 at SSB (= AND 199, OR 1 832), 207 at SCB (= AND, OR 1 373), 494 at Latvia (= OR, AND 125) and 13 in the Faroe beta (= AND, OR 382); `folkemengde bydel` returned 7 at Oslo kommune (= AND, OR 81).

| | SSB (Norway) | SCB (Sweden) | CSP (Latvia) | Oslo kommune | Faroe Islands (beta) |
|---|---|---|---|---|---|
| `apiVersion` | 2.3.2 | 2.3.2 | 2.0.0 | 2.3.2 | 2.2.0 |
| `maxDataCells` | 800 000 | 150 000 | 10 000 | **1 000 000** | 10 000 |
| Rate limit announced in | `x-ratelimit-*` headers only (`/config` says 0) | `/config` 30 per 10 s **and** `X-Rate-Limit-*` headers | `/config` 30 per 10 s **and** `x-rate-limit-*` headers | `/config` 30 per 10 s **and** `X-Rate-Limit-*` headers | `/config` **300** per 10 s **and** `x-rate-limit-*` headers |
| `defaultDataFormat` | json-stat2 | json-stat2 | **px** | json-stat2 | json-stat2 |
| `parquet` | yes | no | **yes**, though not in `dataFormats` (2026-10-28) | no | no |
| Metric variable | `ContentsCode` | `ContentsCode` | `ContentsCode` | **`statistikkvariabel`** (also `Statistikkvariabel`, and `CONTENTS` in 4 tables) | **`CONTENTS`** or `measure` |
| Time variable | `Tid` | `Tid` | `TIME` | **`år`** (also `År`, `valgår`, `år, måned`, …) | `year`, `month`, `quarter`, …; **none in about half the tables** |
| Geographic variable | `Region` | `Region` | `AREA` | no fixed name (`bosted`, `geografi`, `region`, …) | no fixed name (`village/city`, `municipalities`, …) |
| `role.geo` set | yes | **no** | yes | **in 2 of 185 tables** | **no** |
| Quarter code | `2024K2` | `2024K2` | `2026Q2` | — (no quarterly tables) | `2023Q4` |
| Week code | `2026U35` | `2026V30` | `2026W13` | — (no weekly tables) | — (no weekly tables) |
| `discontinued` on `/tables` hit | only when `true` | only when `true` | **absent** | only when `true` | **absent** |
| Raw UTF-8 (`ø`, `ä`, `ī`, `ó`) in a URL | 400, HTML page | **200, 0 hits** | **200, 0 hits** | **200, 0 hits**; in a variable code 400 `Non-existent variable` | **200, 0 hits** |
| `/tables/{id}` `lastPeriod` vs data | matches | matches | **lags** the data by months | matches (20 of 20) | matches |
| `range()`/`top(N,offset)` | GET `[range(a,b)]`, POST bare | same | same | same | same |
| Search wildcard on stem | `popul*` ok, `population*` 0 | `folkmäng*` ok, `folkmängd*` 0 | `popul*` ok, `population*` 0 | `folkemengd*` 12, `folkemengde*` 2; `innvandrere*` 0 | `popul*` ok, `population*` 0 |
| Default operator between search words | AND | AND | **OR** | AND | AND |
| 400 payload shape | `type`/`title`/`status` | same | same | same | same |
| Variable / value code case | insensitive | insensitive | insensitive | insensitive (also `ÅR`) | insensitive |
| xlsx data cells (2026-12-09) | numeric | numeric since app 2.8.0 (text before) | numeric | numeric | — |
| xlsx with no selected variable in `stub` (2026-12-09) | **500**, empty body | **500**, empty body | 200 | **500**, empty body | — |
| Expression + explicit code in one `valueCodes` (`2015,top(2)`) | works | works | works | works | works |
| `outputFormatParams` with `json-stat2` | 400 | 400 | 400 | 400 | 400 |
| CSV `Content-Type` charset | `iso-8859-1` | `iso-8859-1` | **`utf-8`, with BOM** | **`windows-1252`**, no BOM | **`utf-8`, with BOM** |
| GET URL over ~2 100 chars | 404, HTML page (2026-10-28) | same | same | same (1 979 chars 200, 2 139 chars 404) | same |
| Repeated value code in one variable | **500**, empty body | **500** in `Tid`/`ContentsCode`, silently dropped in `Region` (2026-10-28) | **500** | **200**, deduplicated (GET and POST) | **200**, deduplicated in every variable |
| `/navigation` (v1 endpoint) | 404 | 404 | 404 | 404 | 404 |

(The last six rows verified 2026-09-09 at SSB, SCB and Latvia.)

Three things are the same at SSB, SCB and Latvia and can be relied on there: the metric variable is `ContentsCode`; the five 400 titles are spelled identically (including `mandantory`); every selection expression — `top()`, `bottom()`, `from()`, `to()`, `range()`, the offset forms, wildcards and explicit lists — works, with the same GET-bracket / POST-bare split. The Faroe beta (2026-11-02) and Oslo kommune (2026-11-26) share the last two, but their metric is `CONTENTS` or `measure` and `statistikkvariabel`. At Oslo four of the five titles were seen: no table there is large enough for `Too many cells selected` (the largest has 787 050 cells).

Fields to expect (values vary — never hardcode):

- `apiVersion` / `appVersion` — the PxWebApi contract version and the deployed build. SSB, SCB and Oslo kommune run API 2.3.2; Latvia runs 2.0.0; the Faroe beta runs 2.2.0
- `license` — the licence the data is published under
- `sourceReferences` — the agency's citation string per language
- `features` — optional capabilities, e.g. CORS

- `maxDataCells` — upper bound on cells per query
- `maxCallsPerTimeWindow` / `timeWindow` — rate-limit window in seconds. **`0` means "not in use", not "unlimited"** — see below
- `defaultLanguage` / `languages` — language IDs accepted by `lang=` parameter
- `defaultDataFormat` / `dataFormats` — formats accepted by `outputFormat=` parameter

---

## Rate limiting — check both places

An installation may announce its rate limit in `/config`, in HTTP response headers, or both — and the header *names* differ. Verified on SSB, SCB and Latvia 2026-09-08, on the Faroe beta 2026-11-02 and on Oslo kommune 2026-11-26:

| Installation | `/config` | Response headers |
|---|---|---|
| SSB (Norway) | `maxCallsPerTimeWindow: 0`, `timeWindow: 0` | `x-ratelimit-limit: 40`, `x-ratelimit-policy: 40;w=60s`, `x-ratelimit-remaining`, `x-ratelimit-resource` |
| SCB (Sweden) | `maxCallsPerTimeWindow: 30`, `timeWindow: 10` | `X-Rate-Limit-Limit: 10s`, `X-Rate-Limit-Remaining: 29`, `X-Rate-Limit-Reset: <ISO timestamp>` |
| CSP (Latvia) | `maxCallsPerTimeWindow: 30`, `timeWindow: 10` | `x-rate-limit-limit: 10s`, `x-rate-limit-remaining`, `x-rate-limit-reset` |
| Oslo kommune | `maxCallsPerTimeWindow: 30`, `timeWindow: 10` | `X-Rate-Limit-Limit: 10s`, `X-Rate-Limit-Remaining`, `X-Rate-Limit-Reset`; a 429 body is plain text, `API calls quota exceeded! maximum admitted 30 per 10s.` |
| Faroe Islands (beta) | `maxCallsPerTimeWindow: 300`, `timeWindow: 10` | `x-rate-limit-limit: 10s`, `x-rate-limit-remaining`, `x-rate-limit-reset` |

Two header schemes, then: SSB's `x-ratelimit-*` (no hyphen inside "ratelimit", limit as a count, window in `-policy`) and the `X-Rate-Limit-*` family at SCB, Latvia and Oslo kommune (limit field carries the *window* `10s`, the count is only in `/config`, and `-Reset` is a timestamp). Match headers case-insensitively and on both spellings — an earlier version of this file said SCB "sends no headers" because it had only looked for the SSB spelling.

So `/config` alone is not enough at SSB, and the headers alone do not give the count at SCB, Latvia and Oslo kommune. Read both on your first real call, and treat a `0` in `/config` as "this installation announces the limit elsewhere" — never as "no limit".

| Header | Example | Meaning |
|---|---|---|
| `x-ratelimit-limit` | `40` | Max calls in the window |
| `x-ratelimit-policy` | `40;w=60s` | Limit plus window length: 40 calls per 60 seconds |
| `x-ratelimit-remaining` | `38` | Calls left in the current window |
| `x-ratelimit-resource` | `SB_API_1MIN` | The limit bucket the call counts against |

Check `x-ratelimit-remaining` before a batch of calls. On `429 Too Many Requests`, wait for the window to reset before retrying.

---

## Output formats

Set `outputFormat` explicitly on every data call — the default is per installation (see the table above), and a forgotten parameter at Latvia returns a PX file with `Content-Type: application/octet-stream`.

| Format | `outputFormat` value | Use |
|---|---|---|
| json-stat2 | `json-stat2` | Machine-readable, rich metadata — what this skill assumes |
| CSV | `csv` | Simple tabular format |
| Excel | `xlsx` | For end users |
| HTML | `html` | Table for display |
| PX | `px` | Traditional PX format |
| JSON-PX | `json-px` | JSON variant of PX |
| Parquet | `parquet` | Columnar binary, for large extracts into pandas/Arrow — SSB and Latvia (unlisted in its `dataFormats`, 2026-10-28), not SCB or Oslo kommune. Beta at PxTools; dimension columns are named by the variable's *label* in `lang` (`quarter` / `kvartal`), not its code (verified 2026-10-02) |

The value is the hyphenated form. Latvia's `dataFormats` also advertises underscore forms (`json_stat2`, `json_stat`) and v1-era names (`csv3`, `html5_table`, `relational_table`); `json_stat2` returns 400 on the same installation that lists it. Trust `/config` for *which* formats exist, and the hyphenated spelling for *how* to ask.

**`outputFormatParams`** (can be combined): `UseCodes`, `UseTexts`, `UseCodesAndTexts`, `IncludeTitle`, `SeparatorTab` / `SeparatorSpace` / `SeparatorSemicolon`. They apply to **csv, html and xlsx only** — sent with `json-stat2` the call is a 400 on all five installations. Without any, csv gives codes, no title and comma as the separator, while xlsx gives texts (SSB, SCB, Latvia and Oslo kommune, 2026-12-09). Several can be given either as a repeated parameter or comma-separated in one (`outputFormatParams=SeparatorSemicolon,UseCodesAndTexts`); both forms work everywhere and the values are not case-sensitive (verified 2026-09-09).

**CSV charset is per installation:** SSB and SCB serve `text/csv; charset=iso-8859-1` (Latin-1); Latvia serves `utf-8` **with a byte-order mark** at the start of the first line — strip it before parsing, or `pd.read_csv(..., encoding="utf-8-sig")`. Oslo kommune serves `windows-1252` (`encoding="cp1252"`), and the variable codes in its header row (`år`, `kjønn`) are not valid UTF-8. Read the `Content-Type` header rather than assuming.

**`heading` and `stub`** (comma-separated lists of variable codes) control the pivot for csv/html/xlsx; `extension.px.heading`/`stub` in metadata is the layout the agency itself intends. Putting *every* variable in `stub` gives one row per observation — the long, pivot-friendly shape pandas and Power BI want. In a POST body the same goes in `placement: {"heading": [], "stub": [...]}` next to `selection`.

**For xlsx, put the time variable in `stub`, together with the variables that have many selected values** (`stub=Region,Tid` at SSB and SCB, where `Tid` can never be left out), so the header has at most 16 columns. The header's columns are the product of the selected values in the variables outside `stub`. xlsx answers 500 with an empty body in two cases:
- No selected variable is in `stub`, at SSB, SCB and Oslo kommune. It happens when the table's `extension.px.stub` is empty, and when every stub variable was left out of the selection.
- The header passes Excel's limit of 16 384 columns, at SSB and SCB (2026-12-14).

For a pivot table, fetch csv in long form instead: long-form xlsx has no header row, and the stub texts stand only on the first row of each block.

---

## Saved queries

A GET URL with `top(N)` or `from()` is already shareable and stays current. A saved query stores the selection on the server instead and gives it an ID. The endpoint exists on all five installations.

```
POST {base_url}/savedqueries
Content-Type: application/json

{
  "tableId": "{id}",
  "language": "en",
  "selection": {
    "selection": [
      { "variableCode": "Region", "valueCodes": ["01"] },
      { "variableCode": "ContentsCode", "valueCodes": ["Population"] },
      { "variableCode": "Tid", "valueCodes": ["top(5)"] }
    ]
  },
  "outputFormat": "json-stat2",
  "outputFormatParams": []
}
```

Both `outputFormat` and `outputFormatParams` are required — pass `outputFormatParams: []` if you need none. Include every non-eliminable variable in the selection, or the call is a 400. Read it back with `GET /savedqueries/{id}` (the definition), `/savedqueries/{id}/selection` and `/savedqueries/{id}/data` (the data, with `top(N)` resolved to the latest periods at each call).

---

## Specification and documentation

- **User guide** — PxTools' PxWebApi v2 guide: https://www.pxtools.net/PxWebApi/documentation/user-guide/ (Markdown source, easier to read programmatically: https://raw.githubusercontent.com/PxTools/pxtools.github.io/main/docs/PxWebApi/documentation/user-guide.md). Query syntax, output formats including parquet, codelists, error codes. SCB publishes the same guide as its *Handbok om att använda PxWebApi v2*.
- **OpenAPI specification** — https://raw.githubusercontent.com/PxTools/PxApiSpecs/master/PxAPI-2.yml, the contract every installation implements.
- **Source code and issues** — https://github.com/PxTools/PxWebApi.

The guide's examples are SSB's. Limits, formats, defaults and spellings vary by installation — the comparison table above is what holds for each, and `/config` outranks both.
