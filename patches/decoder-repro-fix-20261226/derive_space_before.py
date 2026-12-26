"""Derive `space_before` from horizontal gaps in component_annotations.csv.

Rule reproduced from the 2026-12-26 regeneration: inside one line, a glyph starts a
new word when its left edge (x) is at least --gap-px to the right of the previous
glyph's right edge (x + width). Everything else stays "false".

Writes a NEW csv (never overwrites its input) so the clustered annotations stay
intact, and prints a JSON summary. Check it against the known answer first:
  python prepared/derive_space_before.py --input <old csv> --output /tmp/spaced.csv
  -> spaces must equal the number of <SPACE> tokens in the committed
     prepared/glyph_sequences.csv, and every flag must match.
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path


def derive(rows: list[dict], gap_px: float) -> tuple[list[dict], int]:
    by_line: dict[tuple[str, str], list[dict]] = {}
    for row in rows:
        by_line.setdefault((row["page_id"], row["line_id"]), []).append(row)
    spaces = 0
    for items in by_line.values():
        items.sort(key=lambda r: int(r["reading_order"]))
        prev = None
        for row in items:
            if prev is None:
                row["space_before"] = "false"
            else:
                gap = float(row["x"]) - (float(prev["x"]) + float(prev["width"]))
                row["space_before"] = "true" if gap >= gap_px else "false"
                if row["space_before"] == "true":
                    spaces += 1
            prev = row
    return rows, spaces


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="prepared/component_annotations.csv")
    parser.add_argument("--output", default="prepared/component_annotations.spaced.csv")
    parser.add_argument("--gap-px", type=float, default=20.0)
    args = parser.parse_args()

    src = Path(args.input)
    with src.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        fields = list(reader.fieldnames or [])
        rows = list(reader)
    if "space_before" not in fields:
        raise SystemExit("component_annotations.csv has no space_before column")
    rows, spaces = derive(rows, args.gap_px)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    print(json.dumps({"input": str(src), "output": str(out), "rows": len(rows),
                      "gap_px": args.gap_px, "space_before_true": spaces,
                      "input_untouched": True}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
