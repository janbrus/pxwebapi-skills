# Outputformat

Standard är `json-stat2`. Välj annat format med `outputFormat` på `/tables/{id}/data`. Vilka format som finns: Steg 4 i `SKILL.md` och `dataFormats` i `GET /config`.

**Innehåll**

1. Till Excel
2. CSV: teckenkodning och decimaler
3. `outputFormatParams`: koder och texter, titel, avgränsare
4. `heading` och `stub`: pivotering, långt format, `placement` i POST

---

## Till Excel

Hämta `xlsx` och lägg alltid `Tid` i `stub`, tillsammans med variablerna med många valda värden, till exempel `stub=Region,Tid`, så att tabellhuvudet får högst 16 kolumner. Antalet kolumner är produkten av antalet valda värden i variablerna utanför `stub`. I KPI-tabellen har bara `Tid` flera värden:

```
https://statistikdatabasen.scb.se/api/v2/tables/TAB6596/data?valueCodes[ContentsCode]=00000808&valueCodes[Tid]=top(12)&stub=Tid&outputFormat=xlsx
```

Talen är numeriska celler med talformat (`0.00` för två decimaler), så Excel visar decimaltecknet efter sin egen språkinställning. `..` och andra tecken står som text, och teckenförklaringen, tabellens noter, kontaktperson, källa och senaste uppdatering följer med under tabellen. Utan parametrar ger xlsx texter; `UseCodes` ger koder.

xlsx svarar 500 med tom body i två fall:
- **Ingen vald variabel i förspalten.** Det händer när tabellens `extension.px.stub` är tom, som i KPI-tabellen TAB6596, och när alla förspaltens variabler är utelämnade.
- **Fler än 16 384 kolumner**, Excels gräns. Det händer till exempel med alla regioner, åldrar och kön från TAB6471 och bara `stub=Tid`.

Ska data bli en pivottabell i Excel: hämta csv i långt format med `SeparatorSemicolon,UseTexts`, se «`heading` och `stub`», och ange Latin-1 och punkt som decimaltecken vid importen. I xlsx i långt format har arket ingen rubrikrad, och förspaltens texter står bara på första raden i varje block.

## CSV: teckenkodning och decimaler

CSV kommer som `text/csv; charset=iso-8859-1` (Latin-1), inte UTF-8, och html likaså. Decimaltecknet i csv är alltid punkt, oavsett `lang`. html följer `lang`: komma med `sv`, punkt med `en`. I Python: `pd.read_csv(url, sep=";", encoding="latin-1")` med `SeparatorSemicolon`, eller `requests`-svarets `.text`, som läser teckenkodningen ur headern.

## `outputFormatParams`: koder och texter, titel, avgränsare

Gäller bara `csv`, `html` och `xlsx`. Tillsammans med `json-stat2` ger de 400 `Unsupported output format`.

- `UseCodes` — koder (standard i csv)
- `UseTexts` — texter, även i kolumnrubrikerna (standard i xlsx och html)
- `UseCodesAndTexts` — båda i samma cell, som «kod - text» i csv och «kod text» i xlsx och html
- `IncludeTitle` — tabelltiteln som första rad
- `SeparatorTab` / `SeparatorSpace` / `SeparatorSemicolon` — avgränsare (standard: komma)

Utan parametrar ger csv alltså koder, ingen titel och komma; xlsx och html ger texter. Flera parametrar ges som upprepad parameter eller kommaseparerade i en, och skiftläget spelar ingen roll. SCB:s regiontexter har redan koden (`0180 Stockholm`), så `UseCodesAndTexts` ger `0180 - 0180 Stockholm` i csv. För `Region` räcker `UseTexts`.

## `heading` och `stub`: pivotering, långt format, `placement` i POST

`stub` är variablerna i förspalten (rader), `heading` variablerna i tabellhuvudet (kolumner), som kommaseparerade variabelkoder. Standard är tabellens egen pivotering (`extension.px.heading`/`stub`). I TAB6471 står `ContentsCode` och `Tid` i huvudet, alltså en kolumn per månad.

**Långt format:** lägg *alla* variabler i `stub`, så blir det en rad per observation, det format pivottabeller och pandas vill ha. Ordningen i `stub` styr både kolumnernas ordning och radernas sortering:

```
https://statistikdatabasen.scb.se/api/v2/tables/TAB6471/data?valueCodes[Region]=0180&valueCodes[Alder]=TotSA&valueCodes[Kon]=1,2&valueCodes[ContentsCode]=000007SF&valueCodes[Tid]=top(2)&stub=Region,Alder,Kon,ContentsCode,Tid&outputFormat=csv
```

Med `heading=Kon` och resten i `stub` blir det i stället en kolumn per kön.

I POST ligger pivoteringen i `placement` bredvid `selection`:

```
POST /tables/TAB6471/data?outputFormat=csv&outputFormatParams=SeparatorSemicolon,UseTexts
Content-Type: application/json

{
  "selection": [
    {"variableCode": "Region", "valueCodes": ["0180"]},
    {"variableCode": "Alder", "valueCodes": ["TotSA"]},
    {"variableCode": "Kon", "valueCodes": ["1", "2"]},
    {"variableCode": "ContentsCode", "valueCodes": ["000007SF"]},
    {"variableCode": "Tid", "valueCodes": ["top(2)"]}
  ],
  "placement": {
    "heading": [],
    "stub": ["Region", "Alder", "Kon", "ContentsCode", "Tid"]
  }
}
```
