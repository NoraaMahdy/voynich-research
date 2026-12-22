#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Independent acceptance rerun for item 4.9 (Naibbe tables).

Primary independent input: outputs/accept-4.9/source/naibbe_tables.csv,
captured byte-for-byte from Michael Greshko's associated repository
greshko/naibbe-cipher, references/naibbe_tables.csv, commit
5145f526b52741a6dca14201147f687e62c7162e.

The publisher Download CSV endpoint was inaccessible in this execution
environment. See PREREG-AMENDMENT-2-2026-12-22.md; this script does not claim
the author CSV is a publisher-button download.

Run from any directory:
  python3 outputs/accept-4.9/scripts/accept_4_9.py
Optional:
  python3 outputs/accept-4.9/scripts/accept_4_9.py --root /path/to/repo

Outputs: data/rebuilt_414.csv, results/row-comparison.csv,
results/reused-symbols.csv, results/acceptance.json.
"""
from __future__ import annotations
import argparse
import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

TABLES = ("alpha", "beta1", "beta2", "beta3", "gamma1", "gamma2")
STATES = ("unigram", "bigram_start", "bigram_end")
STATE_SOURCE = {"unigram": "unigram", "prefix": "bigram_start",
                "suffix": "bigram_end"}
LETTERS = tuple("ABCDEFGHILMNOPQRSTUVXYZ")
AUTHOR_REPO = "https://github.com/greshko/naibbe-cipher"
AUTHOR_COMMIT = "5145f526b52741a6dca14201147f687e62c7162e"
AUTHOR_PATH = "references/naibbe_tables.csv"
DOI = "10.1080/01611194.2025.2566408"


def read_csv(path: Path):
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def page_body_rows(path: Path):
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.startswith("#"):
            continue
        m = re.match(r"^<([^>]+)>\s*(.*)$", line)
        if not m or "," not in m.group(1):
            continue
        fields = m.group(1).split(",")
        locus = fields[0]
        code = fields[1] if len(fields) > 1 else ""
        if len(code) >= 2 and code[1] == "P":
            yield line_no, locus, code, m.group(2)


def h1_tokens(body: str):
    # Reproduce the earlier 4.9/H1 check used for the registered absence note.
    body = re.sub(r"<[^>]*>", "", body)
    body = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", body)
    body = re.sub(r"[{}]", "", body)
    for piece in re.split(r"[.,;=\s]+", body):
        token = re.sub(r"[^a-z]", "", piece.lower())
        if token:
            yield token


def bps1_tokens(body: str):
    # BPS-1 v5 clean_body / clean_words rules.
    body = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", body)
    body = re.sub(r"\{[^}]*\}", "", body)
    body = re.sub(r"<[^>]*>", "", body)
    body = re.sub(r"@\d+;?", "", body)
    body = re.sub(r"\d+", "", body)
    body = re.sub(r"[.,\-]", " ", body)
    body = re.sub(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]", "", body)
    for token in body.split():
        if token:
            yield token


def slot(row):
    return (row["table"], row["letter"], row["state"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, default=None)
    args = ap.parse_args()
    root = args.root.resolve() if args.root else Path(__file__).resolve().parents[2]
    run_dir = root / "outputs" / "accept-4.9"
    source_path = run_dir / "source" / "naibbe_tables.csv"
    recorded_path = root / "outputs" / "2026-12-22-4.9-naibbe-tables" / "data" / "naibbe_414.csv"
    manuscript_path = root / "inputs" / "ZL3b-n.txt"
    data_dir = run_dir / "data"
    results_dir = run_dir / "results"
    data_dir.mkdir(parents=True, exist_ok=True)
    results_dir.mkdir(parents=True, exist_ok=True)

    source_rows = read_csv(source_path)
    rebuilt = []
    for r in source_rows:
        m = re.fullmatch(r"(unigram|prefix|suffix)_([a-z0-9]+)_([a-z])", r["code"])
        if not m:
            raise ValueError(f"Unexpected source key: {r['code']!r}")
        kind, table, letter = m.groups()
        if table not in TABLES or kind not in STATE_SOURCE or letter.upper() not in LETTERS:
            raise ValueError(f"Out-of-domain assignment: {r['code']!r}")
        symbol = r["glyphs"]
        rebuilt.append({"symbol": symbol, "table": table,
                        "state": STATE_SOURCE[kind], "letter": letter.upper()})

    slot_counts = Counter(slot(r) for r in rebuilt)
    if len(rebuilt) != 414 or len(slot_counts) != 414 or any(n != 1 for n in slot_counts.values()):
        raise AssertionError("Independent source does not yield 414 unique assignment slots")
    if set(r["table"] for r in rebuilt) != set(TABLES):
        raise AssertionError("Table coverage mismatch")
    if set(r["letter"] for r in rebuilt) != set(LETTERS):
        raise AssertionError("Letter coverage mismatch")
    if set(r["state"] for r in rebuilt) != set(STATES):
        raise AssertionError("State coverage mismatch")

    order = {t: i for i, t in enumerate(TABLES)}
    state_order = {s: i for i, s in enumerate(STATES)}
    rebuilt.sort(key=lambda r: (order[r["table"]], LETTERS.index(r["letter"]),
                                state_order[r["state"]]))

    recorded_raw = read_csv(recorded_path)
    recorded = []
    for r in recorded_raw:
        recorded.append({"symbol": r["symbol"], "table": r["table"],
                         "state": r["state"], "letter": r["letter"].upper()})
    src_map = {slot(r): r["symbol"] for r in rebuilt}
    old_map = {slot(r): r["symbol"] for r in recorded}
    if len(old_map) != len(recorded):
        raise AssertionError("Recorded table contains duplicate assignment keys")

    comparison = []
    for row in rebuilt:
        key = slot(row)
        old_symbol = old_map.get(key)
        if key not in old_map:
            status = "missing_in_recorded"
        elif old_symbol != row["symbol"]:
            status = "different"
        else:
            status = "identical"
        comparison.append({**row, "recorded_symbol": old_symbol or "",
                           "status": status})
    missing = sorted(set(src_map) - set(old_map))
    extra = sorted(set(old_map) - set(src_map))
    different = [r for r in comparison if r["status"] == "different"]
    identical = sum(r["status"] == "identical" for r in comparison)

    symbol_slots = defaultdict(list)
    for row in rebuilt:
        symbol_slots[row["symbol"]].append(slot(row))
    reused = [{"symbol": symbol, "count": len(positions),
               "positions": ";".join("/".join(p) for p in positions)}
              for symbol, positions in sorted(symbol_slots.items())
              if len(positions) > 1]

    h1_words = []
    bps_words = []
    h1_hits = defaultdict(list)
    bps_hits = defaultdict(list)
    for line_no, locus, code, body in page_body_rows(manuscript_path):
        ht = list(h1_tokens(body))
        bt = list(bps1_tokens(body))
        h1_words.extend(ht)
        bps_words.extend(bt)
        for token in ("qotdy", "olkdy"):
            if token in ht:
                h1_hits[token].append({"line": line_no, "locus": locus, "body": body})
            if token in bt:
                bps_hits[token].append({"line": line_no, "locus": locus, "body": body})

    q_checks = {}
    for token in ("qotdy", "olkdy"):
        q_checks[token] = {
            "H1_exact_count": sum(1 for w in h1_words if w == token),
            "H1_substring_count": sum(1 for w in h1_words if token in w),
            "H1_loci": h1_hits[token],
            "BPS1_exact_count": sum(1 for w in bps_words if w == token),
            "BPS1_substring_count": sum(1 for w in bps_words if token in w),
            "BPS1_loci": bps_hits[token],
        }

    result = {
        "source": {"repository": AUTHOR_REPO, "commit": AUTHOR_COMMIT,
                   "path": AUTHOR_PATH, "doi": DOI,
                   "method_note": "Author-associated CSV fallback; not publisher Download CSV endpoint."},
        "counts": {"assignments": len(rebuilt), "unique_slots": len(slot_counts),
                   "tables": len(set(r["table"] for r in rebuilt)),
                   "letters": len(set(r["letter"] for r in rebuilt)),
                   "states": len(set(r["state"] for r in rebuilt)),
                   "per_table": dict(Counter(r["table"] for r in rebuilt)),
                   "per_state": dict(Counter(r["state"] for r in rebuilt))},
        "comparison": {"recorded_rows": len(recorded), "recorded_unique_slots": len(old_map),
                       "identical": identical, "different": len(different),
                       "missing_in_recorded": len(missing), "extra_in_recorded": len(extra),
                       "difference_rows": different,
                       "missing_slots": [list(x) for x in missing],
                       "extra_slots": [list(x) for x in extra]},
        "reused_symbols": {"count": len(reused), "details": reused},
        "zl3b": {"H1_words": len(h1_words), "H1_types": len(set(h1_words)),
                 "BPS1_words": len(bps_words), "BPS1_types": len(set(bps_words)),
                 "checks": q_checks},
        "verdict": "معتمد" if len(rebuilt) == 414 and identical == 414 and
                   not different and not missing and not extra else "مختلف + التفصيل"
    }

    with (data_dir / "rebuilt_414.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["symbol", "table", "state", "letter"])
        w.writeheader(); w.writerows(rebuilt)
    with (results_dir / "row-comparison.csv").open("w", encoding="utf-8", newline="") as f:
        fields = ["symbol", "table", "state", "letter", "recorded_symbol", "status"]
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(comparison)
    with (results_dir / "reused-symbols.csv").open("w", encoding="utf-8", newline="") as f:
        fields = ["symbol", "count", "positions"]
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(reused)
    (results_dir / "acceptance.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8")
    print(json.dumps({"counts": result["counts"], "comparison": result["comparison"],
                      "reused_symbols": result["reused_symbols"]["count"],
                      "zl3b": result["zl3b"], "verdict": result["verdict"]},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
