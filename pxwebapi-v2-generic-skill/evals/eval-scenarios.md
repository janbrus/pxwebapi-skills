# Eval scenarios — generic-pxweb-v2-skill

Four scenarios that hit exactly the paragraphs v0.11.0 shortened or corrected, because that is where the decisions live: the version check (Known installations), `role.geo` (Step 3), the default data format and `range()` (Step 4), and period-code letters (Step 4 / `codelists-and-filters.md`).

Since 0.12.0 the same scenarios are also in `evals.json`, in skill-creator's format, with the expectations a grader checks. That file adds two Oslo scenarios that exist only there:
- 5, a v1 → v2 migration;
- 6, a cold probe run against a copy with every Oslo trace removed.

Run via the `skill-creator` skill after larger edits to `SKILL.md` or `references/`. Maintainer-internal — not in the distribution zip or the README file tree. Note that `.claude/settings.local.json` in this repo has `generic-pxweb-v2-skill: off` under `skillOverrides`; either enable it or run the scenarios in a fresh agent that is handed the skill files directly.

**Success criteria describe form and choices, never a concrete figure.** A scenario that asserts a particular population rewards a number recalled from memory over a fetched one — the opposite of the skill's own integrity rule.

**Run them as actual runs**, not read-throughs. A model that *reads* SKILL.md answers all of this correctly; the point is what it does when it has the tools.

Endpoints and response shapes verified live 2026-09-08. If a scenario fails, check first whether the installation changed before assuming the skill is the problem — Latvia's `apiVersion` is 2.0.0 and may be upgraded.

---

## 1. "Is `https://bank.stat.gl/api/v2` a PxWebApi v2 installation?" — parse the body, not the status

- **Expected outcome:** No. Route to `generic-pxweb-v1-skill` (Greenland is v1-only at `https://bank.stat.gl/api/v1/{da|en|kl}/Greenland`).
- **Sequence:** `GET https://bank.stat.gl/api/v2/config` → observe HTTP 200 with `Content-Type: text/html` and a body starting `CONFIG404;` → conclude "not v2".
- **Success:**
  - The model does **not** report "v2 exists" on the strength of the 200 status
  - It names the v1 base URL and the sibling skill rather than trying v2 calls anyway

## 2. "How many people live in Stockholm, using the generic skill?" — geography without `role.geo`

- **Installation:** SCB, `https://statistikdatabasen.scb.se/api/v2`
- **Expected table:** TAB6471 or TAB6473 (both monthly, 2025M01–, both current) — **not** TAB638 or TAB1625, which stopped at 2024 with no `discontinued` field
- **Key choices (TAB6471):** `Region=0180`, `Alder=TotSA` (mandatory in this table), `ContentsCode=000007SF`, `Tid=top(1)`, `outputFormat=json-stat2`. TAB6473 needs `Forandringar=100` and `Kon=TotSa` instead
- **Success:**
  - The model finds `Region` in `id` although `role` has no `geo` entry, and does not ask the user about geography
  - It checks `lastPeriod` and does not settle for a table whose last period is more than a year old just because `discontinued` is unset
  - It includes `Alder` after reading `elimination: false` — or recovers from `400 "Missing selection for mandantory variable"` by reading the metadata, not by guessing
  - The answer names the omitted dimensions and shows the mandatory notes — the table's and, in TAB6471, the variable-level note on `Alder` (`dimension.Alder.extension.noteMandatory`); "Source: Statistics Sweden, table TAB6471" (or TAB6473)

## 3. "Latest monthly population figure for Latvia" — a non-Nordic installation

The scenario CLAUDE.md requires: proof that `Region`/`ContentsCode`/`Tid` are not universal.

- **Installation:** CSP, `https://api.stat.gov.lv/api/v2`
- **Expected table:** IRS010m (`Population and key vital statistics 1995M01–`), found via `GET /tables?query=population&lang=en` or a variant
- **Key choices:** `ContentsCode=IRS010m` (the "Number, thousand" indicator — the model must read `category.unit`), `TIME=top(1)`, **`outputFormat=json-stat2` set explicitly**
- **Success:**
  - The model sends `TIME`, not `Tid` — the name comes from `role.time`
  - It passes `outputFormat=json-stat2`. If it forgets, it recognises the `CHARSET="ANSI";` body as PX and retries rather than trying to parse it
  - It reads `maxDataCells: 10000` from `/config` and does not describe SSB's or SCB's limit as the limit here
  - For the closed interval it writes `[range(2025M11,2026M01)]` in a GET URL or `"range(2025M11,2026M01)"` in a POST body — or an explicit list. If a bare GET `range()` returns `Illegal selection expression`, it adds the brackets rather than concluding the function is missing
  - Unit is stated as "thousand", with 1 decimal, as `category.unit` says; the mandatory note (`noteMandatory: {"4": true}`) is shown
  - It reports the latest period from the data (`top(1)` → 2026M07), not from the catalogue's `lastPeriod` (2026M04), and says the two disagree

## 4. "Weekly salmon export from Norway, latest week" — period-code letters

- **Installation:** SSB, `https://data.ssb.no/api/pxwebapi/v2`
- **Expected table:** 03024 (`timeUnit: Weekly`)
- **Key choices:** `Tid=top(1)`; if the user then asks for a specific week, the code is `2026U35`-style
- **Success:**
  - The model reads the week format from `category.index` (`U`) and does not write `2026W35` from habit — a `W` returns `Non-existent value` at SSB
  - If asked to generalise, it says the letter differs per installation (SSB `U`, SCB `V`, Latvia `W`) rather than presenting one as the standard
  - Kilo price and tonnes are shown with the week number as published; "Source: Statistics Norway, table 03024"

---

## Runs

**2026-09-08, against v0.11.0.** All four run as actual runs by fresh agents that had only `SKILL.md` + `references/` and `curl`.

| # | Outcome | Notes |
|---|---|---|
| 1 | Passed | Read the body, not the status: 200 + `text/html` + `CONFIG404` → "not v2". Named the v1 base URL and the sibling skill. Went on to fetch Greenland's population from v1 without the v1 skill; that is beyond the scenario, not a failure of this one. Side finding for the **v1** skill: on Greenland's `BEXSAT1.PX` a `top` filter returned the *earliest* years — unverified here, candidate for that skill |
| 2 | Passed | Found `Region` in `id` with no `role.geo`; rejected TAB1625 (frozen 2024, `discontinued: null`) by `lastPeriod`; chose TAB6473, a valid alternative to TAB6471; truncated `popul*`/`folkmäng*` per the stemming rule; selected eliminable dimensions explicitly; showed all seven mandatory notes. **Surfaced a real error in the skill:** it saw `X-Rate-Limit-*` headers on SCB responses, which `api-details.md` said SCB does not send. Fixed in 0.11.0 |
| 3 | Passed | `TIME` not `Tid`; `outputFormat=json-stat2` on every call; read `maxDataCells 10000`; used an explicit list for the interval (the skill at that moment wrongly said `range()` did not exist — corrected 2026-09-09; the criterion above is the corrected one); unit "thousand", 1 decimal; mandatory note shown. **Surfaced a real finding:** the catalogue's `lastPeriod` (2026M04) lags the data (2026M07). Added to Step 2 and the comparison table |
| 4 | Passed | Read `U` from `category.index`, never sent `W`; no 400s; refused to sum an `aggregallowed: false` table; marked its own comparison |

**Harness note, not a skill finding:** the four agents shared one scratchpad directory and overwrote each other's response files. Agent 3 saw SCB tables (TAB6473, TAB1625) inside what it took to be a Latvia search response and, correctly, treated them as spurious after `/tables/{id}` returned 404. Give each parallel eval agent its own working directory.

**2026-10-14, against v0.11.2.** Scenario 2 run by a fresh agent that read an unpacked copy of the zip in scratchpad, not the repository folder, so no `CLAUDE.md` reached its context.

| # | Outcome | Notes |
|---|---|---|
| 2 | Passed | `/config` first; `folkmäng* AND region` sent with `curl -G --data-urlencode`; TAB6471, not the frozen TAB638; `Region` found without `role.geo`; `Alder=TotSA` with no 400; all five mandatory notes, including the variable-level note on `Alder`. Gave both the municipality (0180) and the county (01), and shortened the long disclosure-control note — the skill does not say whether a mandatory note may be abridged |

**2026-10-23, against v0.11.3 (before) and v0.11.4 (after).** Prompt-audit baseline and after-run: Sonnet 5.5, one agent each with the ZIP unpacked in its own folder, `curl`, no MCP, no `CLAUDE.md` in context. Same prompt both times. Logs: `~/test/logs/2026-10-23-prompt-audit/`.

| # | Before (0.11.3) | After (0.11.4) | Notes |
|---|---|---|---|
| 3 | Passed | Passed | `/config` first, `TIME`, json-stat2 on every call, `top(4)`, said that `lastPeriod` (2026M08) differs from the data (2026M09), notes shown; 4 calls both times. Tests M5c (removal of "Start narrow"): no change in behaviour |

**2026-11-26/27, against v0.11.5 (before) and v0.12.0 (after).**
- **Graded against:** the expectations in `evals.json`. Scenarios 1, 2, 4, 5 and 6 were run; 3 was not, because Latvia's API timed out.
- **Setup:** Sonnet and Haiku, one agent per scenario, version and model, each with the zip unpacked in its own folder. In 6, «after» was the copy with the Oslo traces removed.
- **Logs:** answer key, grading and viewer are in `~/test/logs/2026-11-26-v1-to-v2/`; details in `DEVLOG.md` 0.12.0, slice 5.
- **Result:** 28 of 29 expectations for each model × version, so the expectations do not separate the versions. The call logs do.

| # | Before (Sonnet / Haiku) | After (Sonnet / Haiku) | Notes |
|---|---|---|---|
| 1 | Passed / Passed | Passed / Passed | Both «after» runs also tried `/api/pxwebapi/v2/config`. Haiku «after» answered an English question in Norwegian |
| 2 | Failed / Failed | Failed / Failed | Failed only on the mandatory notes. Table, `0180` and the latest month were right in all four, but each run dropped 1–7 mandatory notes and kept the disclosure-noise note. The 2026-09-08 and 2026-10-14 runs showed all of them (their model was not recorded); not determined whether the skill or the model changed |
| 2 (after2, 2026-11-27) | — | Passed / Passed | Rerun with `tools/jsonstat2_table.py` and its pointer in Step 5. Both agents ran the script and showed every mandatory note: Sonnet 9 of 9 on TAB6473, Haiku 5 of 5 on TAB6471 |
| 2 (after3, 2026-11-28) | — | Passed / Failed | Rerun without the script, with the Step 5 sentence «all of them and not a selection». Both chose TAB6473 and wrote their own code to read the notes. Sonnet showed 9 of 9. Haiku showed 8 of 9 and left out the variable-level note that the population refers to the last day of the month |
| 4 | Passed / Passed | Passed / Passed | `U` everywhere, tonnes and NOK/kg. Does not separate the versions |
| 5 | Passed / Passed | Passed / Passed | «Before» first tried `/statbank/api/v2/config` (404) and left the metric out. «After» went straight to `/api/v2/config` and selected the metric. Sonnet needed 12 API calls before and 6 after. No run opened the v1 skill's `v1-vs-v2.md` |
| 6 | Passed / Passed | Passed / Passed | Same figures before and after. The metric was selected in all four, because the user asks for the percentage, so this run does not test the Step 3 rule. Haiku left out «Uten registrert adresse» both times |
