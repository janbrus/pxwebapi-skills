---
name: ssb-pxwebapi-v2
description: >
  Norsk offisiell statistikk fra SSB via PxWebApi v2. Bruk ALLTID når noen spør om
  norske tall, statistikk, befolkning, KPI, inflasjon, arbeidsledighet, lønn, priser,
  BNP, økonomi, handel, eksport, import, utdanning, helse, bolig, kostra, kommune- eller
  fylkesdata, eller nevner SSB, Statistisk sentralbyrå eller Statistikkbanken.
  Trigger på "finn tall om", "hvor mange bor i", "KPI siste år", "befolkningsvekst",
  "prisindeks", "boligpriser" og lignende. Also trigger on "Norwegian statistics",
  "population of Norway", "Statistics Norway", "SSB data", "Norway GDP",
  "inflation in Norway", "housing prices Norway" or similar. Bruk denne fremfor
  websøk når svaret finnes i norsk offentlig statistikk, og last den før du bruker
  MCP-verktøy som henter SSB-data (f.eks. pxweb-mcp): reglene for tabellvalg,
  koder, tall og kildehenvisning gjelder uansett verktøy. Dekker kodelister,
  lagrede spørringer og outputformater (json-stat2, csv, xlsx).
license: MIT. LICENSE has complete terms
metadata:
  version: "1.7.1"
  source: https://github.com/janbrus/pxwebapi-skills/tree/main/ssb-pxwebapi-v2-skill
---

# SSB PxWebApi v2 — Komplett guide

Denne skillen guider deg gjennom riktig bruk av SSBs PxWebApi v2 for å søke, utforske og hente norsk offentlig statistikk. API-ets base-URL er:

```
https://data.ssb.no/api/pxwebapi/v2
```

**Skillen vedlikeholdes her:** https://github.com/janbrus/pxwebapi-skills/tree/main/ssb-pxwebapi-v2-skill

Sjekk repoet for nyere versjon, referansefiler og endringslogg. Denne kopien er v1.7.1.

## Dataintegritet — grunnregelen

SSB er Norges offisielle statistikkprodusent. Tilliten til tallene er selve produktet. Denne regelen går foran alt annet i skillen:

**Oppgi aldri et tall du ikke har hentet fra API-et i denne samtalen.**

- **Ingen tall fra hukommelsen.** Har du ikke kjørt spørringen, har du ikke tallet. Dette gjelder også tall du er sikker på — folketall, KPI-nivåer, ledighetsrater endrer seg.
- **Ingen tall fra andre kilder i samme svar.** Ikke Norges Bank, Eurostat, OECD, websøk eller nyhetsartikler. Henvis videre i stedet.
- **Feiler API-et, si det.** Ikke anslå, ikke rund av fra minnet, ikke «omtrent». Se «Fallback».
- **Ingen interpolering eller egen framskriving.** Mangler en periode i uttrekket, mangler den i svaret.
- **Merk egne beregninger.** Vekst i prosent, andeler, summer og indeksomregninger er dine, ikke SSBs. Vis hvilke hentede tall de bygger på. Per innbygger-tall du regner ut selv: del størrelser som måles over en periode (BNP, inntekt, konsum) på middelfolkemengden (03037), og størrelser som måles på et tidspunkt på folketallet samme dato (07459). Si hvilken nevner du brukte — SSBs tabeller oppgir den ikke alltid. Finnes tallet ferdig per innbygger hos SSB, bruk det.
- **Behold API-ets presisjon.** Bruk desimalene fra `category.unit.decimals`. Ikke legg til presisjon som ikke finnes, og ikke rund bort presisjon som betyr noe.
- **Verifiser variabelkoder mot metadata.** Variabelkoder (`ContentsCode`, verdikoder) skal bekreftes med metadata før bruk — ikke gjettes fra hukommelsen.
- **Sjekk `discontinued` og `lastPeriod`** på søketreffet eller `GET /tables/{id}`. `discontinued` står bare der, og bare når tabellen er avsluttet (`true`) — mangler feltet, er tabellen aktiv. Avsluttede og fjernede tabeller (404): se `references/troubleshooting.md`.
- **Vis `status`.** Manglende, foreløpige og konfidensielle verdier skal fram i tabellen, ikke skjules. Se `references/troubleshooting.md`.
- **Vis obligatoriske noter.** Er `extension.noteMandatory` satt, skal noten vises ordrett og følge tallet
- **Flagg foreløpige tall.** Nasjonalregnskap, KOSTRA (ureviderte tall fra 15. mars, reviderte fra 15. juni, uten `status`-flagg — se `references/kostra.md`) og flere andre serier revideres. Si fra når tallene kan endre seg.

Finner du ikke tallet i Statistikkbanken, er riktig svar at det ikke ble funnet — med forslag til søkeord eller alternativ kilde. Et ærlig «vet ikke» er langt bedre enn et plausibelt tall som ikke stemmer. Feil tall med SSB-kildehenvisning skader tilliten til SSB, ikke bare til svaret.

---

## Ruting til andre skills / verktøy

Alle henvisninger er **ruting, aldri datablanding** — svaret i denne skillen kommenterer kun tall hentet fra SSBs API.

- **v1-API-et.** SSB kjører fortsatt v1 parallelt på `https://data.ssb.no/api/v0/{no|en}/table`. Det dukker opp fordi brukere kommer med gamle POST-bodyer i v1-form (`{"query": […], "response": {…}}`) fra skript og Power BI. Oversett dem ikke ad hoc — rut til `generic-pxweb-v1-skill` hvis den er tilgjengelig i miljøet.
- **Sentralbankdata** — styringsrente, valutakurser, NOWA, statsgjeld: `norges-bank-api` (se Steg 1).
- **Historisk statistikk** fra før Statistikkbanken-perioden: `ssb-histstat` (se Fallback).
- **Visualisering** av et hentet uttrekk: `ssb-chart` (se Steg 5).

---

## API-oversikt

PxWebApi v2 har disse endepunktene:

| Endepunkt                       | Metode     | Formål                                                                    |
| ------------------------------- | ---------- | ------------------------------------------------------------------------- |
| `/tables`                       | GET        | Søk etter tabell når du ikke vet tabell-ID-en                             |
| `/tables/{id}`                  | GET        | Info om én tabell: `firstPeriod`/`lastPeriod`, `timeUnit`, `discontinued` |
| `/tables/{id}/metadata`         | GET        | Variabler, koder og kodelister — obligatorisk før datauttrekk             |
| `/tables/{id}/defaultselection` | GET        | Tabellens forhåndsvalgte seleksjon — utgangspunkt for store tabeller      |
| `/tables/{id}/data`             | GET / POST | Hent data. POST for komplekse spørringer, GET for delbare URL-er          |
| `/codelists/{id}`               | GET        | Slå opp en kodeliste isolert                                              |
| `/savedqueries…`                | POST / GET | Lagrede spørringer, se `references/saved-queries.md`                      |
| `/config`                       | GET        | `maxDataCells`, formater og språk (rate limit står i responsheaderne)     |

SSB-spesifikk driftsinfo — publiseringstider, rate limit-headere, kall fra nettleseren, lisens og RSS-feeds for publiseringskalender og nyoppdaterte tabeller: se `references/api-details.md`.

---

## Verktøyvalg / Tool selection

API-et kan nås via to kanaler:

- **MCP-verktøy fra `pxweb-mcp`** (npm: `@jarib/pxweb-mcp`) — bruk disse når de er tilkoblet *og dekker behovet*. Se `references/mcp-tools.md` for verktøytabell og begrensninger.
- **Direkte HTTP** (curl via Bash eller tilsvarende) — bruk URL-strukturen under «Arbeidsflyt». POST-spørringer krever et verktøy med request-body-støtte. Med curl: bruk `-g` (`--globoff`), ellers stopper curl lokalt på hakeparentesene i `valueCodes[Var]` med «bad range in URL». Prosentkod æ, ø og å (`l%C3%B8nn`), eller bruk `curl -G --data-urlencode "query=…"`. Rå UTF-8 gir 400.

**Andre MCP-servere mot SSB:** Flere bruker v0-API-et og tar v1-spørringer, ikke v2-syntaksen i denne skillen. v2 vinner alltid: bruk pxweb-mcp eller HTTP mot v2 når en av dem er tilgjengelig, og et v0-verktøy bare når ingen v2-kanal finnes. v1-syntaksen står i `generic-pxweb-v1-skill`.

---

## Språk / Language

SSBs API støtter norsk (`lang=no`, standard) og engelsk (`lang=en`) på alle endepunkter. Alle tabelltitler, variabelnavn og verditekster finnes på begge språk.

**Språkvalg:**

- Hvis brukeren skriver på **norsk**: svar på norsk og bruk `lang=no` i API-kall
- Hvis brukeren skriver på **engelsk**: svar på engelsk og bruk `lang=en` i API-kall
- Tallformat tilpasses brukerens språk: norsk bruker mellomrom som tusenskilletegn og komma som desimalskille (1 234,5); engelsk bruker komma og punktum (1,234.5)
- NB: API-et returnerer alltid desimal punktum uavhengig av språk — formater om ved presentasjon
- Kildehenvisning på norsk: "Kilde: SSB, tabell {id}. Sist oppdatert: {YYYY-MM-DD}." / på engelsk: "Source: Statistics Norway, table {id}. Last updated: {YYYY-MM-DD}." Datoen er datodelen av `updated` i data-responsen, samme form som i `ssb-chart`

---

## Arbeidsflyt / Workflow

Følg disse stegene i rekkefølge. Hopp aldri over metadata-steget.

### Steg 1: Forstå behovet

Avklar før du kaller noe:

- **Fenomen** — Hva måles? (befolkning, priser, sysselsetting, handel, utdanning, helse)
- **Geografi** — Hele Norge, fylke, kommune, bydel, delområde eller grunnkrets? Nivåene under kommune har egne kodeformer og få tabeller — se «Regionale nivåer under kommune» i `references/codelists-and-filters.md`
- **Tidsperiode** — Siste år, siste 10 år, bestemt intervall?
- **Nedbrytning** — Kjønn, alder, næring, utdanningsnivå?

Hvis brukeren er vag, still **ett** oppfølgingsspørsmål — ikke flere.

Gjelder spørsmålet styringsrente, valutakurser, NOWA, statsgjeld/statsobligasjoner eller annen sentralbankdata: bruk `norges-bank-api`-skillen hvis den er tilgjengelig i miljøet. Norges Bank er primærkilden. Statistikkbanken har foliorenten (styringsrenten) og NIBOR bare som månedsserie i 10701, som kommer senere enn Norges Banks egne tall.

Gjelder spørsmålet kommunenes eller fylkeskommunenes tjenester og økonomi — barnehagedekning, pleie og omsorg — er svaret som regel en KOSTRA-tabell. De bruker egne variabel-ID-er (`KOKkommuneregion0000`, ikke `Region`), spesialkoder for landet og KOSTRA-gruppene, estimerte landstall, har ureviderte tall fra mars og reviderte fra juni. Les `references/kostra.md` før du søker.

### Steg 2: Søk etter tabell

Har brukeren oppgitt tabellnummer eller lenke til tabellen i Statistikkbanken, hopp over søket: hent `GET /tables/{id}` (`lastPeriod`, `timeUnit`, `discontinued`) og gå til Steg 3.

Bruk `GET /tables` med `query`-parameter.

**Søkeparametre:**

| Parameter             | Type   | Beskrivelse                                  |
| --------------------- | ------ | -------------------------------------------- |
| `query`               | string | Fritekst-søkeord                             |
| `pastDays`            | int    | Begrens til tabeller oppdatert siste N dager |
| `includeDiscontinued` | bool   | Inkluder avsluttede serier (default: false)  |
| `pageNumber`          | int    | Sidenummer for paginering                    |
| `pageSize`            | int    | Antall treff per side (standard 20)          |

**Tips for gode søk:**

- Søk med SSBs fagtermer, ikke hverdagsord: `konsumprisindeks`, ikke `inflasjon` (0 treff), og `brukte boliger`, ikke `boligpriser`. Indeksen følger `lang`: med `lang=en` søker du `consumer price index`. Noen tabeller er på nynorsk, uten at det er merket: søk også med nynorskformen (`hushald`, ikke bare `husholdninger`)
- Søket er case-insensitivt og leter i tabelltitler, variabler og variabelverdier, ikke i emnenavnene i `paths` (`forbruksundersøkelse*` gir 0 treff)
- Bruk `pageSize=50`: de fleste søk har færre treff, så hele lista kommer i ett kall, mens standard 20 kutter brede søk. Sjekk `page.totalElements` før du konkluderer at tabellen ikke finnes. Har søket hundrevis av treff, snevre det inn i stedet for å bla
- Trunkering med `*` (f.eks. `anlegg*`) og feltbegrensning med `title:` er ofte nok
- Suffiks i tittelen viser laveste regionale nivå: (F) fylke, (K) kommune, (B) bydel, (G) grunnkrets. Søk på ordet (`grunnkrets`, `bydel`) — `title:"(G)"` treffer også G = grunnbeløp
- Næringstabeller er på SN2007 eller SN2025 under overgangen (2026–2029); de fleste SN2007-tabeller avsluttes når SN2025-tabellen kommer. Tittelen sier hvilken. Søk på `SN2025` eller `SN2007` for å skille dem — se `references/codelists-and-filters.md`
- KOSTRA-tabeller kjennes igjen på stien `os > os01 > kostrahoved` i `paths`, ikke på søkeord (`kostrahoved` gir 0 treff, og «kostra» finner ikke bydelstabellene). Søk `kostra` pluss fagterm — se `references/kostra.md`
- For fuzzy søk, nærhetssøk, boolske operatorer og dato-syntaks: se `references/search-syntax.md`

Presenter de 3–5 mest relevante treffene med tabell-ID, tittel, siste periode, tidsfrekvens og `discontinued`-status. Anbefal den mest passende. Er ett treff åpenbart riktig, si hvilken tabell du valgte og hvorfor, og gå videre.

Respons-strukturen for hvert treff inkluderer: `id`, `label`, `description`, `updated`, `firstPeriod`, `lastPeriod`, `timeUnit` (Annual/Quarterly/Monthly/Weekly), `variableNames`, `discontinued` (bare når `true`), `subjectCode`, og `paths` (emneplassering i SSBs hierarki — en liste av stier, hver med noder). Tredje node i stien (`paths[i][2].id`) er statistikkens kortnavn, brukt i `ssb.no/<kortnavn>` og i RSS-feedene. Har stiene ulike kortnavn, er tabellen krysslistet og `paths[0]` ofte feil — da avgjør `extension.metaid` i metadata. Se `references/klass-vardok.md`.

Se `references/common-tables.md` for en kurert liste over mye brukte tabeller.

Når brukeren nevner en kommune du ikke kjenner koden til, eller du trenger fylkes-/kommune-aggregeringer (`agg_KommFylker`, `agg_KommSummer` med `F-`/`K-`-prefiks): se `references/codelists-and-filters.md`.

### Steg 3: Utforsk metadata

Bruk `GET /tables/{id}/metadata` for å forstå tabellens struktur.

Metadata returneres i json-stat2-format (Dataset-schema). Full formatreferanse, med detaljer per statistikkvariabel (`measuringType`, `priceType`, `adjustment`, `basePeriod`), `aggregallowed` og statuskoder, står i `references/json-stat2.md`. Fokuser på:

- **`id`-array** — Variabelnavnene (f.eks. `["Region", "Kjonn", "Alder", "ContentsCode", "Tid"]`); `size`-arrayet gir antall verdier per variabel
- **`dimension`-objekt** — Per variabel: koder (`category.index`), lesbare navn (`category.label`), enhet og desimaler (`category.unit`, på ContentsCode), noter per verdi (`category.note`), samt `extension` med `elimination` og `codelists` (tilgjengelige kodelister)
- **`role`-objekt** — **Start analysen her:** `role.metric` viser hva som måles (antall, prosent, NOK, indeks) — hos SSB har variabelen ID-en `ContentsCode` på begge språk, med navnet "statistikkvariabel" på norsk og "contents" på engelsk; sjekk `category.unit` for enhet og desimaler. `role.time` er tidsdimensjonen, `role.geo` er geografi — **hvis `role.geo` mangler, anta at dataene gjelder hele Norge**, ikke spør brukeren. Øvrige variabler i `id` er nedbrytningsdimensjoner (kjønn, alder, næring osv.)
- **`note`-array + `extension.noteMandatory` (rot)** — tabellnoter, og hvilke av dem som **skal vises**; `noteMandatory` er nøklet på note-indeks. Se Dataintegritet og `references/json-stat2.md`
- **`extension`-objekt (rot)** — `contact`, `noteMandatory` og PX-metadata under `extension.px` (bl.a. `contents`, den korte tabelltittelen du bygger tittel fra i Steg 5)
- **`link`-objekter (rot og per variabel)** — `link.describedby` gir URN-er til Klass og VarDok; `link.related` gir ferdige menneskelesbare lenker til statistikksiden, «Om statistikken» og definisjonssidene. Se `references/klass-vardok.md`

**Viktige regler om metadata:**

- Les `elimination` **kun fra metadata** — i en data-respons betyr feltet noe annet og villeder deg. Utelater du en eliminerbar variabel, forsvinner den helt fra responsen (ut av `id` og `dimension`, ikke som en «total»-rad); noter det selv. Detaljer og verifisering: `references/json-stat2.md`
- Variabler med `elimination: false` må være med i query — ellers svarer API-et 400 (se Steg 4). Tid og ContentsCode er alltid ikke-eliminerbare.

**Kodelister og filtrering:**

Se `references/codelists-and-filters.md` for komplett referanse over kodelister (aggregeringer `agg_` og verdimengder `vs_`), filteruttrykk (`top()`, `from()`, `range()`, wildcards), og tidsformater.

Kort oppsummert: Bruk `codelist`-parameter i metadata-oppslag eller data-query for å aktivere en kodeliste, eller slå opp en kodeliste separat med `GET /codelists/{id}`.

**Defaultselection:**

Bruk `GET /tables/{id}/defaultselection` for å hente tabellens forhåndsvalgte seleksjon. Nyttig som utgangspunkt — spesielt for store tabeller der du ikke vet hvilke verdier du bør velge. Høyst to dimensjoner får flere enn én verdi. Angi selv dem du trenger utbrettet.

### Steg 4: Bygg og kjør query

PxWebApi v2 støtter **både GET og POST** for datahenting.

#### POST (anbefalt for komplekse spørringer)

```
POST /tables/{id}/data?outputFormat=json-stat2
Content-Type: application/json

{
  "selection": [
    {
      "variableCode": "Region",
      "valueCodes": ["0301"],
      "codelist": null
    },
    {
      "variableCode": "ContentsCode",
      "valueCodes": ["Personer1"]
    },
    {
      "variableCode": "Tid",
      "valueCodes": ["top(5)"]
    }
  ]
}
```

Variabler med `elimination: true` kan utelates fra `selection`-arrayet.

#### GET (enklere spørringer, delbare URL-er)

```
GET /tables/{id}/data?valueCodes[Region]=F-03&codelist[Region]=agg_KommFylker&valueCodes[ContentsCode]=Personer1&valueCodes[Tid]=top(5)&outputFormat=json-stat2
```

GET-varianten er ideell for å lage URL-er som kan deles direkte. En GET helt uten seleksjonsparametre er ikke en feil: da returnerer API-et data for tabellens defaultselection (07459 gir f.eks. 360 celler — ikke hele tabellen). Men angir du filtre, må alle variabler med `elimination: false` (typisk `Tid` og `ContentsCode`) inkluderes — ellers returnerer API-et HTTP 400 "Missing selection for mandantory variable" (sic).

#### Outputformater

Standard er `json-stat2`. Øvrige formater: `csv`, `xlsx`, `html`, `px`, `json-px` og `parquet`. Sjekk `dataFormats` i `GET /config` for gjeldende liste.

For dette, `outputFormatParams` som `UseCodesAndTexts` og `IncludeTitle`, CSV-separatorer og `heading`/`stub`-pivotering: se `references/output-formats.md`.

#### Filteruttrykk i valueCodes

Viktigste mønstre: `top(N)` = siste N verdier, `from(verdi)` = fra og med, `range(fra,til)` = intervall, `*` = alle verdier. Wildcards `*` og `?` kan brukes for mønstermatching (f.eks. `46*` = alle kommuner i Vestland). Uttrykk kan kombineres med enkeltkoder (`["2015", "top(2)"]`). **I GET må uttrykk som inneholder komma stå i hakeparenteser** — `valueCodes[Tid]=[range(2020,2022)]`, `[top(3,2)]` — ellers deles de på kommaet og gir 400 «Illegal selection expression»; POST trenger ikke dette. **For tid: foretrekk `top()` eller `from()` framfor `range()` og enkeltverdier** — relative filtre fanger nye perioder automatisk, så delbare URL-er og lagrede spørringer holder seg oppdaterte. Se `references/codelists-and-filters.md` for komplett syntaks.

**Viktige begrensninger:**

- API-et har en øvre grense for antall celler per spørring. Sjekk `/config` for `maxDataCells` (typisk 800 000, men kan endre seg).

### Steg 5: Presenter resultatene

Les `assets/svarmal.no.md` (engelsk: `assets/svarmal.en.md`) før du skriver et svar med tall.

- Bygg tittel fra `extension.px.contents` (kort tabelltittel) og utvid med valgte variabler og tidsperiode fra uttrekket — f.eks. "Befolkning i Oslo, 2020–2025" basert på `contents: "07459: Befolkning,"` + valgt region og tidsfilter
- Inkluder **alltid** kildehenvisning med **samtlige tabell-ID-er** som er brukt — er flere tabeller kombinert, list opp alle, ikke utelat noen. Henvisnings- og tallformat: se «Språk»
- Forklar hva tallene betyr i kontekst — på brukerens språk. Kommenter **kun** tallene som er hentet i uttrekket; trenger brukeren tall fra andre kilder, henvis videre i stedet (se «Ruting»). Har tabellen standardfeil eller feilmargin som statistikkvariabel, hent den med og se på den før du kaller en forskjell reell
- Oppgi enheten fra `category.unit`, og for indekser basisperioden (`basePeriod`, f.eks. 2025=100)
- **Skill hentede tall fra egne beregninger.** Kildehenvisningen dekker tallene fra API-et. Regner du ut vekst, andeler eller differanser, marker det — f.eks. «Endring i prosent er beregnet fra indeksverdiene over». Står `extension.px.aggregallowed` som `false`, har SSB merket tallene som ikke summerbare: si fra hvis du likevel summerer dem eller tar gjennomsnitt
- **Gjør uttrekket etterprøvbart.** Vis GET-URL-en, også når verktøyet ikke gir deg en. Bruk POST-body bare når URL-en blir for lang. **Oppgi eksplisitt hvilke koder et vagt begrep ble til (f.eks. «mat»), hvilke dimensjoner du utelot og hvilken kodeliste du brukte** — responsen registrerer ingen av delene, og `agg_KommFylker` og `agg_KommSummer` gir tall som ser like ut og ikke er det
- **Vis `status`-merkede verdier som de er.** Bruk SSBs standardtegn i tabellen og forklar dem i en fotnote, med tekstene i `assets/standardtegn.json` — ikke erstatt dem med tall, nuller eller tomme celler. Har cellen et tall (f.eks. `*` = foreløpig tall), vis tallet *med* tegnet
- **Vurder serier med mange 0.** Tall som skal revideres, står som 0 uten `status` fra kl. 05.00. Si fra, med tips om å hente på nytt etter kl. 08.00
- Tilby diagram med `ssb-chart` hvis den er tilgjengelig i miljøet, og nedlasting i annet format: `xlsx` når dataene skal i Excel, med `Tid` og variablene med mange verdier i `stub` (f.eks. `stub=Region,Tid`, høyst 16 kolonner), `csv` til skript (se `references/output-formats.md`)
- Ber brukeren om Python-kode, start fra `assets/code/hent_uttrekk.py` (requests og pandas). Fyll inn tabell-ID, verdikoder og kodelister fra metadata, og behold det malen tar med: `status`, notene, kildehenvisningen og kallvinduet

#### Standardtegn

Tegnet står i status for cellen. Bruk fotnoteteksten på svarspråket.

| Tegn | Fotnote (no) | Fotnote (en) | Vis i cellen |
| ---- | ------------ | ------------ | ------------ |
| `.` | Ikke mulig å oppgi tall | Category not applicable | Tegnet |
| `..` | Tallgrunnlag mangler | Data not available | Tegnet |
| `:` | Vises ikke av hensyn til konfidensialitet | Confidential | Tegnet |

### Steg 6: Lagrede spørringer (valgfritt)

Til automatisering (Power Query, skript) anbefaler SSB en vanlig API-spørring med `top()`/`from()` framfor en lagret spørring: URL-en kan endres senere og er ikke bundet til en ID. Gi derfor GET-URL-en fra Steg 5 som førstevalg.

Ber brukeren om en lagret spørring, eller kommer med en gammel sq-lenke: se `references/saved-queries.md`.

---

## Fallgruver — gjør aldri

Integritetsreglene øverst gjelder alltid — i tillegg:

- Hent data uten filtre og anta at du får hele tabellen — API-et returnerer defaultselection-uttrekket, og du kontrollerer ikke hva det inneholder; angi alltid eksplisitt seleksjon
- Anta at kommunekoder er stabile over tid (sammenslåinger i 2020, nye koder ved fylkesdelingen i 2024!)
- Bland koder fra forskjellige kodelister
- Bland næringskoder fra SN2007 og SN2025 — samme kode er ikke samme næring: bokstavene er forskjøvet (K, L, …), og femsifrede koder kan være gjenbrukt; les variabel-ID-en (`NACE2007`/`NACE2025`) fra metadata
- Anta at regionvariabelen heter `Region` eller at landet er `0` — i KOSTRA-tabellene heter den `KOKkommuneregion0000`/`KOKfylkesregion0000`/`KOKbydelsregion0000`, landet er `EAK`, alle dimensjoner er obligatoriske, og nøkkeltall summeres aldri (`aggregallowed: false`)

---

## Eksempler

### "Hvor mange bor i Oslo?"

```
1. Tabell-ID fra references/common-tables.md: 07459 (søket finner den ikke på første side)
2. GET /tables/07459/metadata
3. POST /tables/07459/data
   { "selection": [
       { "variableCode": "Region", "valueCodes": ["0301"] },
       { "variableCode": "ContentsCode", "valueCodes": ["Personer1"] },
       { "variableCode": "Tid", "valueCodes": ["top(1)"] }
   ]}
→ "Per 1. januar {år} hadde Oslo {N} innbyggere." Kilde: SSB, tabell 07459. Sist oppdatert: {YYYY-MM-DD}.
```

### "KPI siste år, månedlig"

```
1. GET /tables?query=konsumprisindeks
2. GET /tables/14700/metadata
   → Sjekk ContentsCode: "KpiIndMnd" (indeks 2025=100), "Tolvmanedersendring" (12-mnd endring, prosent), "Manedsendring" (månedsendring, prosent), "KpiVektMnd" (vekter)
3. POST /tables/14700/data
   { "selection": [
       { "variableCode": "VareTjenesteGrp", "valueCodes": ["00"] },
       { "variableCode": "ContentsCode", "valueCodes": ["KpiIndMnd"] },
       { "variableCode": "Tid", "valueCodes": ["top(13)"] }
   ]}
→ Tabell med månedlig KPI i alt (2025=100), med kilde. top(13) er 12 måneder pluss samme måned året før, så årsendringen kommer med. NB: Både 03013 og 03014 er avsluttet — bruk 14700 (månedlig) eller 14701 (årsgjennomsnitt). Kontrakter som viser til KPI og andre indekser, bruker vanligvis tolvmånedersendring, f.eks. desember–desember i 14700.
```

### "Sammenlign befolkning i alle fylker"

```
1. GET /tables/07459/metadata?codelist[Region]=agg_KommFylker
   → Region-variabelen viser nå fylkeskoder med F-prefiks (F-03, F-11, F-46 osv.)
2. POST /tables/07459/data
   { "selection": [
       { "variableCode": "Region", "codelist": "agg_KommFylker",
         "valueCodes": ["*"] },
       { "variableCode": "ContentsCode", "valueCodes": ["Personer1"] },
       { "variableCode": "Tid", "valueCodes": ["top(1)"] }
   ]}
→ Folketall per fylke: 15 fylker pluss Svalbard, Jan Mayen og «Kontinentalsokkelen og uoppgitt» (`F-21`–`F-23`, 0 i 07459). Ta dem ut før rangering eller diagram.
```

### "Lag en delbar URL for Oslos befolkning siste 10 år"

Tidsserier med kommunedata bør bruke kodeliste `agg_KommSummer` for å håndtere kommunesammenslåinger og gi konsistente tall over tid. `agg_KommSummer` krever `K-`-prefiks på koden; **det er kodelisten som aggregerer**.

```
https://data.ssb.no/api/pxwebapi/v2/tables/07459/data?valueCodes[Region]=K-0301&codelist[Region]=agg_KommSummer&valueCodes[ContentsCode]=Personer1&valueCodes[Tid]=top(10)&outputFormat=json-stat2
```

---

## Fallback

Feilkoder og vanlige problemer (400/403/404/429/500/503, cellegrense, tomme søkeresultater, NULL-verdier): se `references/troubleshooting.md`.

Hvis API-et ikke er tilgjengelig:

1. **Si tydelig fra at data ikke kunne hentes.** Fyll aldri tomrommet med tall fra hukommelsen — uten API-tilgang leverer du veiledning, ikke statistikk
2. Henvis til SSBs Statistikkbank: https://www.ssb.no/statbank, eller rett til tabellen når ID-en er kjent: `https://www.ssb.no/statbank/table/{id}`. Der kan brukeren bygge uttrekket grafisk og trykke «Lagre» for ferdig GET-URL og POST-body — men «Lagre» rammer opp valgte perioder som faste verdier. Skriv dem om til `top()`/`from()` før deling, men bare når periodene er de nyeste i tabellen, uten hull (se «Relativ eller fast periode» i `references/codelists-and-filters.md`)
3. Foreslå relevante søkeord basert på spørsmålet
4. Gi veiledning for manuelt oppslag (tabellnummer, variabler å se etter)

Trenger brukeren tall fra før Statistikkbanken-perioden (eldre folketellinger, NOS-publikasjoner, tidsserier fra 1800-tallet): bruk `ssb-histstat`-skillen hvis den er tilgjengelig i miljøet.
