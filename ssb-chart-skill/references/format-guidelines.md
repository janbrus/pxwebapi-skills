# Stilregler per output-format

SSB-tilpassede regler for hvert leveranseformat.

**Innhold**

1. Tallformat — språk-bundet: `1 234,5` (no) / `1,234.5` (en), `Intl.NumberFormat` i JS, `format_number` i Python
2. React / HTML: widget-avvik, dashbord-layout, tooltip, hover, fonter, undertittel og kilde-footer
3. Vanilla JS + Chart.js v4: komplett linjediagram med tittel, undertittel, benevning over y-aksen, nullinje, tooltip, fotnoter og kildelinje; status som hull; komplett widget-eksempel med vertens farger og skrift
4. PowerPoint (.pptx): slide-layout, diagrammer, tekst
5. Excel (.xlsx): header, datarader, tallformat, betinget formatering, kildeinfo
6. Python / Matplotlib: tema, kildelinje, benevning, figur, akser
7. Markdown-tabeller: formatering, lange tabeller, kilde

**Avklar rendringsmål før du bruker denne filen.** Seksjonene under er organisert etter *teknologi*, ikke etter rendringsmål, og kodeeksemplene er som utgangspunkt skrevet for **frittstående leveranse** (se SKILL.md → «Rendringsmål»): de hardkoder SSB-chrome som `#274247`-tekst, `#D9DFE0`-rutenett, Open Sans-titler og kildelinje inne i selve diagrammet. Kopieres de rått inn i en **inline chat-widget**, overstyrer de vertens designsystem og bryter mørk modus. Ett eksempel er skrevet for widget: «Widget: overskrift, undertittel og kilde i canvas».

| Seksjon                  | Gjelder                                                        |
| ------------------------ | -------------------------------------------------------------- |
| Tallformat               | Begge rendringsmål                                              |
| React / HTML             | Begge — widget krever avvikene som er listet i seksjonen        |
| Vanilla JS + Chart.js v4 | Begge — widget krever avvikene som er listet i seksjonen        |
| PowerPoint               | Kun frittstående leveranse                                      |
| Excel                    | Kun frittstående leveranse                                      |
| Python / Matplotlib      | Kun frittstående leveranse                                      |
| Markdown-tabeller        | Begge — og eneste tillatte tabellform i widget                  |

Uavhengig av rendringsmål: overskrift, undertittel, kilde og fotnoter inne i figuren, fast seriefarge per kategori med kontrast ≥3:1 (SSB-paletten som standard), `beginAtZero` på søyler og areal, manglende verdier som hull (og flaggede tall som merkede punkter) og desimaler fra data er alltid påkrevd.

---

## Tallformat — språk-bundet

**Gjelder begge rendringsmål.**

Tallformat følger språkvalget (samme regel som i `ssb-pxwebapi-v2`):

- Norsk (`lang=no`): mellomrom som tusenskilletegn, komma som desimaltegn → `1 234,5`
- Engelsk (`lang=en`): komma som tusenskilletegn, punktum som desimaltegn → `1,234.5`

API-et returnerer alltid desimal-punktum uavhengig av språk — formater om ved presentasjon. I JS: `Intl.NumberFormat('nb-NO')` / `Intl.NumberFormat('en-GB')`. I Python:

```python
from decimal import Decimal, ROUND_HALF_UP

def format_number(value, decimals, lang='no'):
    # Vanlig avrunding (halvveis bort fra null), som Intl.NumberFormat i Chart.js: 2,5 → 3.
    # f'{value:.0f}' alene runder halvveis til partall (2,5 → 2). str() gir samme siffer som JS.
    q = Decimal(str(value)).quantize(Decimal(1).scaleb(-decimals), rounding=ROUND_HALF_UP)
    s = f'{q:,.{decimals}f}'  # '1,234.5'
    if lang == 'en':
        return s
    # Som Intl.NumberFormat('nb-NO'): hardt mellomrom, desimalkomma og ekte minustegn
    return s.replace(',', '\u00a0').replace('.', ',').replace('-', '\u2212')  # '1 234,5'
```

`decimals` kommer fra dataene (se `jsonstat-to-chart.md`), aldri hardkodet.

---

## React / HTML (Recharts, D3.js, Chart.js)

**Gjelder begge rendringsmål, men reglene under er skrevet for frittstående leveranse.** I en inline chat-widget gjelder disse avvikene (se SKILL.md → «Rendringsmål»):

- **Tooltip, hover og layout** — følg vertens tokens og konvensjoner. Den hvite tooltipen og dashbordflaten under er lys-modus-farger og bryter mørk modus.
- **Fonter** — bruk vertens `--font-sans`, ikke SSB-fontrekkefølgen.
- **Overskrift, undertittel, fotnoter og kilde** — tegnes inne i figuren, ikke som HTML rundt den: i canvas for Chart.js (se widget-eksemplet under «Vanilla JS + Chart.js v4») og som `<text>` i samme SVG for Recharts og D3. `<p>`-elementet under er bare for frittstående leveranse. Strengbyggingen (språkvalget) er den samme. Fargene er vertens `--text-primary` og `--text-secondary`.
- **Seriefarger** — uendret: hardkodet som hex (SSB-paletten som standard).

**Layout:**
- Dashboard: Scorecard-kort øverst, detaljdiagrammer i 2–3 kolonne grid under
- Dashbordflate `#F0F8F9` (SSB Mørk 1); hvert diagram på hvitt kort uten skygge, 24px mellom kortene
- Diagrammer skalerer med container, minimum 300px bredde
- Responsive breakpoints: 1 kolonne under 768px, 2–3 over

**Tooltip** (som på ssb.no):
- Bakgrunn: `#FFFFFF`
- Ramme: 1px `#899597`
- Tekst: `#274247`
- Border-radius: 4px
- Padding: 8px 12px

**Hover:**
- 70% opacity på ikke-hovrede elementer
- Smooth transition: 150ms

**Fonter:**
- Fontrekkefølgen `'Open Sans', Arial, sans-serif` (tabell-header: `'Roboto Condensed', Arial, sans-serif`), uten nedlasting. Er Open Sans installert hos brukeren, brukes den, ellers Arial. Det gir ingen nettkall og ingen venting

**Undertittel, fotnoter og kilde-footer:** undertittelen står rett under tittelen (14px, `#274247`). Fotnotene står rett over kildelinjen, i samme stil som den.
```jsx
// Velg språk basert på `lang`-parameteren som ble brukt mot API-et
// (se ssb-pxwebapi-v2-skillens språk-seksjon).
const sourceLine = lang === 'en'
  ? `Source: Statistics Norway, table ${tableId}. Last updated: ${updated}.`
  : `Kilde: SSB, tabell ${tableId}. Sist oppdatert: ${updated}.`;
<p style={{ fontSize: '11px', color: '#274247', marginTop: '8px' }}>{sourceLine}</p>
```

---

## Vanilla JS + Chart.js v4

For apper uten React/Vue/build-step. Forutsetter at `formatNumber(value, decimals)` og en JSON-stat2-til-datasets-funksjon er tilgjengelig (se `jsonstat-to-chart.md` for sistnevnte).

**Gjelder begge rendringsmål, men konfigurasjonen under er skrevet for frittstående leveranse.** Chart.js tegner på canvas og kan ikke lese CSS-variabler selv. I en inline chat-widget må du derfor hente vertens tokens eksplisitt i JS — f.eks. `getComputedStyle(document.documentElement).getPropertyValue('--text-muted')` — og sette dem inn der eksempelet hardkoder `#274247` / `#D9DFE0` / `#899597`. Dette er grunnen til at hardkodet hex er riktig for *seriefarger* også i widget, men feil for chrome. Avvik i widget:

- `plugins.title`, `plugins.subtitle`, fotnotene og kildelinjen: i canvas også her, med vertens `--text-primary` på overskriften, `--text-secondary` på resten og `--font-sans` på alt. Widget-eksemplet under viser hvordan.
- `scales.*.ticks.color`, `scales.*.grid.color` og `scales.*.border.color`: vertens tokens, ikke SSB-hex. `plugins.unitLabel.color`: vertens teksttoken — benevningen vises også i widget.
- `plugins.tooltip`: fjern fargene, slik at vertens default gjelder.
- `Chart.defaults.font.family`: vertens `--font-sans`, ikke Open Sans.
- `datasets[].borderColor` / `backgroundColor`: uendret seriefarge-hex (SSB-paletten som standard).
- `beginAtZero`, `spanGaps: false` og desimalhåndtering: uendret. Statistisk integritet er ikke rendringsmål-avhengig.

Last Chart.js med låst versjon. Snutten er testet med 4.4.1, og benevningsboksen bruker et udokumentert grensesnitt som kan endre seg mellom versjoner:

```html
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
```

```js
// Fontrekkefølge for all tekst i diagrammet: Open Sans hvis den er installert, ellers Arial.
// Må settes globalt — font i options på rotnivå når ikke akser, legend og kildelinje i Chart.js 4.4.1.
Chart.defaults.font.family = "'Open Sans', Arial, sans-serif";

// Tittel, undertittel, fotnoter og kildelinje. Tittelen bygges fra JSON-stat2-responsen.
const chartTitle = cleanContents(data.extension?.px?.contents);  // strip "<id>:" + trailing ","
const chartSubtitle = '{statistikkvariabel}, {utvalg}, {eventuell justering}, {periode}';
const footnotes = [];  // én linje per statustegn i figuren og per serie som mangler
const sourceLine = lang === 'en'
  ? `Source: Statistics Norway, table ${tableId}. Last updated: ${updated}.`
  : `Kilde: SSB, tabell ${tableId}. Sist oppdatert: ${updated}.`;

// Datasets med per-serie decimals og unit (se jsonstat-to-chart.md, steg 6)
const yAxisDecimals = datasets.reduce((m, d) => Math.max(m, d.decimals || 0), 0);

// Benevning fra dataene (category.unit[kode].base), aldri hardkodet: 'prosent' → 'Prosent'.
// Egne beregninger har verken base eller decimals: sett d.unit og d.decimals selv, ut fra hva
// tallet er (jsonstat-to-chart.md steg 6).
// Ulike enheter hører ikke på samme y-akse — da vises ingen benevning: lag ett diagram per enhet.
const units = [...new Set(datasets.map((d) => d.unit).filter(Boolean))];
if (units.length > 1) console.warn('Seriene har ulike enheter, lag ett diagram per enhet:', units);
const unit = units.length === 1 ? units[0].charAt(0).toUpperCase() + units[0].slice(1) : '';

// Benevning vannrett over y-aksen, i en egen layout-boks rett over plottet.
// Lav weight = nærmest plottområdet (legend har 1000, tittel 2000).
// Layout-boksen er et udokumentert grensesnitt, testet med Chart.js 4.4.1 —
// se reserven nederst, som tegner diagrammet uten benevning hvis boksen feiler.
const unitLabel = {
  id: 'unitLabel',
  beforeInit(chart, _args, opts) {
    Chart.layouts.addBox(chart, {
      position: 'top', weight: 0, fullSize: true,
      options: {},  // påkrevd: Chart.js leser options.stack fra hver layout-boks
      isHorizontal: () => true,
      update(maxWidth) { this.width = maxWidth; this.height = 24; },
      draw() {
        const { ctx } = chart;
        const y = chart.scales.y;
        if (!y || !opts.text) return;  // ingen y-akse (kake/ring) eller ingen benevning
        ctx.save();
        ctx.font = "14px 'Open Sans', Arial, sans-serif";
        ctx.fillStyle = opts.color || '#274247';
        ctx.textBaseline = 'bottom';
        ctx.fillText(opts.text, y.left, this.bottom - 6);
        ctx.restore();
      },
    });
  },
};

// Fotnoter og kilde nederst i canvas, så de følger med ved PNG-eksport. Brytes etter målt bredde.
const FOOTER_FONT = "11px 'Open Sans', Arial, sans-serif";
const FOOTER_LINE = 15;
function wrapText(ctx, text, font, maxWidth) {
  ctx.save();
  ctx.font = font;
  const lines = [];
  let line = '';
  for (const word of text.split(' ')) {
    const longer = line ? `${line} ${word}` : word;
    if (line && ctx.measureText(longer).width > maxWidth) { lines.push(line); line = word; } else line = longer;
  }
  ctx.restore();
  return [...lines, line];
}
const footerLines = (chart) =>
  [...footnotes, sourceLine].flatMap((text) => wrapText(chart.ctx, text, FOOTER_FONT, chart.width));
const footerText = {
  id: 'footerText',
  afterDatasetsDraw(chart) {
    const { ctx, height } = chart;
    const lines = footerLines(chart);
    ctx.save();
    ctx.font = FOOTER_FONT;
    ctx.fillStyle = '#274247';
    ctx.textAlign = 'left';
    ctx.textBaseline = 'bottom';
    lines.forEach((line, i) => ctx.fillText(line, 0, height - (lines.length - 1 - i) * FOOTER_LINE));
    ctx.restore();
  },
};

const config = {
  type: 'line',
  data: { labels, datasets },
  plugins: [unitLabel, footerText],
  options: {
    responsive: true,
    maintainAspectRatio: false,
    interaction: { mode: 'index', intersect: false },
    layout: { padding: ({ chart }) => ({ bottom: footerLines(chart).length * FOOTER_LINE + 8 }) },  // plass til footerText
    plugins: {
      title: {
        display: true, text: chartTitle, position: 'top', align: 'start',  // venstrestilt
        color: '#274247', font: { family: "'Open Sans', Arial, sans-serif", size: 20, weight: 'bold' },
      },
      subtitle: {
        display: true, text: chartSubtitle, position: 'top', align: 'start',
        color: '#274247', font: { size: 14 },
      },
      unitLabel: { text: unit },
      legend: { position: 'top', labels: { color: '#274247' } },
      tooltip: {
        // Hvit flate, tynn grå ramme, mørk tekst (som på ssb.no). Standard er hvit tekst — sett den.
        backgroundColor: '#FFFFFF', borderColor: '#899597', borderWidth: 1,
        titleColor: '#274247', bodyColor: '#274247',
        callbacks: {
          // ctx.dataset.decimals settes per serie i datasets-byggeren — IKKE hardkod
          label: (ctx) => `${ctx.dataset.label}: ${formatNumber(ctx.parsed.y, ctx.dataset.decimals ?? 0)}`,
        },
      },
    },
    scales: {
      // Heltrukket rutenett; loddrette støttelinjer i linjediagram (søylediagram: x.grid.display = false).
      x: { grid: { color: '#D9DFE0' }, border: { color: '#899597' }, ticks: { color: '#274247' } },
      y: {
        // Søyle- og arealdiagram: { beginAtZero: true } uten unntak.
        // Linjediagram: true som utgangspunkt; false er greit når endringen er budskapet
        // og startverdien står synlig på aksen (indekser: annoter basisåret).
        beginAtZero: false,
        grid: { color: (ctx) => (ctx.tick?.value === 0 ? '#899597' : '#D9DFE0') },  // nullinje
        border: { color: '#899597' },
        ticks: { color: '#274247', callback: (v) => formatNumber(v, yAxisDecimals) },
      },
    },
  },
};

// Reserve: feiler benevningsboksen (f.eks. i en annen Chart.js-versjon), skjer det inne i
// new Chart() og gir et tomt lerret. Tegn da diagrammet uten benevning i stedet.
// Fjern bare unitLabel — andre plugins (f.eks. direkte merking av seriene) skal bli.
let chart;
try {
  chart = new Chart(canvas, config);
} catch (err) {
  console.warn('Benevningen over y-aksen feilet; diagrammet tegnes uten:', err);
  Chart.getChart(canvas)?.destroy();
  chart = new Chart(canvas, { ...config, plugins: config.plugins.filter((p) => p !== unitLabel) });
}
```

**Status-koder som hull:** `spanGaps: false` på hver dataset slik at `null`-verdier (fra status-koder, se `jsonstat-to-chart.md`) faktisk vises som hull, ikke som rette linjer mellom kjente punkter. En status på et tall (f.eks. `*` = foreløpig) er et flagg, ikke et hull — se `jsonstat-to-chart.md` Steg 5.

**Embedded i en eksisterende app:** Hvis appen allerede har sin egen typografi (header, knapper), behold appens fonter i diagrammet i stedet for å overstyre med Open Sans. Kildelinjen og beginAtZero-reglene er fortsatt obligatoriske; fonter og farger er fleksible, men kontrastkravene gjelder også for appens farger. Dropp `Chart.defaults`-linjene (font og farge): de gjelder alle Chart.js-diagrammer på siden, også appens egne. Sett i stedet appens font og farge på hvert element — `plugins.title.font`, `plugins.subtitle.font`, `plugins.legend.labels.font`, `plugins.tooltip.titleFont`/`bodyFont`/`footerFont`, `scales.*.ticks.font`, fontstrengen i `unitLabel` og `FOOTER_FONT`. Uten `footerFont` tegner tooltipen fortsatt med Chart.js' standardfont.

### Widget: overskrift, undertittel og kilde i canvas

**Gjelder inline chat-widget.** All tekst har vertens farger og skrift. Tokenene leses gjennom lerretet: da er fargen ferdig regnet ut også når tokenet inneholder `light-dark()`. Lange tekster brytes over flere linjer, og brytes på nytt når bredden endres. Bakgrunnen males i lerretet, så teksten er leselig også når figuren lagres i mørk modus og limes inn i et hvitt dokument.

```html
<div style="position:relative;width:100%;height:460px"><canvas id="c"></canvas></div>
```

```js
// labels, datasets, unit, yAxisDecimals, sourceLine og formatNumber lages som i det frittstående eksemplet.
const canvas = document.getElementById('c');
const figure = {
  title: '{deklarativ overskrift}',
  subtitle: '{statistikkvariabel}, {utvalg}, {eventuell justering}, {periode}',
  // Én linje per statustegn i figuren og per serie som mangler, kilden sist. Ingen fotnoter: [sourceLine]
  footer: ['{tegn} = {forklaringen fra SSB}', '{serie} mangler: {årsak}', sourceLine],
};

// Vertens farge og skrift, ferdig regnet ut. Finnes ikke tokenet, arves vertens tekstfarge og skrift.
const hostStyle = (prop, token) => {
  canvas.style[prop] = `var(${token})`;
  return getComputedStyle(canvas)[prop];
};
const textPrimary = hostStyle('color', '--text-primary');
const textSecondary = hostStyle('color', '--text-secondary');
const fontSans = hostStyle('fontFamily', '--font-sans');
Chart.defaults.color = textSecondary;         // undertittel, aksetall og legend
Chart.defaults.font.family = fontSans;
Chart.defaults.borderColor = hostStyle('color', '--border, rgba(128, 128, 128, .25)');  // rutenett og akser

// Flaten bak figuren. Lerretet er gjennomsiktig, så uten den får et bilde lagret i mørk modus
// nesten hvit tekst uten bakgrunn. Nederst ligger en reserve etter tekstfargen: i en iframe kan alt være gjennomsiktig.
const probe = Object.assign(document.createElement('canvas'), { width: 1, height: 1 }).getContext('2d');
probe.fillStyle = textPrimary;
probe.fillRect(0, 0, 1, 1);
const [r, g, b] = probe.getImageData(0, 0, 1, 1).data;
const layers = [];
for (let el = canvas; el; el = el.parentElement) layers.unshift(getComputedStyle(el).backgroundColor);
layers.unshift(r + g + b > 382 ? '#262624' : '#FFFFFF');
const background = {
  id: 'background',
  beforeDraw({ ctx, width, height }) {
    ctx.save();
    for (const color of layers) { ctx.fillStyle = color; ctx.fillRect(0, 0, width, height); }
    ctx.restore();
  },
};

// Bryter teksten på ord etter målt bredde, så ingenting blir kuttet.
function wrapText(ctx, text, font, maxWidth) {
  ctx.save();
  ctx.font = font;
  const lines = [];
  let line = '';
  for (const word of text.split(' ')) {
    const longer = line ? `${line} ${word}` : word;
    if (line && ctx.measureText(longer).width > maxWidth) { lines.push(line); line = word; } else line = longer;
  }
  ctx.restore();
  return [...lines, line];
}
const PAD = 8, LINE = 16;                     // luft rundt figuren og linjehøyde i fotnotene, i px
const fit = (chart, text, font) => wrapText(chart.ctx, text, `${font} ${fontSans}`, chart.width - 2 * PAD);
const footerLines = (chart) => figure.footer.flatMap((text) => fit(chart, text, '12px'));

// Benevning vannrett over y-aksen, og fotnoter og kilde nederst.
const figureText = {
  id: 'figureText',
  afterDatasetsDraw(chart) {
    const { ctx, chartArea, scales, height } = chart;
    const lines = footerLines(chart);
    ctx.save();
    ctx.font = `12px ${fontSans}`;
    ctx.fillStyle = textSecondary;
    ctx.textAlign = 'left';
    ctx.textBaseline = 'bottom';
    if (scales.y) ctx.fillText(unit, scales.y.left, chartArea.top - 12);
    lines.forEach((line, i) => ctx.fillText(line, PAD, height - PAD - (lines.length - 1 - i) * LINE));
    ctx.restore();
  },
};

// Tekst i canvas er usynlig for skjermlesere.
canvas.setAttribute('role', 'img');
canvas.setAttribute('aria-label', [figure.title, figure.subtitle, ...figure.footer].join('. '));

new Chart(canvas, {
  type: 'line',
  data: { labels, datasets },                 // seriefargene er SSB-hex, også her
  plugins: [background, figureText],
  options: {
    responsive: true,
    maintainAspectRatio: false,
    layout: {                                 // plass til fotnotene og kilden
      padding: ({ chart }) => ({ top: PAD, left: PAD, right: PAD, bottom: footerLines(chart).length * LINE + 2 * PAD }),
    },
    plugins: {
      title: {
        display: true, position: 'top', align: 'start', color: textPrimary,
        font: { size: 18, weight: 600 }, padding: { top: 0, bottom: 4 },
        text: ({ chart }) => fit(chart, figure.title, '600 18px'),
      },
      subtitle: {
        display: true, position: 'top', align: 'start',
        font: { size: 13 }, padding: { bottom: 32 },  // plass til benevningen
        text: ({ chart }) => fit(chart, figure.subtitle, '13px'),
      },
      legend: { display: datasets.length > 1, position: 'right' },  // til høyre: over ville truffet benevningen
      tooltip: { callbacks: { label: (ctx) => `${ctx.dataset.label}: ${formatNumber(ctx.parsed.y, ctx.dataset.decimals ?? 0)}` } },
    },
    scales: {
      y: { beginAtZero: true, ticks: { callback: (v) => formatNumber(v, yAxisDecimals) } },
    },
  },
});
```

Tar overskriften eller fotnotene mange linjer, gjør beholderen høyere, så plottet ikke blir lavt. Søylediagram: `scales.x.grid.display = false`.

---

## PowerPoint (.pptx)

**Gjelder kun frittstående leveranse.**

**Slide-layout:**
- Tittel: 20pt Open Sans Bold, `#274247`, øverst til venstre. Undertittel: 14pt Open Sans, rett under
- Diagram fyller ~70% av slide-høyde
- Fotnoter og kilde: bottom-left, 10pt, `#274247`
- Bakgrunn: hvit (#FFFFFF)

**Diagrammer:**
- Solid fills — ingen gradienter i søyler
- Bruk SSB kategorisk palett i rekkefølge
- Fjern unødvendige rutenett og rammer
- Direkte merking fremfor legend der mulig

**Tekst:**
- Maksimalt 3 bullet points per slide
- Bruk tall fra diagrammet i teksten for å forsterke budskapet

---

## Excel (.xlsx)

**Gjelder kun frittstående leveranse.**

**Generelt:**
- Fjern default Excel rutenett og rammer
- Fryse øverste rad (header)

**Header-rad:**
- Bakgrunn: `#274247`
- Tekst: hvit (#FFFFFF), bold
- Font: Calibri 11pt (Excel-standard, nært Open Sans)

**Datarad:**
- Annenhver rad: `#ECFEED` bakgrunn
- Tekst: `#162327`
- Font: Calibri 11pt

**Tallformat:**
- Norsk standard: mellomrom som tusenskilletegn, komma som desimaltegn
- Format-streng: `#\u00A0##0` (non-breaking space)
- Prosent: `0,0 %`
- Indeks: `0,0`

**Betinget formatering:**
- Heatmaps: sekvensielt grønt (#ECFEED → #075745, se `color-system.md`)
- Positiv/negativ: `#00824D` med ▲ / `#A3136C` med ▼
- Databars: `#00824D`

**Kildeinfo:**
- Diagram i arket: overskrift og undertittel på hver sin linje i diagramtittelen, fotnoter og kilde i tittelen på x-aksen, så de følger med når diagrammet kopieres
- Tabell: plasser i rad under dataene, slått sammen, med fotnotene rett over
- Font: 9pt, vanlig skrift (ikke kursiv), `#274247`
- Tekst (følg `lang`-valget fra API-kallet):
  - Norsk: `Kilde: SSB, tabell {id}. Sist oppdatert: {dato}.`
  - English: `Source: Statistics Norway, table {id}. Last updated: {date}.`

---

## Python / Matplotlib

**Gjelder kun frittstående leveranse.** Matplotlib produserer bildefiler (PNG/PDF) med innbrent lys-modus-bakgrunn, og egner seg derfor ikke til inline widget-rendring.

**Tema:**
```python
apply_ssb_theme()  # Se color-system.md for implementasjon
```

**Fotnoter og kilde** (velg språk basert på `lang`-parameteren som ble brukt mot API-et):
```python
if lang == 'en':
    source_line = f'Source: Statistics Norway, table {table_id}. Last updated: {updated}.'
else:
    source_line = f'Kilde: SSB, tabell {table_id}. Sist oppdatert: {updated}.'
footer = [*footnotes, source_line]  # footnotes: én per statustegn og per serie som mangler, ellers []
fig.text(0.01, 0.01, '\n'.join(footer), fontsize=11, color='#274247')  # vanlig skrift, ikke kursiv
```

**Undertittel** mellom tittelen og benevningen (temaet gir tittelen `titlepad` til begge):
```python
ax.annotate(subtitle, (0, 1), xycoords='axes fraction', xytext=(0, 28), textcoords='offset points',
            ha='left', va='bottom', fontsize=14, color='#274247')
```

**Benevning** vannrett over y-aksen, ikke rotert:
```python
# Benevning fra dataene (category.unit[kode].base, se jsonstat-to-chart.md steg 6), aldri hardkodet.
# data = JSON-stat2-responsen, codes = ContentsCode-ene som er tegnet.
# Egne beregninger har verken base eller decimals: sett unit og decimals selv, ut fra hva tallet er,
# i stedet for linjene under.
metric = data['role']['metric'][0]
units = {data['dimension'][metric]['category']['unit'][c]['base'] for c in codes}
unit = next(iter(units)) if len(units) == 1 else ''  # ulike enheter: ett diagram per enhet
unit = unit[:1].upper() + unit[1:]                   # 'mill. kr' → 'Mill. kr', 'NOK million' uendret
ax.text(0, 1.02, unit, transform=ax.transAxes, ha='left', va='bottom',
        fontsize=14, color='#274247')
```

**Figur:**
- `figsize=(10, 6)` som standard
- `tight_layout(rect=(0, 0.01 + 0.035 * len(footer), 1, 1))` alltid — `rect` holder av plass nederst til fotnotene og kildelinjen, som `tight_layout()` ellers legger oppå aksetallene
- `dpi=150` for skjerm, `dpi=300` for print
- Sett `plt.rcParams['font.sans-serif']` for Open Sans med Arial som fallback, og `DejaVu Sans` sist — den følger med matplotlib, så det blir ingen fontadvarsler der verken Open Sans eller Arial er installert

**Akser:**
- Fjern topp- og høyre-spines: `ax.spines['top'].set_visible(False)`
- Rutenett: heltrukket `#D9DFE0`, linewidth 0.8 (stiplet er forbeholdt prognoser og brudd)
- Akselinjer og nullinje: `#899597`, linewidth 0.8 — `ax.axhline(0, color='#899597', linewidth=0.8)` når aksen krysser 0
- Tallene på aksen etter `lang`: `ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: format_number(v, decimals, lang)))` (`format_number` under «Tallformat», `FuncFormatter` fra `matplotlib.ticker`)

---

## Markdown-tabeller

**Gjelder begge rendringsmål — og er den eneste tillatte tabellformen i inline chat-widget.** Den stilsatte SSB-tabellen (SKILL.md → «Tabellformatering») gjelder kun frittstående leveranse; i widget-kontekst skrives tabellen som vanlig markdown i chat-svaret, ikke som HTML inne i widgeten.

**Formatering:**
- Høyrejuster tall-kolonner med `---:` i header-separator
- Bruk tusenskilletegn (mellomrom): `5 609 000`
- Desimaltall med komma: `3,2 %`
- Bruk forkortelser for store tall: `720 k`, `1,2 mill.`, `3,4 mrd.`

**Lange tabeller (>20 rader):**
- Vis topp 10 og bunn 10 med `...` mellom
- Inkluder total/gjennomsnitt som siste rad
- Eller: vis kun topp/bunn med note om fullstendige data

**Kilde** (velg språk basert på `lang`-parameteren som ble brukt mot API-et):
```markdown
*Kilde: SSB, tabell 07459. Sist oppdatert: 2026-02-25.*
*Source: Statistics Norway, table 07459. Last updated: 2026-02-25.*
```

**Eksempel:**
```markdown
| Fylke | Innbyggere | Endring |
|---|---:|---:|
| Oslo | 728 714 | +1,3 % |
| Viken | 1 278 432 | +0,8 % |
| ... | | |
| **Norge** | **5 609 000** | **+0,7 %** |

*Kilde: SSB, tabell 07459. Sist oppdatert: 2026-02-25.*
```
