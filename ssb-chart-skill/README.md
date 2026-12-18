# Agent Skill: SSB Chart

En [Agent Skill](https://agentskills.io) — en `SKILL.md` med arbeidsflyt og regler pluss referansefiler — som lærer AI-verktøy som Claude og ChatGPT å presentere norsk offentlig statistikk fra SSB nært SSBs visuelle stil — som diagram, tabell eller dashboard.

Skillen styrer **hvordan** data vises, ikke hvordan de hentes. Bruk den sammen med [`ssb-pxwebapi-v2`](../ssb-pxwebapi-v2-skill/) som henter dataene; denne skillen tar JSON-stat2-responsen og gjør den om til en korrekt, SSB-stilet visualisering.

## Hva skillen gjør

- Skiller mellom to **rendringsmål** som ikke deler stilregler: *inline chat-widget* (kun data-blekket styres av skillen — akser, bakgrunn, mørk modus og typografi følger vertens designsystem) og *frittstående leveranse* (nedlastbar HTML, PDF, Excel — full SSB-stil). Punktene under gjelder frittstående leveranse med mindre annet er nevnt
- Bruker SSBs **fargesystem** som standard (kategorisk, sekvensiell og divergerende palett) med verdier i hex/RGB/CSS/JS/Python/openpyxl. Paletten er kontrollert for kontrast og fargeblindhet. Du kan velge egne farger; kontrastkravene gjelder uansett
- Setter riktig **typografi** (Open Sans for titler og tekst, Roboto Condensed for tabell-header, med Arial-fallback)
- Gir en **diagramvalg-matrise** — når man skal bruke linje, horisontal søyle, kake/ring, kart, scorecard, scatter, histogram eller small multiples, og hva man skal unngå (3D, doble y-akser, avkortet y-akse på søyler og areal)
- Beskriver **JSON-stat2 → chart-config**-oppskriften: riktig tids-sortering via `category.index`, desimaler per metric fra `category.unit`, manglende verdier som visuelle hull (aldri interpolert) og status på et tall (f.eks. foreløpig) som et merket punkt
- Dekker **stilregler per output-format**: React/HTML (Recharts, Chart.js), vanilla JS + Chart.js v4, PowerPoint, Excel, matplotlib og markdown-tabeller
- Setter **overskrift, undertittel, kilde og fotnoter inne i figuren**, også i en chat-widget, så de følger med når figuren lagres som bilde. Overskriften er deklarativ, og kildelinjen følger språket (`Kilde: SSB, tabell {id}. Sist oppdatert: {dato}.`)
- Håndhever **statistisk integritet**: y-akse fra 0 på søyler og areal, jevne tidsintervaller, synlig enhet og periode, manglende data vist som hull — ikke skjult
- Følger **WCAG AA** (≥3:1 ikke-tekst, ≥4.5:1 tekst) og krever at diagrammet fungerer uten farge alene

## Filstruktur

```
ssb-chart-skill/
├── SKILL.md                       # Hovedinstruksjoner: prinsipper, rendringsmål, palett, typografi, diagramvalg, sjekkliste
├── README.md                      # Denne filen
├── CHANGELOG.md                   # Endringslogg — versjon står i SKILL.md-frontmatter
├── ssb-chart-skill.skill          # Ferdigpakket skill — last opp i Claude
├── ssb-chart-skill.zip            # Samme pakke som .skill — pakk ut i .claude/skills/, eller i .agents/skills/ for ChatGPT/Codex
├── references/
│   ├── chart-selection.md         # Beslutningsmatrise per diagramtype (linje, søyle, ring, kart, scorecard …)
│   ├── color-system.md            # Komplett fargespesifikasjon i alle formater (CSS/JS/Python/Recharts/Chart.js/matplotlib)
│   ├── format-guidelines.md       # Stilregler per leveranseformat (React, vanilla JS, PPTX, Excel, matplotlib, markdown)
│   └── jsonstat-to-chart.md       # Oppskrift: JSON-stat2-respons → chart-datasets (labels, decimals, status som hull eller flagg)
└── docs/                          # Tillegg: følger ikke med i zip
    ├── skillkart-arbeidsflyt.svg      # Diagram over arbeidsflyten: ni steg, delt i rendringsmål A (widget) og B (frittstående)
    ├── skillkart-sjekk-og-pakking.svg # Diagram over hva som sjekkes for hånd og hva som pakkes i zip
    └── skillkart.html                 # Begge diagrammene med forklaring. Åpnes i nettleser fra en klonet mappe
```

`CLAUDE.md`, `DEVLOG.md` og `scripts/` er for internt vedlikehold og følger ikke med i pakken.

## Installasjon

### Claude.ai og Claude desktop

1. Last ned [ssb-chart-skill.zip](ssb-chart-skill.zip) (*Download raw file* på GitHub), eller bygg den fra repoet med `scripts/build_zip.sh` (ikke pakk mappen selv — da følger `CLAUDE.md` og `scripts/` med). Pakken har toppmappe `ssb-chart/` og inneholder kun `SKILL.md`, `README.md`, `CHANGELOG.md`, `references/` og `LICENSE`
2. Gå til **Settings → Plugins → Browse plugins → Add → Upload plugin**
3. Velg `.zip`-fila

Menyene er fra Claude desktop (desember 2026). `.skill`-fila er den samme pakken, og begge kan brukes.

Under **Settings > Capabilities** må *Cloud code execution and file creation* være på. For å oppdatere laster du ned den nye `.zip`-fila, går til **Settings → Plugins**, klikker **⋯** ved skillen → **Upload new version** og velger fila. [Skjermbilder](https://github.com/janbrus/pxwebapi-skills#claudeai-og-claude-desktop).

### Claude Code

Pakk ut zip-filen i din globale eller prosjektspesifikke skills-katalog. Toppmappen heter `ssb-chart`:

```bash
# Globalt (tilgjengelig i alle prosjekter)
unzip ssb-chart-skill.zip -d ~/.claude/skills/

# Per prosjekt
unzip ssb-chart-skill.zip -d .claude/skills/

# Eller symlenke fra roten av et klonet repo — da holder git pull kopien oppdatert
ln -s "$PWD/ssb-chart-skill" ~/.claude/skills/ssb-chart
```

### ChatGPT og Codex

ChatGPT og Codex leser skills i samme format fra `~/.codex/skills/` for alle prosjekter (Windows: `%USERPROFILE%\.codex\skills\`) og fra `.agents/skills/` for ett prosjekt (se [OpenAIs dokumentasjon](https://developers.openai.com/codex/skills/)). Pakk ut zip-filen der. Toppmappen `ssb-chart/` har det installerte navnet:

```bash
# Mac/Linux
unzip ssb-chart-skill.zip -d ~/.codex/skills/

# Windows (PowerShell)
Expand-Archive ssb-chart-skill.zip -DestinationPath $env:USERPROFILE\.codex\skills
```

ChatGPTs `$skill-installer` henter mapper, ikke zip-filer, og tar da med de repo-interne filene. Frittstående skills er tilgjengelige i ChatGPT desktop-app, Codex CLI og IDE-utvidelsen; på web og mobil må skillen pakkes som plugin.

## Bruk sammen med datakilde-skillen

Denne skillen inneholder **ingen datahenting** — den forutsetter at du allerede har en JSON-stat2-respons fra SSBs PxWebApi v2. Last derfor opp begge skillene sammen for komplett arbeidsflyt:

- **`ssb-pxwebapi-v2`** — søker, utforsker og henter SSB-data. Eier dataformat-spesifikasjonen (`references/json-stat2.md`) som denne skillen peker til i stedet for å gjenta.
- **`ssb-chart`** (denne) — styrer presentasjonen av de hentede dataene.

For svenske data finnes en parallell `scb-pxwebapi-v2`-skill; for vilkårlige PxWebApi v2-installasjoner finnes `generic-pxweb-v2-skill`. Chart-skillen er bevisst SSB-spesifikk (SSBs palett og kildelinje) og er ikke ment for andre datakilder.

## Lisens

Skillen (`SKILL.md`, `references/` og skriptene) er lisensiert under [MIT-lisensen](https://github.com/janbrus/pxwebapi-skills/blob/main/LICENSE), © 2026 Jan Bruusgaard. Lisensteksten ligger i repo-roten og følger med i zip-filen som `LICENSE`. MIT gjelder skillen, ikke dataene den henter — de har sin egen lisens, se under.

Skillen er et hjelpemiddel for visualisering av SSBs åpne data. Data fra SSB er lisensiert under [CC BY 4.0](https://www.ssb.no/diverse/lisens).

Fargesystemet er basert på SSBs offisielle designsystem og Plotly-template. Inspirert av Try sin ssb-dataviz-skill.
