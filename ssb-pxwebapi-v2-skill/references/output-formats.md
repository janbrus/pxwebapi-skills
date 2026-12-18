# Outputformater

Standard er `json-stat2`. Velg annet format med `outputFormat`-parameter på `/tables/{id}/data` (og `/savedqueries/{id}/data`).

**Innhold**

1. Formatene: oversikt, `dataFormats` i `/config`
2. xlsx: anbefalt til Excel
3. CSV: tegnsett og desimaler
4. `outputFormatParams`: koder og tekster, tittel, skilletegn
5. `heading` og `stub`: pivotering, langformat, `placement` i POST
6. Excel via Power Query: oppdaterbar tilkobling
7. Parquet (beta): kolonner, `_symbol`-kolonnene, åpne feil

---

## Formatene

| Format     | `outputFormat`-verdi | Bruk                                 |
| ---------- | -------------------- | ------------------------------------ |
| json-stat2 | `json-stat2`         | Standard, maskinlesbar, rik metadata |
| CSV        | `csv`                | Enkelt tabulært format               |
| Excel      | `xlsx`               | Anbefalt når dataene skal i Excel    |
| HTML       | `html`               | Tabell for visning                   |
| PX         | `px`                 | Tradisjonelt PX-format               |
| JSON-PX    | `json-px`            | JSON-variant av PX                   |
| Parquet    | `parquet`            | Kolonneformat for dataanalyse (pandas, DuckDB). Beta, se «Parquet» |

Sjekk `dataFormats` i `GET /config` for gjeldende formatliste.

## xlsx: anbefalt til Excel

Skal dataene åpnes i Excel, bruk `xlsx`, ikke csv. Tallene er numeriske celler med tallformat (`0.0` for én desimal), så Excel viser desimaltegnet etter sin egen språkinnstilling. Tallene og tallformatet er like for `lang=no` og `lang=en`; bare tekstene skifter språk. Det er ingen tegnsettproblemer. `..` og andre tegn står som tekst i cellen, og tegnforklaringen, tabellnotene, måleenheten, kilden og «Sist endret» følger med under tabellen. Uten parametre gir xlsx tekster; `UseCodes` gir koder.

**Legg alltid `Tid` i `stub`, sammen med variablene med mange valgte verdier**, f.eks. `stub=Region,Tid`, så tabellhodet får høyst 16 kolonner. Antall kolonner er produktet av antall valgte verdier i variablene som ikke står i `stub`. Her har bare `Tid` flere verdier:

```
https://data.ssb.no/api/pxwebapi/v2/tables/13760/data?valueCodes[Justering]=3MGG&valueCodes[ContentsCode]=ArbledProsArbstyrk&valueCodes[Tid]=top(12)&stub=Tid&outputFormat=xlsx
```

xlsx svarer 500 med tom body i to tilfeller:
- **Ingen valgt variabel i forspalten.** Det skjer når tabellens `extension.px.stub` er tom, og når alle forspaltevariablene er utelatt, som for landstall fra 07459 med bare `ContentsCode` og `Tid`.
- **Over 16 384 kolonner**, som er Excels grense. Det skjer f.eks. med alle regioner, kjønn og aldre fra 07459 og bare `stub=Tid`.

## CSV: tegnsett og desimaler

CSV leveres som `text/csv; charset=iso-8859-1` (Latin-1), ikke UTF-8 — også fra `/savedqueries/{id}/data` (verifisert 2026-09-09). I Python: `pd.read_csv(url, sep=";", encoding="latin-1")`, eller bruk `requests`-responsens `.text`, som leser tegnsettet fra headeren. Desimalskilletegn i csv er alltid punktum, uansett `lang`.

## `outputFormatParams`

Gjelder kun `csv`, `html` og `xlsx`. Mot `json-stat2` gir enhver `outputFormatParams` HTTP 400 (verifisert 2026-09-09), og mot `parquet` gir `UseCodesAndTexts` 400 (se «Parquet»).

- `UseCodes` — koder (standard i csv)
- `UseTexts` — tekster (standard i xlsx og html)
- `UseCodesAndTexts` — begge i samme celle, som «kode - tekst» i csv og «kode tekst» i xlsx og html
- `IncludeTitle` — tabelltittel som første rad
- `SeparatorTab` / `SeparatorSpace` / `SeparatorSemicolon` — skilletegn for CSV (standard: komma)

Uten parametre gir csv altså kun koder, ingen tittel og komma som skilletegn; xlsx og html gir tekster. Flere parametre kan gis som gjentatt parameter eller kommaseparert i én — begge former virker mot `/tables/{id}/data`, men mot `/savedqueries/{id}/data` virker bare den gjentatte (se `saved-queries.md`). Verdiene er ikke case-sensitive (`separatorsemicolon,usecodesandtexts` i SSBs egne eksempler):

```
POST /tables/07221/data?outputFormat=xlsx&outputFormatParams=UseCodesAndTexts&outputFormatParams=IncludeTitle
```

```
https://data.ssb.no/api/pxwebapi/v2/tables/03024/data?valueCodes[ContentsCode]=*&valueCodes[Varegrupper2]=*&valueCodes[Tid]=top(3)&outputFormat=csv&outputFormatParams=SeparatorSemicolon,UseCodesAndTexts
```

## `heading` og `stub`: pivotering

`stub` = variabler i forspalten (rader), `heading` = variabler i tabellhodet (kolonner). Kommaseparert liste av variabelkoder, kun relevant for csv/html/xlsx. Standard er tabellens egen pivotering (`extension.px.heading`/`stub` i metadata), typisk med ContentsCode og Tid i hodet — det gir en bred tabell med én kolonne per periode.

**Pivotvennlig langformat:** legg *alle* variabler i `stub`, så får du én rad per observasjon — formatet Excel-pivot, pandas og Power BI vil ha. Det gjelder csv. I xlsx står stub-tekstene bare på første rad i hver blokk, så de må fylles ned før pivotering (verifisert 2026-10-14, 07221). SSBs eget eksempel (verifisert 2026-09-09):

```
https://data.ssb.no/api/pxwebapi/v2/tables/03024/data?valueCodes[ContentsCode]=*&valueCodes[Varegrupper2]=*&valueCodes[Tid]=top(3)&stub=Varegrupper2,Tid,ContentsCode&outputFormat=csv&outputFormatParams=SeparatorSemicolon,UseCodesAndTexts
```

Samme uttrekk med `stub=Varegrupper2,Tid&heading=ContentsCode` gir én kolonne per statistikkvariabel i stedet. Rekkefølgen i `stub` styrer kolonnerekkefølgen; SSB anbefaler Tid og ContentsCode sist.

I POST ligger pivoteringen i `placement` ved siden av `selection`:

```json
{
  "selection": [ "…" ],
  "placement": { "heading": [], "stub": ["Varegrupper2", "Tid", "ContentsCode"] }
}
```

## Excel via Power Query

Skal fila bare åpnes i Excel, er `xlsx` enklest (se over). Power Query gir en tilkobling som oppdateres. SSBs oppskrift (https://www.ssb.no/api/fra-pxwebapi-v2-til-excel): bygg en GET-URL med `outputFormat=csv&outputFormatParams=SeparatorSemicolon,UseTexts` og alle variabler i `stub`; lim den inn i Excel under Data → Fra Internett; bytt desimalpunktum til komma i Power Query; slå på «Oppdater data når filen åpnes». Bruk `top()`/`from()` i URL-en, så følger arbeidsboken nye publiseringer.

## Parquet (beta)

**Formatet er beta hos PxTools** («We may have to change the format»), så kolonnekontrakten under kan endre seg.

Returneres som `application/octet-stream`, med lang-format: én rad per observasjon, pluss en `timestamp`-kolonne.

Kolonnenavn avhenger av hvor mange statistikkvariabler uttrekket har:

| Uttrekk                  | Verdikolonne             | Statuskolonne                   |
| ------------------------ | ------------------------ | ------------------------------- |
| Én statistikkvariabel    | `value`                  | `value_symbol`                  |
| Flere statistikkvariabler | `ContentsCode_{kode}`   | `ContentsCode_{kode}_symbol`    |

**`_symbol`-kolonnene bærer `status`-kodene** — les dem, ikke bare verdikolonnen. Manglende, foreløpige og konfidensielle verdier er ellers usynlige i et parquet-uttrekk.

Parquet bruker alltid koder, aldri tekst: `outputFormatParams=UseCodesAndTexts` gir HTTP 400 mot dette formatet.

**Dimensjonskolonnene heter etter variabelens *label* på valgt `lang`, ikke etter koden.** 04475 med `lang=no` gir kolonnene `type drikkevare` og `kvartal`, ikke `Alkohol` og `Tid`. Verdiene i kolonnene er fortsatt koder (`03`, `2025K1`). Statistikkvariabel-kolonnene bruker koden (`ContentsCode_Areal`). Et skript som leser kolonner ved navn, må altså bruke samme `lang` hver gang.

**`timestamp` er periodens startdato:** `2025K2` → `2025-04-01`, `2025` → `2025-01-01`.

Åpne feil per 2026-10-02:
- [PxWebApi #595](https://github.com/PxTools/PxWebApi/issues/595): HTTP 500 på tabeller med egendefinert tidsskala (`timeUnit: Other`, for eksempel den avsluttede 07314). Fall tilbake til `json-stat2` eller `csv`.
- [#596](https://github.com/PxTools/PxWebApi/issues/596): filen har ingen desimalmetadata. Ta antall desimaler fra `unit.decimals` i metadata.
