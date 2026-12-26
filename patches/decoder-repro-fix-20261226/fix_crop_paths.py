"""Rewrite crop_path to a repo-relative path.

The clustered annotations point at `../prepare-missing/proposals/...`, a folder that
never existed in the repository, so no crop can be opened and the visual part cannot
be regenerated from the repo alone. This rewrites the prefix to
`prepared/proposals/...` (repo-relative). It changes ONLY crop_path: glyph_id,
space_before and every other column stay byte-identical, so glyph_sequences.csv and
every comparison built on it are unaffected.

Usage:
  python prepared/fix_crop_paths.py --input prepared/component_annotations.csv \
      --output prepared/component_annotations.csv --in-place
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

OLD_PREFIX = "../prepare-missing/"
NEW_PREFIX = "prepared/"


def rewrite(value: str) -> str:
    value = value.strip()
    if value.startswith(OLD_PREFIX):
        return NEW_PREFIX + value[len(OLD_PREFIX):]
    return value


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="prepared/component_annotations.csv")
    parser.add_argument("--output", default="prepared/component_annotations.relpaths.csv")
    parser.add_argument("--in-place", action="store_true")
    args = parser.parse_args()
    src = Path(args.input)
    dst = src if args.in_place else Path(args.output)
    with src.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        fields = list(reader.fieldnames or [])
        rows = list(reader)
    changed = 0
    for row in rows:
        new = rewrite(row.get("crop_path", ""))
        if new != row.get("crop_path", ""):
            row["crop_path"] = new
            changed += 1
    with dst.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    print(json.dumps({"input": str(src), "output": str(dst), "rows": len(rows),
                      "crop_path_rewritten": changed,
                      "other_columns_untouched": True}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
