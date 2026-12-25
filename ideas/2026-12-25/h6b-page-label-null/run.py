#!/usr/bin/env python3
"""H6-b page-label permutation test. Standard library only."""
from __future__ import annotations
import csv, hashlib, json, math, re, sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
SEED = 20261225
N_PERM = 1000
THRESHOLD = 0.05
ZL_SHA256 = "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"
MAP_SHA256 = "937b22e8e51334b6e9b95be6c4b9324cdc7b166859eb409ccb0fcb106d85833d"\nSPLIT_SHA256 = "58877402e3b20cf9f097e808b946a7fb58cbfaf3ee84584837dbb2f82dd4507b"\nSPLIT_SIZE = 78486
QUIJOTE_GIT_BLOB = "e162c5cedfeb6818471523efe6bdac5c35396cb7"

EXPECTED_TOTALS = {"A": 107, "B": 78, "UNKNOWN": 42}
EXPECTED_ELIGIBLE = {"A": 106, "B": 78}
EXPECTED_SINGLETONS = {"A": [("text-only", ["f1r"])], "B": []}
def load_manuscript_pages() -> tuple[dict[str, dict], dict]:
    zpath = ROOT / "inputs/ZL3b-n.txt"
    mpath = ROOT / "inputs/section-map-pages.csv"
    spath = OUT / "records-split-ab-table.csv"
    zraw, mraw, sraw = zpath.read_bytes(), mpath.read_bytes(), spath.read_bytes()
    if len(zraw) != 411671 or sha256(zraw) != ZL_SHA256:
        raise RuntimeError("STOP: ZL3b-n.txt size/SHA-256 mismatch")
    if sha256(mraw) != MAP_SHA256:
        raise RuntimeError("STOP: section-map-pages.csv SHA-256 mismatch")
    if len(sraw) != SPLIT_SIZE or sha256(sraw) != SPLIT_SHA256:
        raise RuntimeError("STOP: records-split-ab-table.csv size/SHA-256 mismatch")

    votes = defaultdict(Counter)
    with spath.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if row.get("row_type") != "SELECTION_ENTRY":
                continue
            page = row.get("locus", "").split(".", 1)[0]
            currier = row.get("currier", "")
            if page and currier in ("A", "B"):
                votes[page][currier] += 1

    page_hand = {}
    for page, tally in votes.items():
        if tally["A"] > tally["B"]:
            page_hand[page] = "A"
        elif tally["B"] > tally["A"]:
            page_hand[page] = "B"
        else:
            page_hand[page] = "UNKNOWN"

    page_map = {}
    with mpath.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            page_map[row["page"]] = row["section"]

    totals = Counter()
    section_pages = defaultdict(lambda: defaultdict(list))
    for page, section in page_map.items():
        hand = page_hand.get(page, "UNKNOWN")
        totals[hand] += 1
        if hand in ("A", "B"):
            section_pages[hand][section].append(page)
    actual_totals = {h: totals[h] for h in ("A", "B", "UNKNOWN")}
    if actual_totals != EXPECTED_TOTALS:
        raise RuntimeError(f"STOP: Currier majority counts mismatch: {actual_totals}")

    singleton_sections = {"A": [], "B": []}
    eligible_counts = {"A": 0, "B": 0}
    for hand in ("A", "B"):
        for section, ids in sorted(section_pages[hand].items()):
            if len(ids) < 2:
                singleton_sections[hand].append((section, sorted(ids)))
            else:
                eligible_counts[hand] += len(ids)
    if eligible_counts != EXPECTED_ELIGIBLE:
        raise RuntimeError(f"STOP: eligible-page counts mismatch: {eligible_counts}")
    if singleton_sections != EXPECTED_SINGLETONS:
        raise RuntimeError(f"STOP: singleton-section register mismatch: {singleton_sections}")

    page_words = defaultdict(list)
    for line in zraw.decode("utf-8").splitlines():
        m = re.match(r"^<([^,>]+),([^>]+)>\\s*(.*)", line)
        if not m:
            continue
        locus, row_type, body = m.groups()
        if row_type not in ("@P0", "+P0"):
            continue
        words = clean_voynich_words(body)
        if len(words) < 4:
            continue
        page_words[locus.split(".")[0]].extend(words)

    pages = {}
    for page, section in page_map.items():
        hand = page_hand.get(page, "UNKNOWN")
        if hand not in ("A", "B"):
            continue
        words = page_words.get(page, [])
        if not words:
            raise RuntimeError(f"STOP: no valid words for classified page: {page}")
        pages[page] = {"hand": hand, "section": section, "words": words}

    section_counts = {h: {sec: len(ids) for sec, ids in sorted(section_pages[h].items())}
                      for h in ("A", "B")}
    register = {
        "assigned_page_counts": actual_totals,
        "eligible_pages_for_pair_metrics": eligible_counts,
        "singleton_sections_excluded_from_pair_metrics": singleton_sections,
        "section_page_counts": section_counts,
        "unknown_pages": sorted(pg for pg in page_map if page_hand.get(pg, "UNKNOWN") == "UNKNOWN"),
    }
    return pages, register

