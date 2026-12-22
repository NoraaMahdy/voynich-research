#!/usr/bin/env python3
"""Positive control for SYS-RECORDS-1 (decision 36, supervisor 2026-12-21).

Built to match the record hypothesis BY CONSTRUCTION:
- fixed number of slots per row (6)
- at least one closed slot: <=30 distinct values covering >=80% of the slot's tokens,
  with values that repeat across rows
- deterministic: every value derives from SHA256("42|posctrl|...") so the file is
  reproducible byte for byte; the file hash goes into the manifest before any run.

This document tests the machinery, not the hypothesis: coverage on it must be high.
The index and ledger fixtures stay NEGATIVE controls (the hypothesis is false there).
"""
import hashlib, json, pathlib

OUT = pathlib.Path(__file__).resolve().parent
SEED = "42|posctrl|v1"
ROWS = 400

ACCOUNTS = ["stock", "wages", "rent"]   # 3 distinct, uniform -> closed, inventory80 covers all values
MONTHS = ["jan", "feb", "mar"]  # 3 distinct, uniform -> closed, inventory80 covers all values
KINDS = ["entry", "line", "item", "note"]  # 4 -> closed

def h(*parts):
    return int.from_bytes(hashlib.sha256((SEED + "|" + "|".join(map(str, parts))).encode()).digest()[:8], "big")

rows = []
for i in range(1, ROWS + 1):
    rows.append([
        str(i),                                  # slot 1: unique -> open
        ACCOUNTS[h("acc", i) % len(ACCOUNTS)],   # slot 2: closed (8 values, repeats)
        "%s-%d" % (KINDS[h("kind", i) % len(KINDS)], h("desc", i) % 997),  # slot 3: open
        MONTHS[h("mon", i) % len(MONTHS)],       # slot 4: closed (12 values, repeats)
        str(-(h("amt", i) % 500) - 1),           # slot 5: open
        str(h("bal", i) % 100000),               # slot 6: open
    ])

text = "entry,account,description,month,amount,balance\n" + "\n".join(",".join(r) for r in rows) + "\n"
path = OUT / "positive-control-record-20261221.csv"
path.write_text(text, encoding="utf-8")
print(json.dumps({
    "file": path.name,
    "bytes": len(text.encode()),
    "sha256": hashlib.sha256(text.encode()).hexdigest(),
    "rows": len(rows),
    "slots": 6,
    "closed_slots": {"account": len(ACCOUNTS), "month": len(MONTHS)},
    "generator_sha256": hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),
}, ensure_ascii=False, indent=1))
