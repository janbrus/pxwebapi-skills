# Installation profiles (PxWebApi v2)

One profile per known installation: what to know before the first query there. Read the profile of the installation you are about to use. For one that is not here, use the first-contact check in `SKILL.md` Step 1 instead. The evidence behind each value, with the date it was measured, is the comparison table in `api-details.md`. `/config` and metadata outrank this file.

Contents: [SSB](#statistics-norway-ssb) · [SCB](#statistics-sweden-scb) · [Latvia](#official-statistics-portal-of-latvia-csp) · [Oslo kommune](#oslo-kommune-oslo-statistikkbank) · [Faroe beta](#statistics-faroe-islands-beta)

---

## Statistics Norway (SSB)

- **Base:** `https://data.ssb.no/api/pxwebapi/v2`. Languages `no`, `en`. API 2.3.2
- **Prefer** the `ssb-pxwebapi-v2` skill when it is available
- **v1:** `https://data.ssb.no/api/v0/{no|en}/table/{id}` runs alongside, with the same table IDs and codes. Aggregations are `agg:X` in v1 and `agg_X` in v2
- **Limits:** `maxDataCells` 800 000. The rate limit is announced only in `x-ratelimit-*` headers; `/config` says 0
- **Formats:** json-stat2 by default; `parquet` works. CSV is `iso-8859-1`
- **Names:** `ContentsCode`, `Tid`, `Region`. `role.geo` is set
- **Periods:** `2024`, `2024M06`, `2024K2`, `2026U35`
- **Search:** AND between words. A raw non-ASCII letter in the URL gives 400 with an HTML page. In the English index `population*` gives 0 hits and `popul*` finds the tables
- **Watch:** a repeated value code gives 500 with an empty body. Licence: SSB's own terms

## Statistics Sweden (SCB)

- **Base:** `https://statistikdatabasen.scb.se/api/v2`. Languages `sv`, `en`. API 2.3.2
- **Prefer** the `scb-pxwebapi-v2` skill when it is available
- **v1:** closes at the turn of 2026/2027; use v2. An old script against `https://api.scb.se/OV0104/v1/doris/{sv|en}/ssd/…` names tables by PX file name, v2 as `TABnnnn`: a v2 search for the file name finds the table. While v1 still answers, `extension.px.tableid` in its data is the v2 ID
- **Limits:** `maxDataCells` 150 000. 30 calls per 10 s, in `/config` and `X-Rate-Limit-*` headers
- **Formats:** json-stat2 by default; no `parquet`. CSV is `iso-8859-1`
- **Names:** `ContentsCode`, `Tid`, `Region`. **`role.geo` is never set**, even with 290 municipalities: find the geography in `id`
- **Periods:** `2024`, `2024M06`, `2024K2`, `2026V30`
- **Search:** AND between words. A raw non-ASCII letter gives 200 with 0 hits. `folkmängd*` gives 0 hits, `folkmäng*` finds the tables
- **Watch:** mandatory notes per variable and per value as well as per table. Population tables from 2025 carry disclosure-control noise, so totals are not the sum of their parts. Frozen tables continue in new ones without `discontinued`. A repeated code gives 500 in `Tid` and `ContentsCode` and is silently dropped elsewhere. Licence CC0

## Official Statistics Portal of Latvia (CSP)

- **Base:** `https://api.stat.gov.lv/api/v2`. Languages `lv`, `en`. API 2.0.0
- **Limits:** `maxDataCells` **10 000**. 30 calls per 10 s, in `/config` and `x-rate-limit-*` headers
- **Formats:** **PX by default**: always send `outputFormat=json-stat2`. `parquet` works although `dataFormats` leaves it out, and the listed `json_stat2`, `csv3` and `html5_table` give 400. CSV is `utf-8` with a BOM
- **Names:** `ContentsCode`, `TIME`, `AREA`. `role.geo` is set
- **Periods:** `2024`, `2026M04`, `2026Q2`, `2026W13`. `timeUnit: Other` tables have codes like `Time01`
- **Search:** **OR** between words; write `AND` out. A raw non-ASCII letter gives 0 hits. A leading wildcard gives 500
- **Watch:** `discontinued` is never set. The catalogue's `lastPeriod` can lag the data: take the latest period from `top(1)`. A default-selection answer orders `id` differently from the metadata. A repeated code gives 500. Licence CC0

## Oslo kommune (Oslo statistikkbank)

- **Base:** `https://statistikkbanken.oslo.kommune.no/api/v2`. Norwegian only: `lang=en` gives `400 — "Unsupported language"`. API 2.3.2. Oslo's figures by bydel, delbydel and grunnkrets; table IDs `OK-…`, a few with `Ø`
- **Not SSB:** same country and language, but none of SSB's codes or names. The city total and the district codes are Oslo's own
- **v1:** `https://statistikkbanken.oslo.kommune.no/statbank/api/v1/no/db1/…` runs alongside on the same host. A v1 answer's `extension.px.matrix` is the v2 ID. The v1 file name usually is too, without `.px`, but not always (`OK_BEF038.px` is `OK-BEF038`). The same table has other district and year codes in v1 than in v2: read every code from the v2 metadata
- **Limits:** `maxDataCells` 1 000 000, more than any table needs. 30 calls per 10 s, in `/config` and `X-Rate-Limit-*` headers; a 429 answers in plain text
- **Formats:** json-stat2 by default; no `parquet`. CSV is `windows-1252`
- **Names:** Norwegian words, in lower or upper case. Metric `statistikkvariabel` (in a few tables `Statistikkvariabel` or `CONTENTS`), time `år` (also `År`, `valgår`, `år, måned`, …), geography `bosted`, `geografi`, `region` and others. `role.geo` is set in only two tables. Names with `æøå`, spaces or parentheses must be percent-encoded in GET keys: a raw `år` gives `400 — "Non-existent variable"`
- **Metric:** eliminable in about a third of the tables. Always select it: left out, the answer loses its unit, decimals and mandatory notes
- **Periods:** annual codes are years; one monthly table (`2025M12`). `timeUnit: Other` covers school years (`2025/26`, `2011/2012`), rolling intervals (`2008-2012`) and irregular years
- **Metadata:** `eliminationValueCode` is in the metadata. Mandatory notes also per variable. `decimals: -1` means none is set; use `extension.px.decimals`
- **Search:** AND between words, Norwegian terms only. A raw non-ASCII letter gives 0 hits. A leading wildcard gives 500. A stem cut too long gives fewer hits
- **Source:** cite `Kilde: Oslo kommune` from `/config` together with the table's `source`, which often names SSB or a municipal agency. Licence NLOD 2.0
- **Watch:** a repeated value code is dropped and answers 200

## Statistics Faroe Islands (beta)

- **Base:** `https://betaapi.statbank.fo/api/v2`. Languages `en` (default), `fo`. API 2.2.0
- **Route to v1** (`generic-pxweb-v1-skill`, `https://statbank.hagstova.fo/api/v1/{fo|en}/H2`) until the beta is in production. Use the beta only when the user asks for it
- **v1 → v2:** another host, and other table IDs. A v1 answer's `extension.px.tableid` is the start of the v2 ID, and a v2 search for it finds the table; a search for the v1 file name does not
- **Limits:** `maxDataCells` 10 000. **300** calls per 10 s, in `/config` and `x-rate-limit-*` headers
- **Formats:** json-stat2 by default; no `parquet`. CSV is `utf-8` with a BOM
- **Names:** lower-case English with spaces and commas. Metric `CONTENTS` or `measure`, never `ContentsCode`. Time `year`, `month`, `quarter`, …, and **no time variable in about half the tables**. Geography has no fixed name, and `role.geo` is never set
- **Periods:** `2023Q4`; no weekly tables
- **Search:** AND between words. A raw non-ASCII letter gives 0 hits. A leading wildcard gives 500
- **Watch:** `discontinued` is never set. A repeated value code is dropped and answers 200. Licence CC0
