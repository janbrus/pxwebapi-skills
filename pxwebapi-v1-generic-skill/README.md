# Agent Skill: PxWebApi v1 (Generic)

An [Agent Skill](https://agentskills.io) — a `SKILL.md` with workflow and rules plus reference files. It guides AI tools such as Claude and ChatGPT to
access official statistics from any **PxWebApi v1** installation. This is the older, http POST-based PxWeb 1.0 API that most PxWeb installations worldwide still run.

It is the v1 counterpart to `generic-pxweb-v2-skill`, and shares its vendor-neutral approach.

## What is PxWebApi v1?

PxWebApi is the REST API of PxWeb, the statistical database software developed by Statistics
Sweden (SCB) and used by statistical agencies across the Nordics and beyond. Version 1.0 has
been in service since the mid-2010s. A v2 exists, but adoption is partial — many agencies have
no announced migration date, so v1 remains the API most PxWeb users actually meet.

**The defining property: data is retrieved with HTTP POST only.** A GET against a table URL
returns that table's metadata, not its numbers. Queries are JSON documents posted to the table's
own URL.

Installations verified live on 2026-08-28:

| Agency | Base URL |
|---|---|
| Statistics Finland | `https://pxdata.stat.fi/PXWeb/api/v1/fi/StatFin` |
| Statistics Iceland | `https://px.hagstofa.is/pxis/api/v1/is/{database}` |
| Statistics Faroe Islands | `https://statbank.hagstova.fo/api/v1/en/H2` |
| Statistics Greenland | `https://bank.stat.gl/api/v1/en/Greenland` |
| Statistics Estonia | `https://andmed.stat.ee/api/v1/et/stat` |
| Statistics Norway (SSB) | `https://data.ssb.no/api/v0/no/table` |


The list is not exhaustive. More than 50 national and regional agencies run PxWeb. SSB also runs PxWebApi version 2, which is recommended. Statistics Sweden (SCB) is not in the list: it runs version 2, and closes version 1 at the turn of 2026/2027.

## What this skill does

- Guides the agent through the v1 workflow: locate table → read metadata → build query → POST → present result.
- Works with any v1 installation. You supply the base URL.
- Covers hierarchy navigation and `?query=` search, including **which installations lack search**.
- Documents the v1 query body and all five filters (`item`, `all`, `top`, `agg:`, `vs:`).
- Explains the elimination rules, which decide what happens to variables you leave out.
- Handles aggregations and groupings, which v1 metadata does not expose. This includes a verified
  method for discovering them, and an explanation of the `.vs`/`.agg` files they come from.
- Explains the split between file-based installations (most of them, `.px` in the URL) and the
  relational ones (SSB, SCB)
- Fully in English for international use
- Output follows the open [json-stat2](https://json-stat.org/) format, which is also offered by Eurostat and the
  World Bank APIs.

## Corrections to the published documentation

Everything in this skill was reproduced with `curl` against live installations. Three points
where current behaviour differs from the official PxWeb 1.0 specification and from several agency
guides:

- **Format names are hyphenated.** `json-stat2` and `json-stat` work; the documented `jsonstat2`
  and `jsonstat` return `400` on both SSB and SCB.
- **Multiple wildcards in one `all` selection work** (`["199*", "202*"]`), though the
  specification states only one is permitted. Older builds may still enforce the limit.
- **Exceeding the cell limit returns http `403`**, not `400` or `413`, with the body
  `{"error":"Too many values selected"}`.

## What this skill does NOT include

- Country-specific table lists. Table ids differ per installation.
- Country-specific aggregation names or regional codes.
- Country-specific metadata conventions.

## File structure

```
generic-pxweb-v1-skill/
├── SKILL.md                  # Main skill entrypoint (loaded on trigger)
├── README.md                 # This file
├── CHANGELOG.md              # What changed for users, per version
├── DEVLOG.md                 # Maintainer's log: what was verified live, where and when
├── CLAUDE.md                 # Guidance for Claude Code when editing this skill
├── references/               # Loaded on demand
│   ├── query-syntax.md       # Query body, filters, elimination, aggregations, cURL
│   ├── api-details.md        # URL structure, navigation, search, formats, limits
│   ├── px-files-and-classifications.md  # PX files, .vs/.agg, PX keywords behind the metadata
│   ├── json-stat2.md         # json-stat2 as v1 delivers it: reading rules first, table-order indexing, mandatory notes, links
│   ├── troubleshooting.md    # HTTP codes and the three v1 error payloads
│   ├── installations.md      # 49 known v1 installations: status, languages, ?config limits
│   └── v1-vs-v2.md           # Translation guide, and using v2 to fill v1's gaps
├── docs/                     # Not shipped
│   ├── llms-template.txt     # For agencies: an llms.txt any v1 installation can fill in
│   ├── llms-example-statfin.txt          # The template filled in for Statistics Finland
│   ├── skill-map-workflow.svg            # Diagram: environment check, Steps 1–5, the API call in each step
│   ├── skill-map-checks-and-packaging.svg  # Diagram: what is verified by hand and what goes in the ZIP
│   └── skill-map.html        # Both diagrams with explanations. Open in a browser from a cloned repository
├── evals/                    # Repo-internal: scenarios for testing the skill end to end
└── scripts/
    └── build_zip.sh          # Builds the distribution ZIP (user-facing files only)
```

`SKILL.md`, `README.md`, `CHANGELOG.md` and `references/` are what ships, together with `LICENSE` from the repository root. `DEVLOG.md`,
`CLAUDE.md`, `evals/` and `scripts/` are repo-internal and deliberately excluded from the ZIP. `docs/` is written for people, not for the
model: an `llms.txt` template for agencies, and a skill map of the workflow. It stays out of the ZIP too.

## Installation

### Claude.ai and Claude desktop

1. Download [generic-pxweb-v1-skill.skill](generic-pxweb-v1-skill.skill) (*Download raw file* on GitHub), or build it with
   `scripts/build_zip.sh` — do not pack the folder by hand, or repo-internal files end up in the package
2. Go to **Settings → Plugins → Browse plugins → Add → Upload plugin**
3. Pick the `.skill` file

The menus are from Claude desktop (December 2026). The `.zip` file is the same package, and both can be used.

![Download raw file on GitHub, then Settings → Plugins → Browse plugins → Add → Upload plugin in Claude](../docs/img/claude-install-skill.png)

To update, download the new `.zip` file, go to **Settings → Plugins**, click **⋯** next to the skill → **Upload new version** and pick the file.

![To update: Settings → Plugins, ⋯ next to the skill → Upload new version](../docs/img/claude-replace-skill.png)

Under **Settings > Capabilities**, *Cloud code execution and file creation* must be on. For the skill to fetch data itself, without an MCP server, also turn on *Allow network egress* and add the installation's domain (e.g. `*.stat.fi`) under *Additional allowed domains*.  

![Settings > Capabilities: code execution, network egress og *.ssb.no under Additional allowed domains](../docs/img/claude-allow-domain.png)

### Claude Code

Unpack the ZIP file into the skills directory. Its top folder carries the installed name `generic-pxweb-v1-skill` (the frontmatter `name`); the repository folder is `pxwebapi-v1-generic-skill`:

```bash
unzip generic-pxweb-v1-skill.zip -d ~/.claude/skills/

# or symlink from the root of a cloned repository, so that git pull keeps the copy current
ln -s "$PWD/pxwebapi-v1-generic-skill" ~/.claude/skills/generic-pxweb-v1-skill
```

### ChatGPT and Codex

ChatGPT and Codex read skills in the same format from `~/.codex/skills/` for all projects (Windows: `%USERPROFILE%\.codex\skills\`) and from `.agents/skills/` for one project (see [OpenAI's documentation](https://developers.openai.com/codex/skills/)). Unpack the ZIP file there; its top folder `generic-pxweb-v1-skill/` carries the installed name:

```bash
# Mac/Linux
unzip generic-pxweb-v1-skill.zip -d ~/.codex/skills/

# Windows (PowerShell)
Expand-Archive generic-pxweb-v1-skill.zip -DestinationPath $env:USERPROFILE\.codex\skills
```

ChatGPT's `$skill-installer` fetches folders, not ZIP files, and brings the repo-internal files along. Standalone skills are available in the ChatGPT desktop app, Codex CLI and the IDE extension; on web and mobile the skill has to be packaged as a plugin.

## Related skills

- `generic-pxweb-v2-skill` — the same coverage for PxWebApi v2
- `ssb-pxwebapi-v2` — Norway-specific v2, with curated table lists and codelist documentation
- `scb-pxwebapi-v2` — Sweden-specific v2

## Sources

Built from the PxWeb 1.0 specification (SCB, 2024-10-14), Statistics Norway's
*API mot Statistikkbanken — brukerveiledning* (October 2024) and its accompanying course material,
Statistics Finland's *How to use the Statfi PxWeb API*, the PX-file format specification
(AXIS-VERSION 2013) and the PC-Axis classification-file documentation — and verified against seven
live installations on 2026-08-28.

## License

The skill itself (`SKILL.md`, `references/` and the scripts) is licensed under the [MIT License](https://github.com/janbrus/pxwebapi-skills/blob/main/LICENSE), © 2026 Jan Bruusgaard. The licence text lives in the repository root and ships in the zip as `LICENSE`. MIT covers the skill, not the data it fetches, which is licensed by each agency (see below).

PxWeb and PxWebApi are open source: https://github.com/PxTools/PxWebApi.
Data licensing depends on the individual agency. SSB, for example, publishes under CC BY 4.0.
