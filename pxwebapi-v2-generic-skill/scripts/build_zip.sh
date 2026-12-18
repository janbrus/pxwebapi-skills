#!/usr/bin/env bash
# Bygg generic-pxweb-v2-skill.zip og generic-pxweb-v2-skill.skill — distribusjonspakken med toppmappe generic-pxweb-v2-skill/.
#
# Kun brukervendte filer pakkes: SKILL.md, README.md, CHANGELOG.md, references/,
# tools/ (skript modellen kjører) og LICENSE. LICENSE (MIT) ligger i repo-roten og
# gjelder hele repoet; MIT krever at lisensteksten følger med i kopier, og zip-en er
# kopien som deles ut.
# CLAUDE.md, DEVLOG.md, scripts/, evals/ og .github/ er repo-interne og holdes utenfor. Den
# håndbygde zip-en før v0.11.0 (pxwebapi-v2-generic-skill.zip) manglet README.md og
# CHANGELOG.md og hadde ingen toppmappe; begge deler er rettet her, etter mønster
# fra ssb-pxwebapi-v2-skill.
#
# Toppmappa er frontmatter-navnet (`generic-pxweb-v2-skill`), ikke mappenavnet i
# repoet (`pxwebapi-v2-generic-skill`) — det er frontmatter-navnet som gjelder når
# pakken lastes opp til claude.ai.
#
# references/-lista er dynamisk (glob), slik at CI-synksjekken
# (.github/workflows/check-v2-generic-zip.yaml) fanger en utdatert zip i stedet for at
# nye referansefiler stille faller utenfor.
#
# Bruk:  scripts/build_zip.sh [ut.zip]
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
out="${1:-$root/generic-pxweb-v2-skill.zip}"
case "$out" in /*) ;; *) out="$PWD/$out" ;; esac

files=(README.md SKILL.md CHANGELOG.md)
for f in "$root"/references/*.md; do
  files+=("${f#"$root"/}")
done
# tools/ tas med i sin helhet (uten __pycache__, som kommer av å kjøre et skript lokalt),
# som assets/ i ssb-pxwebapi-v2-skill.
while IFS= read -r -d '' f; do
  files+=("${f#"$root"/}")
done < <(find "$root/tools" -type f ! -path '*/__pycache__/*' -print0 | sort -z)

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
for f in "${files[@]}"; do
  mkdir -p "$tmp/generic-pxweb-v2-skill/$(dirname "$f")"
  cp "$root/$f" "$tmp/generic-pxweb-v2-skill/$f"
done
cp "$root/../LICENSE" "$tmp/generic-pxweb-v2-skill/LICENSE"
files+=(LICENSE)

# Normaliser linjeslutt til LF. Filene kopieres fra disken, ikke fra git, og en
# fil lagret med CRLF (f.eks. fra en Windows-editor) ville ellers gi en zip som
# avviker fra CI-bygget — CI sjekker ut med LF (.gitattributes eol=lf).
# Alle filer i pakken er tekst, så alle normaliseres.
find "$tmp" -type f -exec sed -i 's/\r$//' {} +

rm -f "$out"
(cd "$tmp" && zip -X -q -r "$out" generic-pxweb-v2-skill)
# Claude desktop tar imot både .zip og .skill, også når en skill oppdateres
# (testet 2026-12-15; 2026-12-07 tok oppdateringen bare .skill).
# .skill er den samme zip-en med Anthropics endelse. Den kopieres fra samme
# bygg og blir derfor byte-lik (zip lagrer filtider, så to bygg blir ikke like).
case "$out" in
  *.zip) cp "$out" "${out%.zip}.skill"
         echo "Bygget $out og ${out%.zip}.skill (${#files[@]} filer)" ;;
  *)     echo "Bygget $out (${#files[@]} filer)" ;;
esac
