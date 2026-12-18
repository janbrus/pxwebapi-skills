# Development log — generic-pxweb-v1-skill

The maintainer's record: what changed, what was verified live, on which installations and when,
and the outcome of every sibling check. It is repo-internal and not in the ZIP. Users read the
short [`CHANGELOG.md`](CHANGELOG.md); every version appears in both files. Until 2026-10-03 this
file *was* `CHANGELOG.md`, so older entries say "this changelog" where they mean this log.

## 0.12.5 — 2026-12-14

Sibling of `generic-pxweb-v2-skill` 0.12.0 (Oslo kommune added; the v2 skill now points here for v1 → v2
translation, on the maintainer's choice of 2026-11-26 not to duplicate the guide). More v1 → v2 migrations are
expected (maintainer). Verified live 2026-11-26, read-only.

- `references/v1-vs-v2.md`, «Matching a v1 table to its v2 id»: the old text said `extension.px.tableid` carries
  the v2 id. True at SCB. **Oslo kommune** v1 (`…/statbank/api/v1/no/db1/Befolkning/Folkemengde/OK-BEF001.px`):
  `tableid` absent, `matrix` = `OK-BEF001` = the v2 id. In three subjects (Befolkning, Inntekt, Valgstatistikk) 34 of
  49 v1 file names minus `.px` are among the 186 v2 ids of the default `/tables` list. The 15 others include
  discontinued tables (OK-BEF004), older versions with a digit prefix and names with `_`: `OK_BEF038.px` (`tableid` and
  `matrix` `OK-BEF038`), `1OK-BEF035.px` under «Tidligere versjoner» (`tableid` absent, `matrix` `OK-BEF035`). **Faroes** v1 (`fo_abgd_md_t.px`): `tableid` = `IB01031`,
  `matrix` absent; v2 beta id `IB01031_FO_ABGD_MD_T`, and v2 `/tables?query=IB01031` finds it (1 hit).
  v2 search for the v1 file name: SCB `BefolkningNy` → TAB638, `FolkmangdNov` → TAB1267, `BefolkningR1860N` →
  TAB5890 (1 hit each); Faroes `fo_abgd_md_t` → 0 hits. SSB `07459` → `07459`
- «When to prefer which», Migrating v1 → v2, three new points:
  - Host: `/api/v2/config` gives 404 on `statbank.hagstova.fo` and `api.scb.se`; SSB serves v2 at
    `data.ssb.no/api/pxwebapi/v2` (`/api/v2/config` 404), Oslo at `statistikkbanken.oslo.kommune.no/api/v2`
    (`/api/pxwebapi/v2/config` 404)
  - Codes: Oslo OK-BEF001, `top(1)` for Oslo i alt and Gamle Oslo: v1 `bosted` `301`/`30101`, `år` `36` (label
    2026) → `[728714, 64920]`; v2 `bosted` `100000`/`1`, `år` `2026` → `[728714, 64920]`. v2 with `bosted=301` or
    `år=36` gives 400 `Non-existent value`. The file names no code pair, so v1 eval scenario 6 is not leaked
  - One-cell comparison: the check above
- Tried and not written: v1 `agg:` at Oslo with the v2 codelist id `agg_alder_ettaarig__aldersgrupper.agg`, without
  `agg_`, and as `agg:Aldersgrupper` — all three `Bad Request`. Whether Oslo's v1 accepts aggregations under another
  name is unknown
- **Slice 4 (same day): Oslo has v2.** `installations.md`: a paragraph after the Oslo entry (v2 on the same
  host, prefer it unless the user wants v1, codes differ, pointer to `v1-vs-v2.md`). Oslo's v1 still answers
  (`?config`: `maxValues` 1 000, `maxCells` 550 000, 50 calls per 10 s, unchanged). `SKILL.md` note on
  installations that run both: «so do SCB and Oslo kommune». **Description:** Oslo kommune added to the list of
  installations migrated to v2, plus «and for rewriting a v1 script for v2». The plan said to replace the list with
  a general rule; the v2 skill's trigger test the same day showed agency names are what route (33/33 → 18/33
  without them), so the list was extended instead. 962 → 1 015 characters (the Oslo URL was left out to stay under
  1 024). Eval scenario 6: the task now asks for v1 explicitly («skriptet vårt bruker v1»), since without that the
  right answer is to route to v2; a new success criterion that the answer mentions Oslo's v2 and its other codes
- **Trigger test after the v1 change** (the v2 skill's 17-query set, which holds two v1 near-misses and two
  migration queries; Sonnet 5.5, 3 runs, runner and `pxweb-lv` as in v2 0.12.0): 17/17, 33/33 trigger runs, 0/18
  false triggers, the same as before the change. G-N4 (Finland v1 body) and G-N5 (Iceland) loaded this skill 3/3;
  G-T7 and G-T9 (migration) loaded the v2 skill 3/3. Logs: `~/test/logs/2026-11-26-v1-to-v2/trigger/afterV1.*`.
  No trigger set exists for this skill itself
- Untouched: the sentence «SSB and SCB are the two relational installations, who can
  runs both versions» under «Using v2 to fill v1's gaps» is untouched; Oslo now runs both too, but is file-based
- Sibling check: the v2 skill's «Coming from v1» paragraph (0.12.0) states the host and the codes points briefly and
  points here. SSB and SCB skills: not checked in this slice
- **Addendum 2026-12-14: `.skill` beside `.zip`.** The maintainer tested Claude desktop on 2026-12-07. The first
  install (Settings → Plugins → Browse plugins → Add → Upload plugin) accepts both `.zip` and `.skill`, but an update
  (Settings → Plugins → ⋯ next to the skill → Upload new version) accepts only `.skill`. claude.ai in the browser was
  not tested. Done in all six skills; the detail is in the SSB DEVLOG, 1.7.1.
  - `scripts/build_zip.sh` copies the zip to `generic-pxweb-v1-skill.skill` from the same build, so the two are
    byte-identical. `check-v1-zip.yaml`: the `.skill` is in `paths:`, and the job compares the two with `cmp`.
  - `README.md`: install and update use `.skill` and the new menu paths. The `.zip` is for unpacking. The alt texts
    are in English now. `CLAUDE.md`: the build line and CI.
  - New test 2026-12-15 (maintainer): «Upload new version» now accepts `.zip` too. `README.md` says `.zip` for
    updates, and that both can be used. `CHANGELOG.md` and the comment in `build_zip.sh` were corrected on 2026-12-17.
  - The zip is built in this round, with all of 0.12.5 (maintainer, 2026-12-14).
- **Addendum 2026-12-17: SCB is out of the lists of v1 installations** (maintainer). SCB's API page, read the same
  day: «PxWebApi v1 kommer fungera fram till årsskiftet 2026/2027». SCB's v1 still answered `?config` that day.
  - The SCB row is gone from `SKILL.md`, `README.md`, `references/installations.md` and the limits table in
    `references/api-details.md`. Counts: 7 → 6 verified, 50 → 49 known, also in the root `README.md`, `CLAUDE.md` and
    the two SVG drawings (text only; their version stamps are unchanged). `SKILL.md`, `README.md` and
    `installations.md` say why SCB is missing and where its v2 is
  - Left as they are: dated measurements that included SCB («all seven verified installations»), and facts about
    SCB's v1 in `json-stat2.md`, `troubleshooting.md`, `px-files-and-classifications.md` and `v1-vs-v2.md`
  - **The worked examples use Finland and Iceland instead of SCB** (maintainer: «bytt til Finland i eksemplene»).
    Measured 2026-12-17, at least 3 s between calls. Finland, `https://pxdata.stat.fi/PXWeb/api/v1/en/StatFin`:
    - `vaerak/11rd.px`: `SSS` = «Total» on sex and age, both `elimination: true`. Omitted and `SSS` both give
      5 652 881
    - `tyti/135y.px`, latest month, `tyti-Vaesto`, sex and age left out: `size` `[1, 9, 1]`. Age has no `elimination`,
      and its nine groups overlap
    - Iceland, `…/pxen/api/v1/en/Ibuar/mannfjoldi/1_yfirlit/yfirlit_mannfjolda/MAN00101.px`: no `elimination` on
      `Kyn` or `Aldur`, both with a «Total» value. `Aldur` left out, 2026: 111 values, sum 788 648; `-1` alone gives
      394 324. It replaces SCB's `TotSA` as the example of a total that only exists as a code, because `SSS` has
      both routes in the Finnish tables checked
    - Finland lists 10 databases now, not 11. The number is out of `installations.md` and `docs/llms-example-statfin.txt`
    - `11ra.px` is not in any new example: eval scenario 1 asks about it
  - Sibling check: `generic-pxweb-v2-skill` `installations.md` and «Coming from v1» now say that SCB closes v1 at the
    turn of 2026/2027. `scb-pxwebapi-v2` `SKILL.md` mentions MCP servers on SCB's v1, true until then; not changed
  - The zip and the `.skill` are rebuilt
- **v2 on the known v1 installations, probed 2026-12-17:** `[version]` → `v2` in every URL template plus `/config`,
  four other paths on the same host, and 34 guessed neighbour hosts. No new v2 installation. SSB and Oslo kommune have
  v2 on the v1 host; SCB, Latvia and the Faroe beta on another, as already documented. 38 say no, 9 are unclear
  because the v1 host itself does not answer (timeout, DNS, 503). One of those is the Faroes: 403 from the whole of
  `statbank.hagstova.fo`, front page included, with any client. Cause unknown, and the skill is unchanged.
  Script: `~/utils/pxweb-v2-probe/`
  - Verified 2026-12-14: a build to scratch gives a byte-identical `.skill`, «Zip archive data», and only the top
    folder `generic-pxweb-v1-skill`.

## 0.12.4 — 2026-10-23

From the prompt audit of 2026-10-21 (`/claude-api prompt-audit`), carried out point by point on
2026-10-23.

- **Corrected (H5): two counts in `SKILL.md`.** "Three things to know about what comes back"
  introduced four bullets, and "Two things worth knowing before you reach for `agg:`" introduced
  three. Now "Four" and "Three". No instruction changed
- `CLAUDE.md` (H4): "Everything currently in these files was reproduced … on 2026-08-28" is now
  "Each claim … against the installations it names, on the date it gives". Later releases
  verified claims on other dates and at installations other than SSB and SCB
- `CLAUDE.md` (M8): the intro no longer tells how an early draft concluded that v1 had no config
  endpoint. The lesson stays under "Probe the query-parameter form before declaring an endpoint
  absent"
- F1: the `CHANGELOG.md` intro said versions below 1.0.0 mark "a skill with no published
  distribution yet", although the ZIP has long been published. It now uses the root README's
  definition of beta: fewer verified examples and evals than the SSB skill, not an unstable one.
  `CLAUDE.md` (two places) says to stay below 1.0.0 "while the root `README.md` marks the skill
  beta", in line with `scb-pxwebapi-v2`
- Sibling check: no other `SKILL.md` in the repo announces a count before a list (grep
  2026-10-23), so H5 does not apply elsewhere

## 0.12.3 — 2026-10-21

Started 2026-10-19 as a sibling of `ssb-pxwebapi-v2` 1.6.4 (see its DEVLOG for the finding), and
released with it on 2026-10-21.

- **New in the description:** "Load it before using MCP tools that query a PxWeb v1 API: the rules
  for table choice, codes, numbers and citation apply whatever the tool." 823 → 962 characters.
  Placed before the sentence that sends installations already on v2 to the v2 skills, in line
  with the maintainer's rule that a v2 channel always wins when one is available (2026-10-19).
  The longer variant with "e.g. the Pipeworx agency packs" would have left 29 characters
- **v1 MCP servers exist.** Pipeworx has packs for Finland, Greenland, Iceland, Estonia, the
  Faroe Islands and others. The READMEs for Finland (`@pipeworx/mcp-statfin-fi`) and Greenland
  (`@pipeworx/mcp-stat-gl`), read 2026-10-19, show v1: a subject tree with `type: "l"`/`"t"` and
  a `{query: [...], response: {...}}` body; the tools are `subjects`, `table_meta` and
  `query_table`. Finland's `query_table` also takes a plain-English `select` and picks the codes
  itself, which weakens the rule about verifying and stating codes
- **Not tested.** No trigger set exists for this skill, and a test with Pipeworx means running
  their package locally or sending queries to their gateway
- **A larger trigger weakness, not addressed:** in the v2 skills' trigger tests (2026-10-18/19)
  the v1-body near-misses were should-trigger queries for this skill. Sonnet 5.5 loaded it in 0
  of 12 runs (6 against SSB's `/api/v0/`, 6 against Statistics Finland), Haiku 5.5 in 1 of 6
  (SSB) and Opus 5.5 in 3 of 3 (SSB). The rest went straight to `curl`. This happens without any
  MCP server, so the new sentence does not fix it
- **README:** the install text was rewritten together with the other skills (see
  `ssb-pxwebapi-v2` 1.6.4, part D): download option in step 1, Settings > Skills → + Add →
  Upload skill, code execution and the installation's domain under Settings > Capabilities,
  updating with ⋮ → Replace, and unpacking the ZIP instead of `cp -r` for Claude Code and
  ChatGPT/Codex
- **Sibling check:** the source is `ssb-pxwebapi-v2` 1.6.4. `scb-pxwebapi-v2` and
  `generic-pxweb-v2-skill` got the same kind of sentence the same day

## 0.12.2 — 2026-10-14

`references/json-stat2.md` now has the layout of `ssb-pxwebapi-v2` 1.6.2, adapted to v1, and the
facts that differ from v2 were measured on SSB's v1 (`data.ssb.no/api/v0/`) and SCB's v1
(`api.scb.se/OV0104/v1/doris/`) on 2026-10-14. GET, and POST only to table URLs.

- **New layout of `json-stat2.md`:** Contents, then "How to read an extract" with eight rules
  adapted to v1 (only the data response is json-stat2; `role` then `id`; table-order positions;
  `value`/`status`; mandatory notes; eliminability from v1 metadata; `aggregallowed`; state the
  `agg:`/`vs:`, the eliminated variables and the frequency yourself), then the format sections:
  structure and indexing (worked example and `order.json` kept), Shape variants, a field table,
  `dimension`/`extension` per variable with PX keywords ("Units and decimals" folded in), root
  `extension` and `extension.px`, `status`/`note`/`link`, "What json-stat2 cannot express",
  tooling. Installations and dates inline. 12 670 → 17 915 bytes
- **New, and the opposite of v2: `category.index` follows the table's order, not the request's.**
  SSB's v1 07459 with `item` `["4601", "0301"]` and years `["2026", "2024", "2025"]` returns
  `{"0301": 0, "4601": 1}` and `{"2024": 0, "2025": 1, "2026": 2}`; SCB's v1 `BefolkningNy` with
  `["0180", "0140"]` returns `{"0140": 0, "0180": 1}`. v2 keeps the request order (SSB, SCB and
  Latvia). A parser ported from a v2 client would put figures under the wrong labels. One sentence
  added under the metadata table in `v1-vs-v2.md`
- **New: mandatory notes in v1.** SSB's v1 sets root `noteMandatory` (14700 `{"1": true}`), SCB's
  v1 sets it on `BefolkningNy` (`{"0": true, "1": true, "2": true}`) and `categoryNoteMandatory`
  per value (`Region` `{"0140": {"1": true}}`, `ContentsCode` `{"BE0101N2": {"0": true}}`). v1's
  metadata has no notes (`title` and `variables` only), so they arrive only with the data. The
  variable level, set at SCB's v2, was not checked in v1. `SKILL.md` Data integrity gets the
  "Show mandatory notes" bullet the other three skills have; `CLAUDE.md` records it. Eval 5 now
  asks for the 14700 note
- **New: root `extension`** is `contact`, `px`, `noteMandatory` when set, and `discontinued`,
  always `null` at both. `extension.px` has the same 14 keys as v2 at both, `copyright: false`
- **New: `dimension.{var}.extension` table** with PX keywords. At SSB's and SCB's v1 it has
  `elimination`, `eliminationValueCode` (SCB `Region` → `"00"`), `show`, `categoryNoteMandatory`,
  `measuringType`, `priceType`, `adjustment`, `basePeriod` (SSB 14700) and `refperiod` — no
  `codelists` and no `alternativeText`, which v2 has. In a data response `elimination` describes
  the extract: SSB's v1 says `false` for `Region` with `0301` selected, `true` in metadata
- **New: `link`.** SSB's v1 sends Klass/VarDok URNs in `describedby`, two in one space-separated
  string on `Region` (`klass:104 klass:131`), per value on the metric (`KpiIndMnd` → VarDok 2755).
  SCB's v1 sends plain text (`{"Kon": "Kön"}`). Neither sends `link.related`
- **Corrected: `role.geo`.** The file and `troubleshooting.md` said a missing `role.geo` means the
  whole country. SCB's v1 never sets it, even with `Region` in the response — look for a
  geographic variable in `id` first, as the v2 skills already say
- **Corrected in `v1-vs-v2.md`:** first/last period and `discontinued` are on v2's `/tables` hit,
  not in `extension`; v1 has notes, but only in the data response
- **New (part H of the SSB 1.6.3 plan): non-ASCII letters in the URL.** A raw `ø` in `?query=`
  gets 400 and an HTML page at SSB's v1, as at its v2; Finland (`väestö`), Estonia (`sündimus`),
  the Faroe Islands (`fólkatal`) and Greenland (`løn`) give the same hits raw and encoded. SCB and
  Iceland have no search. One sentence in `api-details.md` beside "URL-encode as usual"
- **Removed before release:** the uncommitted line in `SKILL.md` pointing to
  `references/environments.md`, which does not exist (maintainer, 2026-10-13). Never released
- `CLAUDE.md`: the Layout line for `json-stat2.md` lists the v1 facts that differ from v2.
  `README.md`: the file-tree comment. Root `README.md`: 0.12.2 in both tables. The skill map is
  not redrawn: the workflow is unchanged
- **Evals 3 and 5** as actual runs on 2026-10-14, by fresh agents reading an unpacked copy of the
  ZIP (no `CLAUDE.md` in their context). Both passed, each by a path the scenario does not test
  first:
  - **3 (Finland, elimination):** it selected the total `SSS` explicitly instead of omitting the
    area variable, because that variable mixes country, regions, municipalities and NUTS (568
    values) and the metadata cannot tell a named total from summing. The data response confirmed
    `eliminationValueCode: "SSS"`. The elimination path and the `contentscode` counter-test were
    not exercised. **Corrected from it:** `extension.px.language` does not follow the URL
    everywhere — Finland returns `fi` on an `/en/` URL, while SSB's and SCB's v1 return `en`
    (checked the same day). Finland also sets `role.geo`; both added to `json-stat2.md`
  - **5 (SSB 14700, `aggregallowed`):** it used the ordinary item codes `01`–`13` (the scenario's
    bonus path), so the `agg:` 400 was not exercised. It showed the mandatory table note
- **Sibling check:** the source is `ssb-pxwebapi-v2` 1.6.2's `json-stat2.md`. `scb-pxwebapi-v2`
  0.11.2 and `generic-pxweb-v2-skill` 0.11.2 got the same rebuild the same day. The table-order
  finding does not apply to them: v2 keeps the request order

Prepared 2026-10-06 without a version until now ("Unreleased"):

- **New: `docs/skill-map-workflow.svg` and `docs/skill-map-checks-and-packaging.svg`**, two
  hand-drawn diagrams of the skill as standalone SVG with no script, their own style and a light
  and a dark variant. GitHub shows them as images. `docs/skill-map.html` puts them together with
  explanatory text. The first shows the environment check (can the tool POST?), Steps 1–5, the
  endpoint each step calls, and the POST response as the only way a number can enter the answer.
  The second shows that there is no example checker, how claims are verified by hand, and what
  `build_zip.sh` packs. Same style as the skill map in `ssb-pxwebapi-v2-skill/docs/`, without its
  column for routing to other skills. Drawn from v0.12.1.
- Text widths checked by measuring every text line with DejaVu Sans and DejaVu Sans Mono, the
  widest fallback fonts, and by rendering both themes with cairosvg.
- `README.md`: the file tree lists the five files under `docs/`, and the sentence about `docs/`
  now covers the skill map. The ZIP has to be rebuilt before this is committed, since `README.md`
  is in it. `CLAUDE.md`: Layout describes the skill map, and the release checklist says when to
  redraw it.
- Siblings: the same diagrams were drawn for `generic-pxweb-v2-skill`, `scb-pxwebapi-v2` and
  `ssb-chart` on the same day. No rule changed, so there is nothing to check.

## 0.12.1 — 2026-09-28

A correction to the HTTP status codes, plus a new `docs/` folder for agencies. The `docs/` work was prepared on 2026-09-27
as "Unreleased" and is folded in here, since neither had been committed.

### Correction: a table that does not exist is a 400, not a 404

`references/troubleshooting.md` mapped 404 to "Wrong table id, path, language or database segment". Measured 2026-09-28 on
all seven installations in the `SKILL.md` table:

- **A GET on a non-existent table id returns 400 at all seven.** SSB sends `{"error":"Parameter error"}`; the other six send
  a bare `Bad Request` as `text/html`. A POST to one returns 400 at the four where it was tried (SSB, SCB, Finland,
  Greenland). A non-existent database is a 400 at all seven.
- **404 does occur, but elsewhere:**
  - A wrong `APIVERSION` gives 404 at six of seven. Greenland answers **200** with an HTML page reading "Filen findes ikke -
    File not found".
  - The bare `…/{APIVERSION}` URL gives 404 at Finland, Iceland, the Faroes and Estonia. SCB serves an HTML info page there,
    SSB answers `/api/v0` with **410** (a notice about its retired ready-made datasets API), and Greenland answers `/api/v1`
    with **500**.
  - An unknown language gives 404 with an empty body at SSB, and 400 at the other six.
  - At SCB, IIS answers 404 for any last segment carrying a file extension (`.px`, `.PX`, `.json`), even a real table such
    as `BefolkManadCKM.px`. Without the extension, an unknown id at SCB is an ordinary 400.

Changes:

- `troubleshooting.md`: the 400 row now covers a table id or database that does not exist. The 404 row says where 404
  actually comes from, and a new paragraph under the table gives the measurements above.
- `troubleshooting.md`: SSB's `Parameter error` list gains "a table id or database that does not exist".
- `troubleshooting.md`: step 1 of "Debugging without diagnostics" says a bad URL usually fails with 400, and names the `.px`
  mistakes behind it. Finland, Greenland and the Faroes reject a bare id. Estonia accepts `RL101` as well as `RL101.PX`. SCB
  rejects an added `.px`.
- `api-details.md`: the `APINAME` and `APIVERSION` rows said a GET there returns "an info page or 404". They now say HTML,
  never JSON (a redirect, an info page or an error), and point to `troubleshooting.md`.

**Seen but not written into the skill:** SCB returns data for a GET or POST through a wrong *middle* level
(`ssd/BE/NOSUCHLEVEL/BE0101A/BefolkManadCKM` gives 200), while a wholly wrong path gives 400. This was measured on one table
only, so it is too narrow to state as SCB behaviour.

**Sibling check.** `generic-pxweb-v2-skill`, `ssb-pxwebapi-v2` and `scb-pxwebapi-v2` all map a wrong table id to 404.

- For `/tables/{id}` and `/tables/{id}/metadata` that is right: SSB and SCB both return 404 with JSON (2026-09-28). The
  correction does not apply there.
- `/tables/{id}/data` for a non-existent table returns **HTTP 400** at both: GET at SCB, GET and POST at SSB. SSB's body
  carries `"status":404` and `"title":"Non-existent table"`. The v2 skills' 404 sections do not cover this case. It is not
  changed here and needs a check in those skills.

### Also in this release: `status` on a cell that has a number (2026-10-02)

Folded in here, since 0.12.1 has not been committed. The changes come from Idescat's JSON-stat skill
(`https://www.idescat.cat/dev/api/taules/jsonstat/SKILL.md`, v1.0.0, CC BY 4.0) and from the source of
PxWeb's json-stat2 serializer. The response side is shared with the v2 skills, so this is the same
correction they get.

- **Corrected: `status` does not mean the value is missing.** `json-stat2.md` said so twice ("the
  value itself is `null`"). PxWeb's serializer (`PxTools/PCAxis.Serializers`,
  `JsonStat2Serializer.GetValueAndStatus`) gives `null` plus the symbol only for PX data symbols. A
  cell with a data note (`DATANOTECELL`) keeps its number and gets the note as its status.
  **Verified at SSB's v1** (`/api/v0/no/table/09842`, POST, json-stat2): 2023–2024 carry `"*"` on
  cells that have numbers, and the table's `note` reads `* = Foreløpig tall`. A v2 sweep of 113
  tables at SSB, SCB and Latvia found no other table flagging numbers. **The other six v1
  installations were not swept**, and the wording says so. Now: read `value` and `status`
  separately, show a flagged number with its flag, and never filter `null`s out before indexing.
  `troubleshooting.md` ("Nulls in `value` …") gained one sentence to match.
- **New: `-` in the symbol table**, PX's nil symbol (`null`): show it, do not compute with it.
- **Fixed: the structure example** had `"status": {"3": ".."}` on a three-value array (index out of
  range). The status line is removed, since 07459 carries none.
- **New: shape variants table** — `value` as a sparse object (Eurostat: `nama_10_gdp` for AL, ME
  and NO 1990–1999 has 30 cells and 15 keys), `status` as a string, array or object, and
  `category.index` as an array or omitted. PxWeb sends array / object / object, verified at SSB v1.
- **New: iterate `id`, never `Object.keys(dimension)`**, and a schematic worked example with
  strides. It points to `json-stat.org/samples/order.json` as a test file, whose **position 11 is
  wrong** (`A1B1C4`, should be `A2B1C4`).
- **Tooling:** link to Idescat's JSON-stat skill. No text was copied, since CC BY requires
  attribution; the wording here is our own.
- **Sibling check:** `generic-pxweb-v2-skill` 0.11.1, `ssb-pxwebapi-v2` 1.6.1 and
  `scb-pxwebapi-v2` 0.11.1 get the same correction. PxTools' PxWebApi v2 user guide, reviewed in
  the same round, is v2-only and does not apply here.

### Also in this release: `docs/` for agencies (2026-09-27)

`docs/` is not shipped, so in the ZIP this part changes only this file and the README's file tree. All three files follow
the llmstxt.org **v2** proposal (August 2026).

- **`docs/llms-template.txt`**: an llms.txt any PxWebApi v1 installation can fill in. The rules for agents are condensed from
  `SKILL.md`: POST-only data, `?config`, verbatim codes, time codes that are not years, filters, elimination, always setting
  `response`, and bare `Bad Request` errors. Its structure follows Statistics Greenland's two-level setup.
- **`docs/llms-example-statfin.txt`**: the template filled in for Statistics Finland, from its own guide
  (https://pxdata.stat.fi/api1.html) and live probes on 2026-09-27. Every link returns 200, and the POST body in the file
  returns json-stat2. Two places where Finland's guide and the server disagree are stated in the file:
  - Limits: the guide says 100,000 cells and 30 queries per 10 s, while `?config` says 120,000 and 40 per 60 s. This is
    already in the skill.
  - Errors: the guide says a wrong URL gives 404, but a missing table, level or database gives **400** `Bad Request`. This
    finding led to the correction above.
- **`docs/greenland-llms-feedback.md`** (taken out of the repository on 2026-10-03, before 0.12.1 was committed, and
  kept by the maintainer outside it; the findings below stand): suggestions for Statistics Greenland's `stat.gl/llms.txt`
  and `bank.stat.gl/llms.txt`, which link to this skill as the canonical v1 guide. Each point was verified live:
  - Omitting `response` returns PX in Windows-1252.
  - Their quickstart template's `"<year-1>"` placeholder fails on `ALXALK4.px`, whose time codes are `0`–`50`: `"2025"` gives
    400 and `"50"` gives the 2025 value.
  - Errors are a bare `Bad Request`.
  - `?config` is not linked.
  - Two GitHub links point to HTML rather than raw files.
  - The `rel="describedby"` header their README recommends is not deployed.
- **Checked against the skill, no change needed:** the `?config` figures for Finland and Greenland in `api-details.md` match
  live (Greenland `maxCells` 2,000,000, `maxValues` 1,000,000), and so do the default-format rows (Finland json-stat2,
  Greenland PX).

### Also in this release: the changelog is split in two (2026-10-03)

`CHANGELOG.md` had grown to 458 lines and 33 kB of verification detail, and it ships in the ZIP. A user deciding whether to
update, or an agency such as Statistics Greenland that links to this skill, had to read sweep counts and sibling checks to
find out what changed in the answers.

- **New `DEVLOG.md`** (this file): the old `CHANGELOG.md` moved here unchanged, apart from this header. Repo-internal, not in
  the ZIP. `build_zip.sh` lists the shipped files by name, so it stays out without a change to the script.
- **`CHANGELOG.md` rewritten for users:** one short section per version, from 0.9.0 onwards, saying what is different in
  the answers, plus what is new in the repository outside the ZIP. Its header links here by full GitHub URL, since a
  relative link would be dead inside the ZIP.
- `CLAUDE.md`: Layout and the release checklist name both files. A release writes the full entry here first, then a short
  user entry in `CHANGELOG.md`. Sibling-check outcomes are recorded here.
- `README.md` file tree and the comment in `scripts/build_zip.sh` name `DEVLOG.md`.
- **Pilot.** The other five skills keep a single `CHANGELOG.md` until this layout has been reviewed.

## 0.12.0 — 2026-09-03

A structural pass: `SKILL.md` goes from 409 lines / 4 215 words to 299 / 3 534 (−16 % words).
**No knowledge was removed — every cut moved material into `references/`**, which is why three
reference files grew. Alongside that, three factual claims were corrected and one was verified for
the first time.

**Addendum 2026-09-09, before 0.12.0 was committed** — sibling check after the `ssb-pxwebapi-v2`
review of SSB's PxWebApi v2 user guide. None of the day's findings touch the v1 request side
(GET-bracket rule, curl `-g`, `outputFormatParams`, csv charset, URL-length 404 are all v2 or
v2-GET matters). Two rows in `references/v1-vs-v2.md` were extended so a v1 reader translating to
v2 is not misled: the filter row now lists the offset forms `top(n,offset)`/`bottom(n,offset)` and
says that comma expressions must be bracketed in a v2 GET URL; the saved-queries row records that
SSB's v1-era web saved-query IDs (`ssb.no/statbank/sq/{id}`) resolve through v2's
`GET /savedqueries/{id}` and `/data` (verified on 10119120) — the answer for a user who arrives with
an old sq link now that the PxWeb v2 web page for it serves only a screen view. Same day, no
version change: the README's Claude Code install block used the installed name
`generic-pxweb-v1-skill` as the source folder (the repository folder is
`pxwebapi-v1-generic-skill`); now the right folder, plus the symlink alternative. Nothing else
changed.

### Corrections

- **Rate limit at SSB.** `references/troubleshooting.md` said the limiter allows "30 / 60 s at SSB",
  contradicting the `?config`-first rule the rest of the skill is built on. `GET
  https://data.ssb.no/api/v0/no/?config` returns `maxCalls: 300, timeWindow: 60` (verified
  2026-09-03; SCB returns 30 / 10 s). Corrected, and the section now points at `api-details.md`
  rather than restating its four sequencing rules.
- **"Two of these do not follow the pattern"** was followed by three bullets. The exceptions moved
  to `references/installations.md` as "Operational notes for the seven verified installations".
- **`extension.codeLists` → `extension.codelists`.** The JSON field is lowercase; `query-syntax.md`
  and `v1-vs-v2.md` both had the wrong casing, so anyone following them literally would read an
  empty list and conclude the table has no aggregations. The *endpoint path* `/codeLists/` accepts
  either casing — only the response field is case-sensitive. Not present in the v2 skills.

### `aggregallowed` — verified, and version-specific

`px-files-and-classifications.md` claimed that `extension.px.aggregallowed: false` means `agg:`
cannot work on that table, citing SSB table 14710 as a live example. `generic-pxweb-v2-skill` says
the opposite for v2 — a signal about interpretation, not a technical block. **Both are right.**
Verified 2026-09-03 at SSB:

| API | Table | `aggregallowed` | `agg:` | `vs:` |
|---|---|---|---|---|
| v1 | 07459 | `true` | 200 | 200 |
| v1 | 14700 | `false` | **400** | 200 |
| v1 | 11342 | `false` | **400** | 200 |
| v2 | 14700 | `false` | **200 with data** | 200 |

The control that makes this hold is 14700: same table, same variable, same codelist family —
`vs:CoiCop2018Kpi01` returns 200 while `agg:CoiCop2018Kpi011` returns 400, which rules out the
alternative reading that v1 simply does not know that classification. Codes were taken from each
codelist itself, not guessed; two earlier 400s in this investigation turned out to be wrong codes
rather than the flag.

Two scope limits are written into the file: the finding is **v1-specific** (the same aggregation
succeeds in v2, so the two skills must not be reconciled) and **SSB-specific**. 14710 was also a
poor example — it has no aggregatable variable at all — and has been replaced by 14700 and 11342.

**The remaining six installations were then probed too (2026-09-04), and the SSB-specific scoping
turned out to be doing real work:**

| Installation | Flag present | `false` seen | `false` blocks `agg:`? |
|---|---|---|---|
| SSB | yes | yes | **Yes — 400** |
| SCB | yes | yes | **No — 200 with the aggregation applied** |
| Finland | yes | no (`true` even on CPI) | untestable |
| Greenland | yes | no (`true` even on price indices) | untestable |
| Iceland, Faroe Islands, Estonia | **absent** | — | n/a |

Three things follow, and all three contradict how earlier revisions framed the flag:

- **It is not universal.** Three installations return an `extension.px` of one or two keys with no
  `aggregallowed`. The advice "run a probe and read the flag" silently yields nothing there, so
  absence must not be read as `true`.
- **Enforcement differs between installations at the same API version.** SCB's `AKURLBefM`
  (v2 `TAB6387`) is `aggregallowed: false` and answers 200 for `agg:ISD2`, categories correctly
  aggregated. Same experiment, opposite result from SSB.
- **The value is an agency cataloguing choice, not a property of the data.** SSB marks CPI tables
  `false`; Finland and Greenland mark the equivalent tables `true`. The earlier line "typical of
  index tables, where a sum would be meaningless" described SSB's habit, not PxWeb's semantics, and
  has been removed.

`SKILL.md` now presents the flag as a hint rather than a prediction: send the `agg:` query and
handle the response. Two dead ends along the way are worth recording — Greenland answers
`GET /api/v2/config` with **HTTP 200 carrying a custom "File not found" page**, so a status-code
probe alone reports a v2 API that does not exist; and SCB's v1 `BefolkManadCKM` is v2 `TAB6471`,
not the similarly-titled `TAB5444`, whose codelists produce a 400 indistinguishable from a
forbidden aggregation. `references/v1-vs-v2.md` now documents `extension.px.tableid` as the
reliable v1→v2 table mapping.

**Sibling check:** `generic-pxweb-v2-skill` and `ssb-pxwebapi-v2` state the v2 behaviour correctly
and were **not** changed. `scb-pxwebapi-v2` makes no claim about the flag. This is the second round
where the "fix it everywhere" reflex would have introduced an error while removing one — see
`CLAUDE.md`, "The sibling check is a check, not a propagation".

### Removed from `SKILL.md` (moved, not deleted)

- **"Limits"** — the seven-row table lives in `api-details.md`; Step 1 keeps the two rules that
  drive decisions (the ceilings are independent, and the spread between installations is about two
  orders of magnitude).
- **"Response format"** — the status-symbol table duplicated `json-stat2.md` and quietly
  contradicted the integrity rule's own point that symbols are per-PX-file. Step 5 now points there,
  and `json-stat2.md` says explicitly that the three common symbols are defaults, not a fixed set.
- **"PX files behind the API"** and **"Troubleshooting"** — both were pointers with a paragraph
  around them; they are now bullets in Fallback.
- **Sweep statistics in Step 1** (43 of 43, five without `maxCells`, 10 of 26 catalogue mismatches)
  — evidence for the maintainer, not instructions for the model. They live on in
  `installations.md` and in this changelog.
- **The CSV-conventions paragraph** in Step 4 and five of the nine output-format rows; both are
  verbatim in `api-details.md`.

### Integrity fix in the examples

The `?config` example printed Finland's actual figures (`maxValues: 120000`, …) directly beneath the
rule that limits vary by two orders of magnitude and only `?config` may be trusted — an example
contradicting the lesson it illustrates, and a number a model can recite when the call fails.
Replaced with placeholders, since the field *names* are the point. Concrete figures remain in
`api-details.md` and `installations.md`, where they are inventory rather than instruction.

### Found by running the new evals — the default output format is not PX everywhere

The eval scenarios were run as actual end-to-end runs against live installations, not read through.
Scenario 4 broke the skill: it stated in four places that omitting `"response"` gives PX. Verified
2026-09-03 by posting the same body with and without `"response"`:

Extended 2026-09-04 to all seven verified installations. **There are three defaults, not two:**

| Body without `"response"` | Installations |
|---|---|
| **json-stat2** | SSB, Statistics Finland, Statistics Estonia |
| **PX** — `CHARSET="ANSI"; AXIS-VERSION="2010"; …` | SCB, Statistics Greenland |
| **PX-JSON** — `{"columns": […], "data": [{"key": …, "values": …}]}` | Statistics Faroe Islands, Statistics Iceland |

So the PxWeb 1.0 spec's stated default holds at two installations out of seven, one of them the
agency that wrote the spec. All seven accept an explicit `json-stat2`. Corrected in `SKILL.md`
(Step 4 intro, the format table, Pitfalls), `references/query-syntax.md` and
`references/troubleshooting.md`.

**PX-JSON is the trap the two-way version of this finding would have missed.** It parses as JSON,
so a client checking "did I get JSON back?" passes and only then discovers there is no `value`,
`dimension`, `id` or `role` — a different shape entirely. PX at least fails loudly at the parse.
`troubleshooting.md` now names both symptoms separately.

The *advice* was never wrong: always set `"response"` explicitly. The **reason** was, and that is
the worse failure — a reader who has seen one installation return JSON on an omitted `"response"`
would have concluded the skill was simply out of date, rather than that the default varies. This is
the same failure shape as the pre-0.12.0 `aggregallowed` claim: a behaviour that varies by
installation, written down as universal.

Two further observations from walking Greenland, the Faroes and Iceland for that test, both of
which qualify claims already in Step 3:

- **Statistics Iceland's English endpoint returns Icelandic variable codes** — `Ár` and `Eining`,
  accents included. An English URL guarantees English *labels*, not English codes. Added to
  "Never assume variable names", which previously implied the risk was confined to non-Nordic
  naming schemes.
- **`role` can be absent from a data response entirely.** Greenland's `BEXSAT1.PX` returns no
  `role` key at all, because the table sets no `time: true` — on a variable it literally names
  `time`. Step 3 advised a `top`-1 probe to recover `role`; that advice now says what to do when
  the probe comes back without it.

Second eval finding, smaller: a model handed a v2 aggregation id wrote `agg:agg_CoiCop2018Kpi011`,
keeping the `agg_` prefix, and got `{"error":"Parameter error"}`. The `agg_X` → `agg:X` mapping was
documented in `query-syntax.md` and `v1-vs-v2.md` but not in `SKILL.md`, where the filter table
lives. Added there as a half-sentence.

**Sibling check for both:** neither claim appears in `generic-pxweb-v2-skill`, `ssb-pxwebapi-v2` or
`scb-pxwebapi-v2` — v2 sets the format in the query string, so the question does not arise there,
and the `agg_` prefix is correct as-is in v2. Outcome: does not apply. Recorded here so the check
is not repeated.

### New installation: Oslo kommune (Oslostatistikken)

`references/installations.md` goes from 49 to 50 entries. Probed end to end 2026-09-04:
`https://statistikkbanken.oslo.kommune.no/statbank/api/v1/no`, one database `db1`, `?query=`
supported, Norwegian only (`/en` → 400), errors as bare `Bad Request`, default output json-stat2.

It earns a paragraph rather than a table row because almost nothing about it follows from the SSB
entry two lines above it:

- **Variable codes are lowercase Norwegian words** — `bosted`, `kjønn`, `alder`, `år`. Same country
  and same language as SSB, and the `Region`/`Kjonn`/`Alder`/`Tid` convention still does not carry
  across. `år` is `time: true` with **sequence-number codes** (`"36"` → label `"2026"`), the same
  shape as Greenland's time variables — the second confirmed instance of that pattern.
- **Level ids are Norwegian phrases with spaces, commas and å/ø** (`Befolkning/Fødte, døde og
  forventet levealder`), so path segments must be percent-encoded.
- **The widest gap between the two ceilings in the whole file**: `maxValues` 1 000 against
  `maxCells` 550 000, a factor of 550 where SSB's is 16.

Two claims were drafted and then corrected before landing, both by reading the surrounding file
instead of trusting the new datum: Oslo is **not** the first sub-national installation here
(Linköping, Sundsvall and Västerås were already listed), and its 1 000-value ceiling is **not**
unusually low — it is the single most common `maxValues` in the inventory, on 19 installations, and
looks like the PxWeb default. What is genuinely distinctive is the *ratio*, not either number.

Oslo also meets the criteria for the operational table in `SKILL.md` (DATABASEID known, hierarchy
walked, `?query=` probed). It has deliberately not been promoted there — that table is the
seven-installation orientation list, and the decision to grow it belongs to a separate round.

### Second eval run (2026-09-04), six scenarios including Oslo

All six passed. The run independently reproduced the three-way format-default finding on three
installations — SSB json-stat2, SCB raw PX, Faroe Islands PX-JSON — and reproduced the SSB
`aggregallowed` 400, this time with the correctly stripped `agg:` name. Two gaps it exposed have
been closed:

- **When `agg:` is unavailable, the level you want may already be an ordinary item code.**
  Hierarchical classifications carry their levels in the code itself: SSB 14700's `VareTjenesteGrp`
  runs `00` → `01` → `01.1` → `01.1.1`, and 07459's `Region` runs 1 digit (country) → 2 (county) →
  4 (municipality). Added to Step 4, with the limit that this is **not** a substitute for `agg:` on
  time series — 07459 carries 41 two-digit county codes because it keeps historical ones, so
  selecting them all mixes boundaries across reforms.
- **No recipe for checking a query against the ceilings.** Step 1 now states it: cells are the
  product of the selected value counts, values the sum, both computable from metadata before
  sending anything.

One claim from the run did **not** survive checking and was not written down: it reported a
metadata field `eliminationValueCode` at Statistics Finland. Finland's variable objects carry
`code`, `text`, `values`, `valueTexts`, `elimination`, `time` and `map` — there is no such field,
at Finland or anywhere else probed. Step 3 now says so explicitly, since the absence is what makes
the omission trick necessary. `map` (e.g. `"Alue 2026"`) is real and previously undocumented; Step 3
now notes that installations may add fields of their own.

- **`scripts/build_zip.sh`** (after the `ssb-pxwebapi-v2-skill` pattern) plus
  `.github/workflows/check-v1-zip.yaml`, which rebuilds the ZIP and `diff -r`s it against the
  committed one. The hand-built ZIP shipped `CLAUDE.md` and had no top-level directory; both are
  fixed, and the class of error is now caught by CI instead of documented around.
- **`evals/eval-scenarios.md`** — five end-to-end scenarios aimed at the passages this release
  shortened. Success criteria describe form and choices, never a numeric value.
- `README.md` file tree gained `CHANGELOG.md`, `evals/` and `scripts/`; `CLAUDE.md` gained a release
  checklist, the corrected section order, the sibling-check rule, and a note that the repo folder
  (`pxwebapi-v1-generic-skill`) does not match the frontmatter name (`generic-pxweb-v1-skill`).

- Addendum 2026-09-23, no version change: **the README is reworded to the open [Agent Skills](https://agentskills.io) standard.** ChatGPT and Codex now read skills in the same format, so "Claude Skill" became "Agent Skill", the intro names both Claude and ChatGPT, and the installation section gained its own `.agents/skills/` block (per OpenAI's documentation <https://developers.openai.com/codex/skills/>, read 2026-09-23 — untested here). README only; `SKILL.md` is unchanged, but the zip was rebuilt because the README ships inside it
- Addendum 2026-09-24, no version change: **MIT licence.** The repository now has `LICENSE` (MIT, © 2026 Jan Bruusgaard) at its root, and `scripts/build_zip.sh` puts it in the zip — MIT requires the notice to travel with every copy. The README's licence section now separates the skill (MIT) from the data it fetches (each agency's own licence). `CLAUDE.md` and the CI workflow's `paths:` updated. `SKILL.md` frontmatter gained `license: MIT. LICENSE has complete terms` (the optional Agent Skills `license` field); the body is unchanged

## 0.11.0 — 2026-09-01

One new section. It closes a failure mode that is specific to v1 being POST-only: an assistant can
do the whole workflow correctly and only discover at the last step that its tooling cannot retrieve
data at all.

- **New section "Environment check — before Step 1"**, placed after the v1-vs-v2 pointer and before
  the Workflow. It asks one question up front — *can this environment send an HTTP POST with a JSON
  body?* — and names the three cases:
  - **Bash/shell with network access** to the target host → `curl -X POST` works, proceed normally.
  - **A GET-only web-fetch tool** (one restricted to URLs already seen in a search or fetch result)
    → **cannot** retrieve data. GET reaches metadata, the database/table hierarchy and `?config`,
    and stops there. This is not a limitation to work around; in v1 there is no GET data endpoint
    to fall back on.
  - **An MCP tool wrapping HTTP with POST support** → works if connected.

  The GET-only branch is the point of the section. Instead of abandoning the task, do the parts that
  genuinely don't need POST — identify the installation, walk the hierarchy, pin down the exact
  table and its variable codes from metadata (Steps 1–2) — then route to **Fallback** for the
  figures: hand over the table's URL in the agency's web front end and its "API query for this
  table" button, which emits a ready-made POST body the user or a POST-capable tool can run.

  The closing instruction is the data-integrity rule applied to a *tooling* constraint rather than
  an API failure: state plainly that the figures could not be retrieved in this environment, and
  substitute nothing — not memory, not a third-party aggregator. Without it the GET-only case is
  exactly the situation that tempts an assistant into a plausible number.

Deliberately **not** done:

- **Not propagated to the v2 siblings.** In v2 data retrieval is a GET, so a GET-only fetch tool can
  read the data cube there. The failure mode this section prevents does not exist in
  `generic-pxweb-v2-skill`, `ssb-pxwebapi-v2` or `scb-pxwebapi-v2`.
- **No environment detection logic.** The section describes the classes of tooling and lets the
  assistant recognise its own; probing for POST capability against a live agency host would spend a
  request to learn something already known locally.

## 0.10.0 — 2026-08-31

A broad installation inventory, and two corrections that came out of probing it. Every claim
below was verified against live installations on 2026-08-31.

- **New `references/installations.md`** — 49 known v1 installations with status, languages and
  limits, grouped by country. Sourced from the two catalogues shipped with the R package `pxweb`
  (rOpenGov), merged: URLs and coverage from the development version on GitHub (46 entries,
  modern URLs), the three entries that exist only in CRAN 0.17.0 (`data.ssb.no`, `px.rsv.is`,
  `pxwebapi2.stat.fi`), and **every limit read from live `?config`**.

  43 of the 49 responded. The six that did not are listed with their exact failure.

  This does **not** replace the seven-row table in `SKILL.md`. That table stays the operational
  list — base URL through DATABASEID, hierarchy walked, `?query=` support probed. The new file
  is verified only to the LANGUAGE level. `CLAUDE.md` now records the two levels and the rule
  that an entry cannot be promoted without probing `?query=` and finding its DATABASEID.

- **The bare error text is localised — a correction to how the existing rule reads.** The skill
  already said several installations return a bare `Bad Request` with no diagnostic. Probing
  found Spain's judicial statistics answering **`Solicitud incorrecta`**. Anything that tests for
  the literal string `Bad Request` misclassifies that response, and a failed call can then read
  as an empty result. `SKILL.md`'s integrity bullet and `references/troubleshooting.md` now state
  the structural rule instead: **any 4xx without a JSON body is a failed request.** The 400-body
  table grew from four installations to six.

- **`?config` answered on 43 of 43 reachable installations.** It is universal in v1, not a
  feature some installations happen to offer — `SKILL.md` Step 1 now says so with the number
  behind it. Two findings came with it:
  - **`maxCells` is absent from five payloads** (`etab.llv.li`, Sundsvall, `openstat.psa.gov.ph`,
    `pc-axis.geostat.ge`, Västerås). The field table implied it was always present. Absence is
    not "no cell limit" — the 403 still applies; the ceiling has to be found by bisection.
  - **Third-party limits are unreliable.** Of the 26 installations described by both the R
    catalogue and `?config`, **10 disagree on the call limit and 10 on the value limit**, some by
    orders of magnitude (`askdata.rks-gov.net`: catalogue 10 calls/10 s, `?config` 100 000). The
    pattern is that catalogues record what agencies *publish* while `?config` reports what the
    installation *enforces* — SSB is the clean case, documented at 30 calls/60 s and enforcing
    300. `CLAUDE.md` now forbids writing a limit into this skill from any other source.

- **Two catalogue URLs are wrong**, recorded in the new file and corrected in its tables:
  `pc-axis.geostat.ge` answers 404 over `http` and JSON over `https`; `data.ssb.no` redirects
  `http` → `https`. Geostat is the instructive one — a probe that followed the catalogue
  faithfully would have reported a live installation dead.

Deliberately **not** done:

- **No propagation to the sibling skills.** The integrity rule is mirrored in
  `generic-pxweb-v2-skill`, `ssb-pxwebapi-v2` and `scb-pxwebapi-v2`, but the API-failure bullet
  is already marked as deliberately v1-specific. The localisation finding concerns v1 error
  payloads only.
- **`?query=` support was not probed** for the 42 new installations. Without it they cannot be
  promoted to the `SKILL.md` table, and the new file says so.
- **No limits from the R catalogue** anywhere in the skill, including for the six installations
  that did not respond — they have no limit column at all rather than an unverified one.

## 0.9.0 — 2026-08-30

Versioning introduced, plus the data-integrity rule the v2 sibling skills carry.

- **Versioning introduced** (`metadata.version` in `SKILL.md` frontmatter + this log). A user holding an old copy previously had no way to tell
- **New section "Data integrity — the base rule"**, placed after the POST-only opening and before the installation table: **never state a number you have not fetched from the API in this conversation.** Six bullets — no numbers from memory, no other sources in the same answer, say so when the API fails, no interpolation, mark your own calculations, show `status` values as they are. The rule previously existed only in `ssb-pxwebapi-v2`; it has nothing to do with Norway, and the argument is *stronger* in a vendor-neutral skill that can point at any agency

  Two bullets are deliberately v1-specific:
  - The `status` bullet notes that the symbols are defined **per PX file** (`DATASYMBOL1`–`6`), so they vary between agencies and even between tables — don't assume `.` and `..`
  - The API-failure bullet notes that this matters more in v1 than in v2, because several installations (SCB, Finland, Greenland) return a bare `Bad Request` with no diagnostic, which makes a failed call easy to mistake for an empty result

  There is **no** `discontinued` bullet — v1 has no such flag; hierarchy nodes carry only `updated`.

  `CLAUDE.md` records that the section outranks the rest of the skill, and that it is mirrored in `generic-pxweb-v2-skill`, `ssb-pxwebapi-v2` and `scb-pxwebapi-v2` — a change to the rule belongs in all four.
- Sibling skills: `generic-pxweb-v2-skill` 0.10.0 released at the same time. It now carries the response-side material developed here (json-stat2 `extension` semantics, `extension.px`, status codes, the classification model behind `agg_`/`vs_`), and routes v1-only agencies here. The **request** side deliberately does not transfer in either direction

  One correction worth knowing if you work across both: v2 returns **400** when a non-eliminable variable is omitted, where v1 returns **all of that variable's values** instead. And the cell-limit response is **400** in v2, not v1's **403**. These are the two mistakes people carry between the APIs.
- **Clarified that `PxWebApiData` is not a v1-only client.** Since 1.9.0 the R package covers both API versions — v1 through `ApiData()`, v2 through a separate snake_case interface (`api_data()`, `query_url()`, `meta_data()`, …), with a vignette for each. A user arriving with a `PxWebApiData` script is therefore no evidence that the installation is on v1; check the base URL instead
