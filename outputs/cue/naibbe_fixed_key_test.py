# AUTHOR: Cue
"""Persist token-aligned outputs and summary for the fixed-key Naibbe test.

Protocol: Pachat sequence 269. Greshko's published key and decoder are pinned;
this script does not optimize the key, change decoder settings, or change corpus
selection, tokenization, or denominators. Target results are recomputed from the
saved raw CSV, not from in-memory decoder outputs.
"""
from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import importlib.util
import json
import pathlib
import re
import subprocess
import sys

import pandas as pd

COMMIT = "5145f526b52741a6dca14201147f687e62c7162e"
DECODER_SHA256 = "1c18514bbaba914989f1961f41a3930b7c1afe81d6db37b07b1dd7d9e6ea3b49"
AUTHOR_TABLE_SHA256 = "4e7cfd54b7ec66515d39a51e11ec97e8e19b643b0b189124eebc3982e707dcec"
ZL3B_SHA256 = "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"
PROJECT_TABLE_SHA256 = "b9c677e7c6006ed4e7207c8f5250fd69adbe168db72d9ff34b29cc4c64639997"
EXTRACTOR_SHA256 = "c190f97ce5a2daa53996aae49548c6f7d0600dcf7db99c15d3a16b209661f9f9"
ROOT = pathlib.Path(__file__).resolve().parents[2]
AUTHOR_REPO = pathlib.Path("/tmp/naibbe-cipher")
ZL3B = ROOT / "inputs/ZL3b-n.txt"
PROJECT_TABLE = ROOT / "outputs/2026-12-22-4.9-naibbe-tables/data/naibbe_414.csv"
EXTRACTOR = ROOT / "outputs/2026-12-22-4.9-naibbe-tables/scripts/naibbe_tables.py"
CUE_OUT = ROOT / "outputs/cue"
RAW_OUT = CUE_OUT / "2026-12-25-naibbe-fixed-key-raw.csv"
SUMMARY_OUT = CUE_OUT / "2026-12-25-naibbe-fixed-key-summary.json"
EXPECTED_SYMBOLS = 34371
EXPECTED_TYPES = 7484
RAW_FIELDS = ["symbol_index", "source_line", "source_tag", "token", "decoded"]


def sha256(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_hash(path: pathlib.Path, expected: str, label: str) -> None:
    actual = sha256(path)
    if actual != expected:
        raise RuntimeError(f"{label} SHA-256 mismatch: {actual}")


def load_decoder(author_dir: pathlib.Path):
    actual_commit = subprocess.check_output(
        ["git", "-C", str(author_dir), "rev-parse", "HEAD"], text=True
    ).strip()
    if actual_commit != COMMIT:
        raise RuntimeError(f"author repository commit mismatch: {actual_commit}")
    decoder_path = author_dir / "decrypt_naibbe.py"
    author_table_path = author_dir / "references/naibbe_tables.csv"
    verify_hash(decoder_path, DECODER_SHA256, "published decoder")
    verify_hash(author_table_path, AUTHOR_TABLE_SHA256, "published author table")
    spec = importlib.util.spec_from_file_location("greshko_decrypt_naibbe", decoder_path)
    if spec is None or spec.loader is None:
        raise RuntimeError("could not load pinned published decoder")
    decoder = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(decoder)
    if decoder.MARK_COMPOUND is not True:
        raise RuntimeError("published MARK_COMPOUND default changed")
    maps = decoder.build_reverse_mappings(pd.read_csv(author_table_path))
    return decoder, maps, decoder_path, author_table_path, actual_commit


def compare_tables(project_path: pathlib.Path, author_path: pathlib.Path) -> dict:
    project = {}
    with project_path.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            if row["status"] != "ok":
                raise RuntimeError("project table contains a non-ok assignment")
            project[(row["table"], row["state"], row["letter"].lower())] = row["symbol"]
    state_names = {"unigram": "unigram", "prefix": "bigram_start", "suffix": "bigram_end"}
    author = {}
    with author_path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            kind, table, letter = row["code"].split("_")
            author[(table, state_names[kind], letter.lower())] = row["glyphs"]
    result = {
        "project_assignments": len(project),
        "author_assignments": len(author),
        "exact_matches": sum(project.get(k) == v for k, v in author.items()),
        "unequal": sum(project.get(k) != v for k, v in author.items()),
        "project_only": len(set(project) - set(author)),
        "author_only": len(set(author) - set(project)),
    }
    expected = {
        "project_assignments": 414,
        "author_assignments": 414,
        "exact_matches": 414,
        "unequal": 0,
        "project_only": 0,
        "author_only": 0,
    }
    if result != expected:
        raise RuntimeError(f"414-assignment comparison failed: {result}")
    return result


def load_aligned_records() -> list[dict[str, str | int]]:
    spec = importlib.util.spec_from_file_location("naibbe_tables_audit", EXTRACTOR)
    if spec is None or spec.loader is None:
        raise RuntimeError("could not load the frozen canonical extractor")
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    canonical_words = helper.zl3b_words(str(ZL3B))

    records: list[dict[str, str | int]] = []
    lines = ZL3B.open(encoding="utf-8", errors="replace").read().split("\n")
    for source_line, line in enumerate(lines, start=1):
        if line.startswith("#"):
            continue
        match = re.match(r"^<([^>]+)>\s*(.*)$", line)
        if not match or "," not in match.group(1):
            continue
        code = match.group(1).split(",", 1)[1].split(",")[0]
        if code[1:2] != "P":
            continue
        body = re.sub(r"<[^>]*>", "", match.group(2))
        body = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", body)
        body = re.sub(r"[{}]", "", body)
        for raw_token in re.split(r"[.,;=\s]+", body):
            token = re.sub(r"[^a-z]", "", raw_token.lower())
            if token:
                records.append({
                    "symbol_index": len(records) + 1,
                    "source_line": source_line,
                    "source_tag": match.group(1),
                    "token": token,
                })

    extracted_words = [str(r["token"]) for r in records]
    if extracted_words != canonical_words:
        raise RuntimeError("aligned extraction does not exactly match canonical 4.9 words")
    if len(extracted_words) != EXPECTED_SYMBOLS or len(set(extracted_words)) != EXPECTED_TYPES:
        raise RuntimeError("frozen symbol/type denominator mismatch")
    return records


def decode_records(records: list[dict[str, str | int]], decoder, maps) -> None:
    for row in records:
        row["decoded"] = decoder.decrypt_naibbe_token(str(row["token"]), *maps, basic=True)
    if len(records) != EXPECTED_SYMBOLS:
        raise RuntimeError("target output count mismatch")


def validate_records_for_write(records: list[dict[str, str | int]]) -> None:
    if len(records) != EXPECTED_SYMBOLS:
        raise RuntimeError(f"pre-write row count mismatch: {len(records)}")
    for expected_index, row in enumerate(records, start=1):
        if int(row["symbol_index"]) != expected_index:
            raise RuntimeError("pre-write record index/order mismatch")
        if int(row["source_line"]) < 1 or not str(row["source_tag"]).strip():
            raise RuntimeError(f"missing source location/tag at record {expected_index}")
        if not re.fullmatch(r"[a-z]+", str(row["token"])) or not row.get("decoded"):
            raise RuntimeError(f"invalid token/output at record {expected_index}")


def verify_saved_rows_match_records(
    records: list[dict[str, str | int]], rows: list[dict[str, str]]
) -> None:
    if len(records) != len(rows):
        raise RuntimeError("saved raw row count differs from source records")
    for expected_index, (record, saved) in enumerate(zip(records, rows), start=1):
        for field in RAW_FIELDS:
            if str(record[field]) != saved[field]:
                raise RuntimeError(
                    f"saved raw {field} differs from source record {expected_index}"
                )


def write_raw(records: list[dict[str, str | int]], path: pathlib.Path) -> None:
    validate_records_for_write(records)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        f.write("# AUTHOR: Cue\n")
        writer = csv.DictWriter(f, fieldnames=RAW_FIELDS)
        writer.writeheader()
        writer.writerows(records)


def read_saved_raw(path: pathlib.Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as f:
        author_line = f.readline().rstrip("\r\n")
        if author_line != "# AUTHOR: Cue":
            raise RuntimeError(f"saved raw output author marker mismatch: {author_line!r}")
        reader = csv.DictReader(f)
        if reader.fieldnames != RAW_FIELDS:
            raise RuntimeError(f"saved raw output schema mismatch: {reader.fieldnames}")
        rows = list(reader)
    if len(rows) != EXPECTED_SYMBOLS:
        raise RuntimeError(f"saved raw output row count mismatch: {len(rows)}")
    for expected_index, row in enumerate(rows, start=1):
        if int(row["symbol_index"]) != expected_index:
            raise RuntimeError("saved raw output index/order mismatch")
        if not row["token"] or not row["decoded"]:
            raise RuntimeError(f"empty token/output at saved row {expected_index}")
    return rows


def classify(readings: list[str], unit: str) -> dict:
    counts = collections.Counter()
    for reading in readings:
        if reading == "[?]":
            counts["unknown"] += 1
        else:
            counts["recognized"] += 1
            if "|" in reading:
                counts["ambiguous"] += 1
            else:
                counts["single_reading"] += 1
            if "*" in reading:
                counts["compound"] += 1
    denominator = len(readings)
    return {
        "unit": unit,
        "denominator": denominator,
        "output_units": denominator,
        "outcomes": dict(counts),
        "recognized_share": counts["recognized"] / denominator,
        "single_reading_share": counts["single_reading"] / denominator,
        "unknown_share": counts["unknown"] / denominator,
        "ambiguous_share": counts["ambiguous"] / denominator,
        "compound_share": counts["compound"] / denominator,
        "compound_is_overlapping_category": True,
    }


def recompute_from_saved_raw(rows: list[dict[str, str]]) -> tuple[dict, dict]:
    symbol_readings = [row["decoded"] for row in rows]
    symbol_summary = classify(symbol_readings, "symbols")
    type_map: dict[str, str] = {}
    type_frequency = collections.Counter()
    for row in rows:
        token = row["token"]
        reading = row["decoded"]
        if token in type_map and type_map[token] != reading:
            raise RuntimeError(f"non-deterministic mapping in saved raw output for {token!r}")
        type_map[token] = reading
        type_frequency[token] += 1
    if len(type_map) != EXPECTED_TYPES:
        raise RuntimeError(f"saved raw type denominator mismatch: {len(type_map)}")
    type_summary = classify(list(type_map.values()), "types")
    type_summary["distinct_types"] = len(type_map)
    symbol_summary["distinct_types_in_input"] = len(type_map)
    symbol_summary["top_20_types"] = [
        {"token": token, "count": count, "reading": type_map[token]}
        for token, count in type_frequency.most_common(20)
    ]
    return symbol_summary, type_summary


def control_run(path: pathlib.Path, decoder, maps) -> dict:
    tokens = path.read_text(encoding="utf-8").split()
    outputs = [decoder.decrypt_naibbe_token(token, *maps, basic=True) for token in tokens]
    if len(outputs) != len(tokens):
        raise RuntimeError(f"control failed token preservation: {path.name}")
    result = classify(outputs, "control_tokens")
    return {
        "file": path.relative_to(AUTHOR_REPO).as_posix(),
        "sha256": sha256(path),
        "input_tokens": len(tokens),
        "output_tokens": len(outputs),
        "token_preserved": len(tokens) == len(outputs),
        "outcomes": result["outcomes"],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--author-dir", type=pathlib.Path, default=AUTHOR_REPO,
                        help="pinned local Greshko clone")
    parser.add_argument("--raw-output", type=pathlib.Path, default=RAW_OUT)
    parser.add_argument("--summary-output", type=pathlib.Path, default=SUMMARY_OUT)
    args = parser.parse_args()

    verify_hash(ZL3B, ZL3B_SHA256, "ZL3b input")
    verify_hash(EXTRACTOR, EXTRACTOR_SHA256, "canonical extraction script")
    verify_hash(PROJECT_TABLE, PROJECT_TABLE_SHA256, "project 4.9 table")
    decoder, maps, decoder_path, author_table_path, actual_commit = load_decoder(args.author_dir)
    table_check = compare_tables(PROJECT_TABLE, author_table_path)
    records = load_aligned_records()
    decode_records(records, decoder, maps)
    write_raw(records, args.raw_output)
    raw_rows = read_saved_raw(args.raw_output)
    verify_saved_rows_match_records(records, raw_rows)
    symbol_summary, type_summary = recompute_from_saved_raw(raw_rows)

    controls = [
        control_run(args.author_dir / "encrypted/nathist_output_ciphertext.txt", decoder, maps),
        control_run(args.author_dir / "encrypted/examples/gallic_naibbe.txt", decoder, maps),
    ]
    if not all(item["token_preserved"] for item in controls):
        raise RuntimeError("a bundled positive-control output-count check failed")

    summary = {
        "AUTHOR": "Cue",
        "protocol": "Pachat sequence 269: fixed published Naibbe key",
        "results_recomputed_from_saved_raw_csv": True,
        "source_fingerprints": {
            "author_commit": actual_commit,
            "decoder_sha256": sha256(decoder_path),
            "author_table_sha256": sha256(author_table_path),
            "zl3b_sha256": sha256(ZL3B),
            "extraction_script_sha256": sha256(EXTRACTOR),
            "project_table_sha256": sha256(PROJECT_TABLE),
            "control_files": [
                {"path": item["file"], "sha256": item["sha256"]} for item in controls
            ],
            "test_script_sha256": sha256(pathlib.Path(__file__).resolve()),
        },
        "fixed_settings": {
            "basic": True,
            "mark_compound": True,
            "key_optimization": False,
        },
        "table_check": table_check,
        "corpus": {
            "selection": "canonical 4.9 zl3b_words(); all P-loci",
            "symbol_denominator": EXPECTED_SYMBOLS,
            "type_denominator": EXPECTED_TYPES,
            "aligned_tokens_match_canonical_extractor": True,
        },
        "raw_output": {
            "path": str(args.raw_output.resolve()),
            "sha256": sha256(args.raw_output),
            "rows": len(raw_rows),
            "fields": RAW_FIELDS,
            "one_row_per_symbol": True,
            "includes_source_line_and_tag": True,
            "author_header": "# AUTHOR: Cue",
        },
        "symbol_level": symbol_summary,
        "type_level": type_summary,
        "controls": controls,
        "checks": {
            "all_frozen_hashes_match": True,
            "all_414_assignments_match": True,
            "symbol_denominator_fixed": symbol_summary["denominator"] == EXPECTED_SYMBOLS,
            "type_denominator_fixed": type_summary["denominator"] == EXPECTED_TYPES,
            "raw_rows_token_aligned": len(raw_rows) == EXPECTED_SYMBOLS,
            "raw_rows_match_source_records": True,
            "symbol_output_preserved": symbol_summary["output_units"] == EXPECTED_SYMBOLS,
            "type_output_preserved": type_summary["output_units"] == EXPECTED_TYPES,
            "controls_output_preserved": all(c["token_preserved"] for c in controls),
        },
    }
    args.summary_output.parent.mkdir(parents=True, exist_ok=True)
    with args.summary_output.open("w", encoding="utf-8", newline="") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
