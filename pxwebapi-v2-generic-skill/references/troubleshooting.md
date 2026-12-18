# Troubleshooting PxWebApi v2

Common errors and solutions.

---

## HTTP error codes

### 400 Bad Request

Invalid request. **Diagnose from `title`, not from `detail`** — `detail` is usually absent and, where present, only repeats `title`. The payload is a small JSON object with `type`, `title` and `status`; `type` is a plain string, not a URI, so treat it as a category label rather than as an RFC 7807 problem type.

The exception is an invalid parameter value (`outputFormat=nonsense`, `pageSize=abc`): it comes as `application/problem+json` with `type` as an RFC 9110 URI, `title` «One or more validation errors occurred.» and an `errors` object that names the parameter — `{"errors":{"pageSize":["The value 'abc' is not valid."]}}`. Same on SSB, SCB and Latvia (2026-10-28).

The observed `title` values and what each one means:

| `title` | Cause | Fix |
|---|---|---|
| `Non-existent variable` | A `variableCode` / `valueCodes[…]` key is not in the table | Re-fetch metadata and compare the name. Variable and value codes are **not** case-sensitive (`tid`, `contentscode`, `TOP(1)` all accepted on SSB, SCB and Latvia, 2026-09-09; `ÅR` at Oslo kommune), so this error means the name is wrong, not its case — or that a non-ASCII letter in it was sent raw: `valueCodes[år]` gives this title at Oslo kommune, `valueCodes[%C3%A5r]` works. Codelist IDs *are* case-sensitive — see `codelists-and-filters.md` |
| `Non-existent value` | The variable exists, the value code does not | Check `dimension.{var}.category.index`; watch for codelist prefixes |
| `Missing selection for mandantory variable` | A variable with `elimination: false` was omitted | Add it. Note the API's spelling, `mandantory` (sic) — quote it as-is or a log search won't match |
| `Too many cells selected` | Result exceeds `maxDataCells` from `/config` | Narrow the selection — see "Too many cells" below. Also sets `detail`, which repeats the title |
| `Illegal selection expression` | A function with a comma — `range(a,b)`, `top(N,offset)`, `bottom(N,offset)` — written bare in a **GET** URL | Wrap it in square brackets: `valueCodes[Tid]=[range(2024M01,2024M03)]`. The comma is the GET list separator. In a POST body use the bare string instead — see `codelists-and-filters.md` |
| `Unsupported output format` | `outputFormatParams` sent with json-stat2, or a format the installation does not serve | See "Other causes" below. Also sets `detail`. SSB, SCB and Latvia, 2026-10-28 |
| `Non-existent table` | Unknown table ID. **HTTP 400 from `/data`**, 404 from `/tables/{id}` and `/metadata`; the body says `"status":404` in all three | Search with `/tables?query=` — see 404 below. SSB, SCB and Latvia, 2026-10-28 |
| `Unsupported language` | `lang=` is not in `/config` `languages` — e.g. `lang=en` at Oslo kommune, which is Norwegian only | Use a language from `/config`. SSB, SCB and Oslo kommune, 2026-11-26 |

Useful positive finding: this payload shape is **identical across installations** — all five titles verified on SSB, SCB and Latvia (2026-09-08), including the `mandantory` spelling. Unlike PxWebApi v1 — where several installations return a bare `Bad Request` with no diagnostic and you have to bisect the selection to find the offending part — a v2 400 tells you what went wrong. Read the `title` before changing anything.

**Other causes that surface as one of the titles above:**
- Wrong time format — using `"2024"` in a monthly table (should be `"2024M01"`). Check `timeUnit` on the `/tables` hit; it is not in the json-stat2 document
- Invalid codelist ID — codelist does not exist for this variable
- Missing `OutputFormatParams` in `POST /savedqueries` — the field is required in the request body even when empty. Send `"outputFormatParams": []` if you don't need any. Symptom: `400 — "The OutputFormatParams field is required."`
- `outputFormatParams` sent together with `outputFormat=json-stat2` (or omitted `outputFormat` on a json-stat2-default installation) — the parameters apply to csv, html and xlsx only; with json-stat2 the call is refused with 400 on all three installations (2026-09-09)

**Solution:** Re-fetch metadata and compare variable codes and value codes exactly.

### curl: `bad range in URL` is not an API error

curl treats `[` and `]` as its own globbing syntax, so a URL with `valueCodes[Region]=…` fails locally, before any request is made:

```
curl: (3) bad range in URL position 66:
```

Pass `-g` (`--globoff`), or URL-encode the brackets as `%5B`/`%5D` — the API accepts both. The same applies to bracketed expressions such as `[range(2024M01,2024M03)]`. If you get no JSON at all, check this first.

`-g` does not encode anything else. Non-ASCII letters must be percent-encoded (`ä` → `%C3%A4`), or passed with `curl -G --data-urlencode "query=…"`. Raw UTF-8 fails differently per installation (verified 2026-10-14): a search returns 200 with 0 hits at SCB (`folkmängden`) and Latvia (`iedzīvotāji`, 357 hits encoded), and 400 with an HTML page at SSB (`lønnsindeks`). Oslo kommune answers a raw search like SCB (`kjønn`: 0 hits, 33 encoded), and a raw letter in a variable code with 400 `Non-existent variable` (2026-11-26). A codelist ID with a non-ASCII letter (SCB `vs_CKM02Län`) gives 400.

### 403 Forbidden

Request understood but denied. The table may not be available via API. **Note:** exceeding the cell limit is a **400** in v2, not a 403 — if you are porting knowledge from PxWebApi v1, where the cell-limit response *is* 403, that mapping does not carry over.

### 404 Not Found

Resource does not exist. Wrong table ID, codelist ID, or saved query ID (`Saved query not found`, with `detail`) — **or a GET URL longer than roughly 2 100 characters**, which returns 404 rather than 400 (verified 2026-09-09; the threshold was bisected at SSB, where 400 distinct municipality codes — 2 092 characters — answer and 410 codes — 2 142 characters — do not). The body tells the two apart: a too-long URL gets the web server's HTML page «404 - File or directory not found», not the API's JSON, so JSON with `Non-existent table` means the table is missing and HTML means the URL is too long (SSB, SCB and Latvia, 2026-10-28). Replace long value lists with `*`, `?`, `from()`/`to()`/`[range()]` or a codelist, or switch to POST. The v1 `navigation` endpoint also answers 404 on every v2 installation — the subject hierarchy is in `paths` on each `/tables` hit instead.

**Solution:** Use `GET /tables?query=...` to find the correct ID; if the URL is long, shorten it before concluding the resource is missing.

### 429 Too Many Requests

Rate-limited. The limit is announced in `/config` *or* in `x-ratelimit-*` headers depending on the installation — table and header meanings in `api-details.md`. Run large queries sequentially — wait for one response before sending the next.

### 500 Internal Server Error

**A repeated value code.** Listing the same code twice for one variable — `valueCodes[Region]=0301,0301`, or `["0301", "0301"]` in a POST body — returns 500 with an **empty body**, not a 400 with a diagnostic. Two identical codes are enough. Verified on all three installations 2026-09-09 (SSB `0301,0301`, SCB `2023,2023`, Latvia `2020M01,2020M01`), in both GET and POST. Which variables fail varies: at SCB only `Tid` and `ContentsCode` give 500, while duplicates in `Region`, `Alder` and `Kon` are silently dropped (TAB744, 2026-11-26) — so a list that answers 200 may still hold duplicates. Oslo kommune drops duplicates in every variable tried (`år`, `bosted`, `statistikkvariabel`) and answers 200, GET and POST (2026-11-26).

Overlap between an expression and a plain code is fine: `valueCodes[Tid]=2026,top(1)` answers 200 even when `top(1)` resolves to 2026 — only literal duplicates fail. Deduplicate before sending if you build the selection programmatically, e.g. by unioning code lists from several sources.

### 503 Service Unavailable

The installation is down or reloading. SSB, for instance, refreshes metadata at fixed times each day and the tables are unavailable meanwhile (`api-details.md`). Wait and retry. If it does not come back, apply the fallback in `SKILL.md`: say that the data could not be fetched — never fill the gap from memory.

---

## Common problems

### Too many cells

Cell count = product of number of values per variable. Solution: limit time with `top(N)`, limit region, use codelists for aggregation, select a specific metric value (the `role.metric` variable — `ContentsCode` at SSB and SCB, `statistikkvariabel` at Oslo kommune), or omit variables with `elimination: true`.

**Tip:** Fetch `defaultselection` first — it is designed to stay within the cell limit.

### Empty or unexpected search results

- Try alternative keywords or synonyms in the agency's language
- Use `includeDiscontinued=true` for historical series — but a frozen table is often *not* flagged; compare `lastPeriod` with today (SSB, SCB and Oslo kommune set the key only when it is `true`, Latvia never)
- Check that non-ASCII letters were percent-encoded: a raw `ä` or `ø` in the URL gives 0 hits at SCB, Latvia and Oslo kommune (see the curl section above)
- Check pagination: default `pageSize` is 20 and `page.totalElements` tells you how many hits you have not seen

### Special values in data

`status` maps an index in `value` to a symbol. Read the two separately: a `null` value is a missing figure and the symbol says why, but a status on a cell that **has** a number is a flag (provisional, estimated, a cell note) — show the number with it, do not blank it. Symbols and the evidence are in `json-stat2.md`. They vary per agency and per PX file; never treat one as zero, and treat `-` (PX's nil symbol) as something to show, not to compute with.

### The response is not JSON

A body starting `CHARSET="ANSI";` or served as `application/octet-stream` is a **PX file**: you omitted `outputFormat` on an installation whose `defaultDataFormat` is `px` (Latvia). Add `outputFormat=json-stat2`. An HTML body with HTTP 200 on `/config` means the URL is not a v2 installation at all (Statistics Greenland) — see the version check in `SKILL.md`.

### A `GET /data` with no selection returned "something"

Not an error, and not the whole table: it is the table's default selection, verified 2026-08-30 (SSB) and 2026-11-26 (SCB). SSB 07459 returns `size [360, 1, 1]` — three of its five dimensions, `Kjonn` and `Alder` summed away. SCB TAB6396 returns `size [5, 1, 1, 1, 3]` with `Region` and `UtbildningsNiva` **absent from `id` altogether**, because the default has an empty value list for them. Its `id` also starts `["Fodelseregion", "ContentsCode", …]` where the metadata says `["Region", "Kon", "Alder", …]`, and Latvia reorders too — so index `value` by the `id` of the response you hold, never by the metadata's order. In every case the response says nothing about what is missing. Build the selection yourself.

### A search returns 0 hits for a word that is obviously in a title

Truncation matches the *stemmed* index term. `population*` is 0 hits at Latvia and at SSB's English index; `popul*` finds 203 and 403. Swedish `folkmängd*` is 0 at SCB; `folkmäng*` finds 117. A stem cut too long can also return *fewer* hits rather than none: Norwegian `folkemengde*` finds 2 at Oslo kommune, `folkemengd*` 12. Truncate before the ending, or search the full word without a wildcard. A leading wildcard returns HTTP 500 at Latvia and Oslo kommune.

### Data looks wrong over time

- Administrative boundary changes (municipality mergers, regional reforms) can break time series — use aggregation codelists for consistent series
- Classification schemes (NACE, ISCED) may change between revisions
- Index base years change periodically
- National accounts are revised (preliminary → final figures)
