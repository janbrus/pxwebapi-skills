#!/usr/bin/env python3
"""Turn a saved PxWebApi v2 json-stat2 data response into a Markdown table plus every note
the agency flagged as mandatory, at all three levels.

Usage:
    python3 jsonstat2_table.py DATA.json [--metadata META.json] [--max-rows N] [--csv OUT.csv]
    curl -s … | python3 jsonstat2_table.py -

DATA.json is the response from /tables/{id}/data?outputFormat=json-stat2. META.json (optional)
is /tables/{id}/metadata for the same table; with it the script also lists the variables that
are absent from the response, because the response itself does not say what was summed away.

Mandatory notes sit in three places, and all three travel in the data response:
  table     note[i]                          flagged by extension.noteMandatory {"i": true}
  variable  dimension.V.note[i]              flagged by dimension.V.extension.noteMandatory
  value     dimension.V.category.note[code]  flagged by dimension.V.extension.categoryNoteMandatory
Print every mandatory one with the figures, word for word.

Standard library only. The output describes the extract; the numbers are the API's, formatted
with the decimals the API gives for each measure.
"""
from __future__ import annotations

import argparse
import csv
import itertools
import json
import sys


def load_json(path: str):
    """Parse a response file (or stdin for "-"); a body that is not JSON exits with a hint."""
    raw = sys.stdin.read() if path == "-" else open(path, encoding="utf-8", errors="replace").read()
    try:
        return json.loads(raw)
    except ValueError:
        sys.exit(f"{path} is not JSON. The body starts: {raw[:60]!r}. CHARSET= is PX (set "
                 "outputFormat=json-stat2); <html or CONFIG404 is an error page, whatever the HTTP status.")


def codes(dim: dict) -> list[str]:
    idx = dim["category"].get("index")
    if idx is None:  # a single-value dimension may carry only label
        return list(dim["category"].get("label", {}))
    return sorted(idx, key=idx.get) if isinstance(idx, dict) else list(idx)


def label(dim: dict, code: str) -> str:
    return dim["category"].get("label", {}).get(code, code)


def code_label(dim: dict, code: str) -> str:
    """'0180 Stockholm', or just the code when the label repeats it."""
    text = label(dim, code)
    return code if text == code else f"{code} {text}"


def var_head(var: str, dim: dict) -> str:
    """'Region (region)', or just the id when the label repeats it."""
    name = dim.get("label", var)
    return var if name == var else f"{var} ({name})"


def at_position(x, n: int):
    """json-stat2 value/status: an array, an object keyed by position, or (status) one string."""
    if x is None or isinstance(x, str):
        return lambda pos: x
    if isinstance(x, list):
        return lambda pos: x[pos] if pos < len(x) else None
    by_pos = {int(k): v for k, v in x.items()}
    return by_pos.get


def resolve_decimals(d, fallback):
    """decimals -1 (or absent) means "not set"; use extension.px.decimals instead."""
    return d if isinstance(d, int) and d >= 0 else fallback


def fmt(v, d) -> str:
    if v is None:
        return ""
    return f"{v:.{d}f}" if isinstance(v, (int, float)) and d is not None else str(v)


def section(title: str, items: list[str], empty: str | None = None) -> None:
    if items or empty:
        print(f"\n## {title}\n")
        print("\n".join(f"- {i}" for i in items) if items else f"- {empty}")


def collect_notes(ds: dict) -> tuple[list[str], list[str]]:
    """(mandatory, other) notes, each tagged with where it sits."""
    mandatory, other = [], []

    def add(where: str, texts, flags):
        flagged = {int(k) for k, v in (flags or {}).items() if v}
        for i, text in enumerate(texts or []):
            text = "\n  ".join(line.rstrip() for line in text.strip().splitlines())  # stay inside the list item
            (mandatory if i in flagged else other).append(f"[{where}] {text}")

    add("table", ds.get("note"), (ds.get("extension") or {}).get("noteMandatory"))
    for var in ds["id"]:
        dim = ds["dimension"][var]
        ext = dim.get("extension") or {}
        add(f"variable {var}", dim.get("note"), ext.get("noteMandatory"))
        cat_flags = ext.get("categoryNoteMandatory") or {}
        for code, texts in (dim["category"].get("note") or {}).items():
            add(f"value {var}={code} ({label(dim, code)})", texts, cat_flags.get(code))
    return list(dict.fromkeys(mandatory)), list(dict.fromkeys(other))


def omitted_variables(meta: dict, dims: dict) -> list[str]:
    """Variables in the table's metadata that the response does not have."""
    out = []
    for v in meta.get("id", []):
        if v in dims:
            continue
        md = meta["dimension"][v]
        evc = (md.get("extension") or {}).get("eliminationValueCode")
        how = (f"eliminated to {code_label(md, evc)}" if evc
               else "eliminated (summed, or the table's total)")
        out.append(f"{var_head(v, md)}: {how}. Say so in the answer")
    return out


def measure_left_out(dims: dict, metric: str | None, meta: dict | None) -> str | None:
    """Name of the measure variable when the selection left it out, else None.

    An omitted measure shows up in three ways: metadata names a role.metric the response lacks;
    the response has no role.metric at all; or its measure is the placeholder code EliminatedValue.
    """
    if meta:
        meta_metric = ((meta.get("role") or {}).get("metric") or [None])[0]
        if meta_metric and meta_metric not in dims:
            return meta_metric
    if metric is None:
        return "role.metric"
    if codes(dims[metric]) == ["EliminatedValue"]:
        return metric
    return None


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("data", help="json-stat2 data response, or - for stdin")
    ap.add_argument("--metadata", help="/tables/{id}/metadata for the same table")
    ap.add_argument("--max-rows", type=int, default=200, help="rows to print (0 = all); default 200")
    ap.add_argument("--csv", help="also write every cell to this CSV file (UTF-8)")
    a = ap.parse_args()

    ds = load_json(a.data)
    if not isinstance(ds, dict) or ds.get("class") != "dataset" or "value" not in ds:
        sys.exit("Not a json-stat2 dataset. Was outputFormat=json-stat2 set?")
    meta = load_json(a.metadata) if a.metadata else None

    ids, dims = ds["id"], ds["dimension"]
    px = (ds.get("extension") or {}).get("px") or {}
    cats = [codes(dims[v]) for v in ids]
    n = 1
    for c in cats:
        n *= len(c)
    value_at = at_position(ds["value"], n)
    status_at = at_position(ds.get("status"), n)

    # Decimals per measure code, resolved once; cells without a measure use extension.px.decimals.
    metric = next((m for m in (ds.get("role") or {}).get("metric", []) if m in dims), None)
    units = dims[metric]["category"].get("unit", {}) if metric else {}
    px_dec = resolve_decimals(px.get("decimals"), None)
    dec = {code: resolve_decimals(u.get("decimals"), px_dec) for code, u in units.items()}
    m_pos = ids.index(metric) if metric else None

    def row(pos: int, combo: tuple):
        d = dec.get(combo[m_pos], px_dec) if m_pos is not None else px_dec
        return fmt(value_at(pos), d), status_at(pos) or ""

    # Header
    table_id = px.get("matrix") or px.get("tableid") or "?"
    if px.get("tableid") and px.get("matrix") and px["tableid"] != px["matrix"]:
        table_id += f" (extension.px.tableid {px['tableid']})"
    print(f"# {ds.get('label', '')}\n")
    print(f"- Table: {table_id}")
    print(f"- `source` field: {ds.get('source') or 'not in response'} "
          "(the table's own source; the publisher's citation is `sourceReferences` in /config)")
    print(f"- Updated: {ds.get('updated') or 'not in response'}")
    print(f"- Cells: {n} ({' × '.join(f'{v} {len(c)}' for v, c in zip(ids, cats))})")

    section("Fixed in this extract (one value each)",
            [f"{var_head(v, dims[v])}: {code_label(dims[v], c[0])}" for v, c in zip(ids, cats) if len(c) == 1])
    if meta:
        section("Not in the response (left out of the selection)", omitted_variables(meta, dims))
    def unit_line(code: str, u: dict) -> str:
        d = u.get("decimals")
        if resolve_decimals(d, None) is None:
            d = f"{d} (not set; extension.px.decimals = {px.get('decimals')})"
        return f"{code} ({label(dims[metric], code)}): " + (f"{u['base']}, " if u.get("base") else "") + f"decimals {d}"

    section("Units", [unit_line(code, u) for code, u in units.items()])

    # Data, one row per cell; fixed dimensions are listed above, not repeated per row.
    # Rows are generated, not stored: an extract may hold up to maxDataCells (1 000 000 at some installations).
    cols = [(i, v) for i, (v, c) in enumerate(zip(ids, cats)) if len(c) > 1]
    shown = n if a.max_rows == 0 else min(n, a.max_rows)
    print("\n## Data\n")
    print("| " + " | ".join([v for _, v in cols] + ["value", "status"]) + " |")
    print("|" + "---|" * (len(cols) + 2))
    for pos, combo in enumerate(itertools.islice(itertools.product(*cats), shown)):
        print("| " + " | ".join([code_label(dims[v], combo[i]) for i, v in cols] + [str(x) for x in row(pos, combo)]) + " |")
    if shown < n:
        print(f"\n{n - shown} more rows not printed (--max-rows 0 prints all, --csv writes all).")
    missing = sum(1 for pos in range(n) if value_at(pos) is None)
    if missing:
        print(f"\n{missing} cells have no value. Show their status as it is; never write 0.")

    mandatory, other = collect_notes(ds)
    section("Mandatory notes (show every one with the figures)", mandatory, empty="none in this response")
    section("Other notes (not mandatory; use when relevant)", other)

    warnings = []
    left_out = measure_left_out(dims, metric, meta)
    if left_out:
        warnings.append(f"The measure (`{left_out}`) was left out of the selection. The response then lacks "
                        "its units, decimals and any notes on it. Select it explicitly and fetch again.")
    if px.get("aggregallowed") is False:
        warnings.append("extension.px.aggregallowed is false: the agency marks these figures as not to be "
                        "summed or averaged. Say so if you calculate a sum or mean, and mark it as your own.")
    section("Warnings", warnings)

    if a.csv:
        labels = [dims[v]["category"].get("label", {}) for v in ids]
        with open(a.csv, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow([x for v in ids for x in (v, f"{v}_label")] + ["value", "status"])
            for pos, combo in enumerate(itertools.product(*cats)):
                w.writerow([x for c, lab in zip(combo, labels) for x in (c, lab.get(c, c))] + list(row(pos, combo)))
        print(f"\nAll {n} cells written to {a.csv}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
