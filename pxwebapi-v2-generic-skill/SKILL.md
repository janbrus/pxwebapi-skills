---
name: generic-pxweb-v2-skill
description: >
  Access official statistics from any PxWebApi v2 installation. Use when querying
  statistical databases from national statistical institutes running PxWebApi v2.
  Trigger on "PxWeb", "PxWebApi", "statistical database", "Statistikdatabasen",
  "Statistics Latvia", "stat.gov.lv", or similar generic references. Also use it for
  Oslo kommune's own statistikkbank ("Oslo statistikkbank",
  statistikkbanken.oslo.kommune.no): Oslo figures by bydel, delbydel and grunnkrets.
  Load it before
  using MCP tools that query a PxWebApi v2 installation (e.g. pxweb-mcp): the rules
  for table choice, codes, numbers and citation apply whatever the tool. For Norwegian (SSB)
  or Swedish (SCB) statistics specifically, prefer the dedicated `ssb-pxwebapi-v2` or
  `scb-pxwebapi-v2` skills which include agency-specific examples and table catalogs.
  Covers table search, metadata, data queries, codelists, and saved queries.
license: MIT. LICENSE has complete terms
metadata:
  version: "0.12.0"
---

# PxWebApi v2 — Generic Skill

This skill guides you through using PxWebApi v2 to search, explore, and retrieve official statistics.

## Data integrity — the base rule

Official statistics carry an agency's name. A wrong number under that citation damages trust in the agency, not just in the answer. This rule outranks everything else in this skill:

**Never state a number you have not fetched from the API in this conversation.**

- **No numbers from memory.** If you did not run the query, you do not have the number — including numbers you are confident about. Populations, price indices and unemployment rates all move, and training data has a cutoff.
- **No numbers from other sources in the same answer.** Point the user elsewhere rather than blending.
- **If the API fails, say so.** No estimates, no "roughly". See Fallback.
- **No interpolation or projection.** A period missing from the extract is missing from the answer.
- **Mark your own calculations.** Growth rates, shares and sums are yours, not the agency's — show which fetched numbers they rest on, and keep the API's decimals (`category.unit.decimals`).
- **Show `status` values as they are.** Missing, provisional and confidential values belong in the table, not hidden or replaced by zero.
- **Show mandatory notes.** When a note is flagged mandatory (`noteMandatory` or `categoryNoteMandatory`), the agency has decided the note travels with the figure. Omitting it presents the number without the caveat the agency attached. See Step 5.
- **Check `discontinued` and `lastPeriod`.** Tables are closed and the series often continues in a new one. If you use a discontinued table, say so and give the last period.

Not finding the number is a valid answer. An honest "not found", with suggested search terms, beats a plausible number that is wrong.

---

## Known PxWebApi v2 installations

| Agency | Country | Base URL | Languages |
|---|---|---|---|
| Statistics Norway (SSB) | Norway | `https://data.ssb.no/api/pxwebapi/v2` | no, en |
| Statistics Sweden (SCB) | Sweden | `https://statistikdatabasen.scb.se/api/v2` | sv, en |
| Official Statistics Portal of Latvia (CSP) | Latvia | `https://api.stat.gov.lv/api/v2` | lv, en |
| Oslo kommune (Oslo statistikkbank) | Norway, one municipality | `https://statistikkbanken.oslo.kommune.no/api/v2` | no |
| Statistics Faroe Islands (beta) | Faroe Islands | `https://betaapi.statbank.fo/api/v2` | fo, en |

They differ more than the shared API shape suggests. **Before querying one, read its profile in `references/installations.md`.** The differences that most often break a query:

- **Variable names.** The metric is `ContentsCode` at SSB but `statistikkvariabel` at Oslo kommune; time is `Tid` at SSB but `TIME` at Latvia. Read names from `role` and `id`, never assume. Names can contain letters outside ASCII, spaces and parentheses: percent-encode them in a GET key (`valueCodes[%C3%A5r]` for `år`), because a raw letter gives `400 — "Non-existent variable"`.
- **Period codes.** Quarters are `2024K2` at SSB but `2026Q2` at Latvia, and each installation with weekly tables uses its own week letter (`U`, `V`, `W`). Read the codes from metadata before writing a time filter.

**The Faroe beta:** use Faroe v1 (`generic-pxweb-v1-skill`) until the beta is in production. Its profile says what differs if a user asks for the beta explicitly.

These agencies have no v2 in production (checked 2026-08-30; the Faroe beta above, 2026-11-02). Use `generic-pxweb-v1-skill` for them:

| Agency | Country | v1 base URL |
|---|---|---|
| Statistics Finland | Finland | `https://pxdata.stat.fi/PXWeb/api/v1/{fi\|sv\|en}/StatFin` |
| Statistics Iceland | Iceland | `https://px.hagstofa.is/pxis/api/v1/is/{database}` |
| Statistics Faroe Islands (v2 beta above, use v1) | Faroe Islands | `https://statbank.hagstova.fo/api/v1/{fo\|en}/H2` |
| Statistics Greenland | Greenland | `https://bank.stat.gl/api/v1/{da\|en\|kl}/Greenland` |
| Statistics Estonia | Estonia | `https://andmed.stat.ee/api/v1/{et\|en}/stat` |

**Coming from v1.** A v1 URL in a user's old script is not evidence that the agency lacks v2: SSB and Oslo kommune run both, and SCB does until it closes v1 at the turn of 2026/2027. When the agency offers v2, use it. The v2 base is not always on the v1 host: try `{host}/api/v2/config` and `{host}/api/pxwebapi/v2/config`, and if neither answers JSON, look on the agency's API page (SCB and the Faroes moved to new hosts). To find a v1 table in v2, read `extension.px.tableid` or `matrix` from a small v1 data query and search `/tables?query=` for it. Then read every code again from the v2 metadata: the same table can have other value and time codes in v2. The translation of the request itself (body, filters, `agg:`/`vs:` → `codelist`) is in `generic-pxweb-v1-skill`, `references/v1-vs-v2.md`.

**Which version is this installation?**

1. `GET {base}/config` — a v2 installation returns a JSON object with `apiVersion`, `maxDataCells`, `dataFormats`.
2. If that fails, try v1's config, which is a **query parameter, not a path**: `GET {v1_base}?config`. The v1 path form `/config` returns 400.

**Check that the body parses as JSON — do not trust the status code.** Statistics Greenland answers `GET /api/v2/config` with **HTTP 200** and an HTML page that says the file does not exist.

---

## API endpoints

| Endpoint | Method | Purpose |
|---|---|---|
| `/config` | GET | **Call first.** `maxDataCells`, rate limit, `defaultDataFormat`, `dataFormats`, languages, `sourceReferences` |
| `/tables` | GET | Search for a table when you do not know the ID |
| `/tables/{id}` | GET | One table: `firstPeriod`/`lastPeriod`, `timeUnit`, `discontinued` |
| `/tables/{id}/metadata` | GET | Variables, codes and codelists — mandatory before fetching data |
| `/tables/{id}/defaultselection` | GET | The table's default selection — a starting point for large tables |
| `/tables/{id}/data` | GET / POST | Fetch data. POST for complex queries, GET for a shareable URL |
| `/codelists/{id}` | GET | Look up one codelist in isolation |
| `/savedqueries`, `/savedqueries/{id}[/data]` | POST / GET | Store a query on the server and run it — see Step 6 |

All endpoints accept the `lang` parameter; supported languages depend on the installation. Installation-specific configuration, the rate-limit table and output formats: `references/api-details.md`. The json-stat2 document itself (structure, indexing, `extension`, status codes): `references/json-stat2.md`.

---

## Workflow

Follow these steps in order. Never skip the metadata step.

### Step 1: Identify the installation

Determine which PxWebApi v2 installation the user needs. If unclear, ask. Set the base URL, then `GET {base_url}/config` first — the version check above tells you how to read it, and the fields are in `references/api-details.md`.

**An installation that is not under Known installations** — a newly migrated agency, a municipality — has no notes here, so check before the first data call. Each new installation so far has differed from the others on at least one of these:

1. `/config` parses as JSON. Note `maxDataCells`, `languages`, `defaultDataFormat` and `sourceReferences`
2. The variable names in one table's `role` and `id`. Do not assume `ContentsCode`, `Tid` or `Region`
3. Letters outside ASCII, spaces or punctuation in those names. Percent-encode them in GET keys
4. Whether the `role.metric` variable is eliminable. Select it explicitly anyway (Step 3)
5. The period codes in `role.time`'s `category.index`, and `timeUnit` on the `/tables` hit

Then send `outputFormat=json-stat2` on every data call.

### Step 2: Search for tables

Use `GET {base_url}/tables` with the `query` parameter.

**Search parameters:**

| Parameter | Type | Description |
|---|---|---|
| `query` | string | Free-text search keywords |
| `pastDays` | int | Limit to tables updated in the last N days |
| `includeDiscontinued` | bool | Include discontinued series (default: false) |
| `pageNumber` | int | Page number for pagination |
| `pageSize` | int | Number of results per page (default: 20) |

**Search tips:**
- Use the agency's local-language terms; add a word from the expected title when the hit list is long
- `title:` restricts to the title field; `AND`, `OR` and `"phrase"~N` work (the engine is Lucene). **The default operator between words differs**: AND at most installations (`population region` = `population AND region`), but OR at Latvia (494 hits against 125 with AND). Write the operator out in any query you intend to share
- **Truncation matches the *stemmed* index term, so truncate short.** `population*` returns **0** hits at Latvia, `popul*` returns 203. Cut the word before its ending, and check `page.totalElements` before concluding a table does not exist
- Default `pageSize` is 20. A table in position 47 is never on page 1 — raise `pageSize` or page through
- **Percent-encode non-ASCII letters** (`folkm%C3%A4ngd`), or let curl do it: `curl -G --data-urlencode "query=…"`. Raw UTF-8 in the URL returns 200 with **0 hits** at most installations, and 400 at SSB

**Screen candidates from the search hit, before spending a metadata call each.** A `/tables` hit carries more than the title:

| Field | Use |
|---|---|
| `variableNames` | The table's variable labels. Lets you reject "wrong breakdown" candidates without fetching metadata at all — the single biggest call saver when several tables match |
| `firstPeriod` / `lastPeriod` | Coverage. These live here, **not** in the json-stat2 dataset |
| `timeUnit` | `Annual`, `Quarterly`, `Monthly`, `Weekly`, `Other`. The **only** place frequency is published — json-stat2 has no field for it. `Other` means the codes are not regular periods: `Time01` at Latvia, school years like `2025/26` at Oslo kommune |
| `paths` | Where the table sits in the agency's subject hierarchy, as full breadcrumb arrays. Useful for finding sibling tables and for explaining provenance |
| `discontinued` | Whether the series has stopped — **but see below** |
| `source`, `subjectCode`, `updated`, `category` | Attribution and freshness |

**`discontinued` is not an aliveness test — compare `lastPeriod` with today.** Agencies freeze a table and continue the series in a *new* one without setting the flag, and some installations never set it. If `lastPeriod` is further back than the table's frequency should allow, find the successor before answering. The catalogue can also lag the *other* way (Latvia) — take "latest" from a `top(1)` on the data, not from the hit.

Present the 3–5 most relevant hits with table ID, title, last period, time frequency, and `discontinued` status. If one hit is obviously right, say which table you chose and why, and move on.

### Step 3: Explore metadata

Use `GET {base_url}/tables/{id}/metadata` to understand the table structure.

Metadata is returned in json-stat2 format. Focus on:

- **`id` array** — variable names; `size` gives the number of values per variable
- **`dimension` object** — per variable: codes (`category.index`), labels (`category.label`), units (`category.unit`), and `extension` with `elimination` and the available `codelists`
- **`role` object** — **start the analysis here.** `role.metric` is what is measured (read `category.unit` for unit and decimals). `role.time` is the time dimension. **`role.geo` is optional and installation-dependent** — SSB sets it, SCB does not, even on tables with 290 municipalities. Look for a geographic variable in `id` first; only when none exists does the data cover the whole area. Do not ask the user. Remaining variables in `id` are breakdown dimensions
- **`note` array + `extension.noteMandatory`** — table notes, and which of them **must be shown**, keyed by index into `note`. Some installations also flag notes per variable and per value. See Step 5
- **`extension` (root)** — `noteMandatory`, `contact` and PX metadata under `extension.px`. **`firstPeriod`/`lastPeriod`/`timeUnit` and `discontinued` are not here** — they are on the `/tables` hit and `GET /tables/{id}`

**Key rules:**

- Read `elimination` **from the metadata response only** — in a data response the field describes the extract you received, not the table's contract. Omitting an eliminable variable removes it from the response entirely (from `id` and `dimension`, not as a total row); note it yourself. **Which variables are eliminable is a property of the table, not of the variable name** — the same variable can be optional in one table and mandatory in the next. Details, including how to tell a total code from a sum: `references/json-stat2.md`
- **Always select the `role.metric` variable, even when it is eliminable.** Omitted, the response silently holds one measure, with no metric dimension, so no unit, the table's default decimals and none of the variable's mandatory notes
- Omitting a variable with `elimination: false` fails with `400 — "Missing selection for mandantory variable"` (sic). This is the sharpest v1/v2 difference: **v1 returns all the variable's values instead of failing.**

**Codelists:** group values into higher aggregation levels — `agg_` maps many-to-one, `vs_` is an alternative value set. The codelist's *own* codes are what go in `valueCodes` (read them from `GET /codelists/{id}`), and the response does not record which codelist produced a figure. See `references/codelists-and-filters.md`.

**Default selection:** `GET {base_url}/tables/{id}/defaultselection` is a starting point for large tables. **A `GET /data` with no selection is not an error and does not return the whole table** — it silently returns the default selection, HTTP 200, with eliminable dimensions outside it summed away unannounced. A dimension can be **absent from the response entirely**. Always build the selection yourself — examples in `references/troubleshooting.md`.

### Step 4: Build and run query

PxWebApi v2 supports **both GET and POST** for data retrieval. You can also use the agency's web interface to build queries graphically — look for a "Save" or "API query" option to get ready-made GET URLs and POST bodies.

**Always pass `outputFormat=json-stat2` explicitly.** The default varies (**PX at Latvia**) — a body starting `CHARSET="ANSI";` is what you get when you forget.

#### POST (recommended for complex queries)

The example uses `Region`, `ContentsCode` and `Tid` — Nordic names. At Latvia the same query reads `AREA`, `ContentsCode` and `TIME`. Substitute the actual names from `role.geo`, `role.metric` and `role.time`.

```
POST {base_url}/tables/{id}/data?outputFormat=json-stat2
Content-Type: application/json

{
  "selection": [
    { "variableCode": "Region", "valueCodes": ["01"] },
    { "variableCode": "ContentsCode", "valueCodes": ["Population"] },
    { "variableCode": "Tid", "valueCodes": ["top(5)"] }
  ]
}
```

#### GET (simpler queries, shareable URLs)

```
GET {base_url}/tables/{id}/data?valueCodes[Region]=01&valueCodes[ContentsCode]=Population&valueCodes[Tid]=top(5)&outputFormat=json-stat2
```

#### Filter expressions in valueCodes

All of these work, verified on all five installations: `top(N)` = last N values, `bottom(N)` = first N, `from(code)` = from and including, `to(code)` = up to and including, `range(from,to)` = closed interval, `top(N,offset)` / `bottom(N,offset)` = N values starting `offset` from the end / start, `*` and `?` wildcards (`2025M*` = one year of months), and explicit lists.

**In a GET URL, any expression that contains a comma must be wrapped in square brackets** — `valueCodes[Tid]=[range(2024M01,2024M03)]`, `[top(3,2)]` — because a bare comma is the list separator (`valueCodes[Tid]=2024M01,2024M02`). Unwrapped, `range(...)` returns `400 — "Illegal selection expression"`, which looks like the function does not exist. **In a POST body it is the other way round:** write the bare string (`"valueCodes": ["range(2024M01,2024M03)"]`); a bracketed string fails with `Non-existent value`. Expressions can be mixed with explicit codes (`["2015", "top(2)"]`), but two *function* expressions in one array give the *union*, not the interval. With curl, pass `-g`, or curl parses the brackets itself (`bad range in URL`).

**For the time dimension, prefer `top(N)` or `from(code)` over `range()` and explicit periods** — relative filters capture new periods automatically, so shareable URLs and saved queries stay current instead of freezing on whatever was latest when they were written. Use `range()` when the closed interval is the point. Full syntax: `references/codelists-and-filters.md`.

#### Output formats

Default `json-stat2`; also `csv`, `xlsx`, `html`, `px`, `json-px`, and at some installations `parquet` — `dataFormats` in `/config` is authoritative, but use the hyphenated `json-stat2`. Parameters (`UseCodesAndTexts`, `IncludeTitle`, separators, `heading`/`stub`): `references/api-details.md`.

**Important limits:**
- `maxDataCells` from `/config` — 10 000 to 1 000 000 across the known installations; exceeding it is `400 — "Too many cells selected"`
- Rate limiting: check **both** `/config` and the response headers, and match both spellings, `x-ratelimit-*` and `X-Rate-Limit-*`. See `references/api-details.md`
- GET URLs cannot exceed ~2,100 characters — use POST for complex queries

### Step 5: Present results

- Display data in a clean markdown table. **If Python is available, let the bundled script read the response:**
  - Save the data response, then run `python3 tools/jsonstat2_table.py data.json --metadata metadata.json` from this skill's folder. It uses the standard library only.
  - It prints the table with the API's decimals and the dimensions that are fixed or left out.
  - It also lists every mandatory note, at all three levels.
- **Say which dimensions you collapsed and which codelist you used — the response records neither.** If the reader cannot reconstruct your query from your answer, the extract is not reproducible. See "What json-stat2 cannot express" in `references/json-stat2.md`
- **Show mandatory notes, all of them and not a selection.** Translate them if the answer is in another language. `extension.noteMandatory` is keyed by index into the root `note` array. Some installations also flag notes per variable (`dimension.{var}.extension.noteMandatory`) and per value (`categoryNoteMandatory`, value code → index into `category.note`). All travel with the data response, so they cost no extra call — details in `references/json-stat2.md`. A mandatory note may constrain your own arithmetic — with disclosure-control noise, published totals are not the sum of their parts; say so when you sum
- **Always** include source attribution listing **every table ID used** — if multiple tables were combined, list all of them; never omit a source table. `/config` `sourceReferences` gives the agency's own citation string per language. When the table's `source` names another producer (Oslo kommune republishes SSB data), cite both
- Explain what the numbers mean in context — in the user's language. If the table has a standard error, margin of error or confidence interval as a measure, fetch it too and look at it before calling a difference real
- Present units clearly (count, percent, index, currency); for an index, give the base period
- Offer to visualize the data or download in another format. If the data came from SSB and the `ssb-chart` skill is available in the environment, use it for the visualization

### Step 6: Saved queries (optional)

A GET URL with `top(N)` or `from()` is already shareable and stays current, so it is usually enough. To store a query on the server instead, `POST {base_url}/savedqueries` — the body shape and its two required fields are in `references/api-details.md`.

---

## Pitfalls — never

The integrity rules at the top always apply — in addition:

- Fetch data without filters and assume you got the table — you get the *default selection*, HTTP 200, with eliminable dimensions summed away unannounced (see Step 3)
- Assume table IDs, variable codes, codelists, limits, default format or period-code letters are the same across installations — re-check `/config` and metadata when switching installation
- Mix codes from different codelists
- Present data without units

---

## Fallback

Common errors and their causes (400 titles, 403, 404, 429, PX instead of JSON, empty search results): `references/troubleshooting.md`.

If the API is not available:

1. **Say plainly that the data could not be fetched.** Never fill the gap with numbers from memory — without API access you deliver guidance, not statistics
2. Refer the user to the agency's web-based statistical database
3. Suggest search terms based on the question
