#!/usr/bin/env bash
# Bygg ssb-pxwebapi-v2-skill.zip og ssb-pxwebapi-v2-skill.skill — distribusjonspakken med toppmappe ssb-pxwebapi-v2/.
#
# Kun brukervendte filer pakkes: SKILL.md, README.md, CHANGELOG.md, references/,
# assets/ (svarmaler, standardtegn og kodemaler, uten __pycache__) og LICENSE. LICENSE (MIT) ligger i repo-roten og gjelder hele repoet; MIT krever
# at lisensteksten følger med i kopier, og zip-en er kopien som deles ut.
# CLAUDE.md, DEVLOG.md, scripts/, .github/, PLAN.md og evals/ er repo-interne og holdes utenfor.
# docs/ er brukervendt, men holdes også utenfor: brukerveiledningen er for mennesker,
# og instruks-kort.md er for plattformer som ikke laster skills i det hele tatt.
# references/-listen er dynamisk (glob), slik at CI-synksjekken
# (.github/workflows/check-tables.yaml) fanger en utdatert zip i stedet for
# at nye referansefiler stille faller utenfor.
#
# Bruk:  scripts/build_zip.sh [ut.zip]
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
out="${1:-$root/ssb-pxwebapi-v2-skill.zip}"
case "$out" in /*) ;; *) out="$PWD/$out" ;; esac

files=(README.md SKILL.md CHANGELOG.md)
for f in "$root"/references/*.md; do
  files+=("${f#"$root"/}")
done
# assets/ hentes også dynamisk. __pycache__ kommer av å importere en mal lokalt,
# finnes ikke i CI-utsjekken og ville gitt en zip som avviker fra CI-bygget.
while IFS= read -r -d '' f; do
  files+=("${f#"$root"/}")
done < <(find "$root/assets" -type f ! -path '*/__pycache__/*' -print0 | sort -z)

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
for f in "${files[@]}"; do
  mkdir -p "$tmp/ssb-pxwebapi-v2/$(dirname "$f")"
  cp "$root/$f" "$tmp/ssb-pxwebapi-v2/$f"
done
cp "$root/../LICENSE" "$tmp/ssb-pxwebapi-v2/LICENSE"
files+=(LICENSE)

# Normaliser linjeslutt til LF. Filene kopieres fra disken, ikke fra git, og en
# fil lagret med CRLF (f.eks. fra en Windows-editor) ville ellers gi en zip som
# avviker fra CI-bygget — CI sjekker ut med LF (.gitattributes eol=lf).
find "$tmp" -type f \( -name '*.md' -o -name '*.py' -o -name '*.json' -o -name LICENSE \) -exec sed -i 's/\r$//' {} +

rm -f "$out"
(cd "$tmp" && zip -X -q -r "$out" ssb-pxwebapi-v2)
# Claude desktop tar imot både .zip og .skill, også når en skill oppdateres
# (testet 2026-12-15; 2026-12-07 tok oppdateringen bare .skill).
# .skill er den samme zip-en med Anthropics endelse. Den kopieres fra samme
# bygg og blir derfor byte-lik (zip lagrer filtider, så to bygg blir ikke like).
case "$out" in
  *.zip) cp "$out" "${out%.zip}.skill"
         echo "Bygget $out og ${out%.zip}.skill (${#files[@]} filer)" ;;
  *)     echo "Bygget $out (${#files[@]} filer)" ;;
esac
