#!/usr/bin/env python3
"""H6-b page-label permutation test. Standard library only."""
from __future__ import annotations
import csv
import hashlib
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
SEED = 20261225
N_PERM = 1000
THRESHOLD = 0.05
ZL_SHA256 = "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"
MAP_SHA256 = "937b22e8e51334b6e9b95be6c4b9324cdc7b166859eb409ccb0fcb106d85833d"
SPLIT_SHA256 = "58877402e3b20cf9f097e808b946a7fb58cbfaf3ee84584837dbb2f82dd4507b"
SPLIT_SIZE = 78486
SPLIT_LINES = 983
SPLIT_SELECTION_ENTRIES = 934
EXPECTED_MAP_PAGES = 227
QUIJOTE_GIT_BLOB = "e162c5cedfeb6818471523efe6bdac5c35396cb7"

EXPECTED_TOTALS = {"A": 107, "B": 78, "UNKNOWN": 42}
EXPECTED_ELIGIBLE = {"A": 106, "B": 78}
EXPECTED_SINGLETONS = {"A": [("text-only", ["f1r"])], "B": []}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git_blob_sha1(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def tokenize_voynich_line(body: str) -> list[str]:
    # Literal implementation of the locked H6-b input tokenizer.
    b = re.sub(r"<[^>]*>", "", body)
    b = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", b)
    b = re.sub(r"[{}]", "", b)
    raw = [w for w in re.split(r"[.,\s]+", b) if w and "?" not in w]
    if len(raw) < 2:
        return []
    return [clean for w in raw if (clean := re.sub(r"[^a-z]", "", w))]


def bar5_units(word: str) -> list[str]:
    units = []
    i = 0
    pairs = {"ch", "sh", "ee", "ii"}
    while i < len(word):
        pair = word[i:i + 2]
        if pair in pairs:
            units.append(pair)
            i += 2
        else:
            units.append(word[i])
            i += 1
    return units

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
    split_lines = len(sraw.decode("utf-8-sig").splitlines())
    selection_entries = 0
    with spath.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if row.get("row_type") != "SELECTION_ENTRY":
                continue
            selection_entries += 1
            page = row.get("locus", "").split(".", 1)[0]
            currier = row.get("currier", "").strip()
            if page and currier:
                votes[page][currier] += 1
    if split_lines != SPLIT_LINES or selection_entries != SPLIT_SELECTION_ENTRIES:
        raise RuntimeError(f"STOP: split-table line/entry counts mismatch: {split_lines}/{selection_entries}")

    page_hand = {}
    for page, tally in votes.items():
        highest = max(tally.values())
        winners = [label for label, count in tally.items() if count == highest]
        page_hand[page] = winners[0] if len(winners) == 1 and winners[0] in ("A", "B") else "UNKNOWN"

    page_map = {}
    with mpath.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            page_map[row["page"]] = row["section"]

    if len(page_map) != EXPECTED_MAP_PAGES:
        raise RuntimeError(f"STOP: section-map page count mismatch: {len(page_map)}")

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
    accepted_lines = 0
    total_words = 0
    total_units = 0
    distinct_units = set()
    for line in zraw.decode("utf-8").splitlines():
        m = re.match(r"^<([^,>]+),([^>]+)>\s*(.*)", line)
        if not m:
            continue
        locus, row_type, body = m.groups()
        if "P" not in row_type:
            continue
        words = tokenize_voynich_line(body)
        if not words:
            continue
        accepted_lines += 1
        total_words += len(words)
        page = locus.split(".")[0]
        for word in words:
            units = bar5_units(word)
            total_units += len(units)
            distinct_units.update(units)
        if page_hand.get(page, "UNKNOWN") in ("A", "B"):
            page_words[page].extend(words)

    input_gate = {
        "accepted_lines": accepted_lines,
        "words": total_words,
        "bar5_units": total_units,
        "distinct_bar5_units": len(distinct_units),
        "bar5_alphabet": sorted(distinct_units),
        "expected": {
            "accepted_lines": 4103,
            "words": 34190,
            "bar5_units": 151251,
            "distinct_bar5_units": 29,
        },
    }
    expected_gate = input_gate["expected"]
    actual_gate = {key: input_gate[key] for key in expected_gate}
    if actual_gate != expected_gate:
        differences = {
            key: {"expected": expected_gate[key], "actual": actual_gate[key],
                  "difference": actual_gate[key] - expected_gate[key]}
            for key in expected_gate if actual_gate[key] != expected_gate[key]
        }
        raise RuntimeError(
            "STOP: four-value input gate mismatch before positive control or any "
            "WJ/Jaccard calculation: " +
            json.dumps({"input_gate": input_gate, "differences": differences},
                       ensure_ascii=False, sort_keys=True)
        )

    token_audit = {
        "accepted_lines": accepted_lines,
        "final_tokens_after_cleaning": total_words,
        "bar5_units": total_units,
        "distinct_bar5_units": len(distinct_units),
        "bar5_alphabet": sorted(distinct_units),
    }
    pages = {}
    for page, section in page_map.items():
        hand = page_hand.get(page, "UNKNOWN")
        if hand not in ("A", "B"):
            continue
        words = page_words.get(page, [])
        if not words:
            raise RuntimeError(f"STOP: no valid words for classified page: {page}")
        pages[page] = {"hand": hand, "section": section, "words": words}

    section_counts = {
        h: {sec: len(ids) for sec, ids in sorted(section_pages[h].items())}
        for h in ("A", "B")
    }
    register = {
        "assigned_page_counts": actual_totals,
        "eligible_pages_for_pair_metrics": eligible_counts,
        "singleton_sections_excluded_from_pair_metrics": singleton_sections,
        "section_page_counts": section_counts,
        "unknown_pages": sorted(pg for pg in page_map
                                 if page_hand.get(pg, "UNKNOWN") == "UNKNOWN"),
    }
    register["token_audit"] = token_audit
    register["input_gate"] = input_gate
    return pages, register


def split_quijote(text: str) -> tuple[list[dict], dict]:
    heading = re.compile(r"(?i)^\s*capítulo\s+(?:primero|[ivxlcdm]+)\.\s*.*$")
    lines = text.splitlines()
    starts = [i for i, line in enumerate(lines) if heading.match(line)]
    if len(starts) < 3:
        raise RuntimeError("STOP: fewer than three original Quijote chapter headings")
    starts.append(len(lines))
    pages = []
    counts = {}
    for n, (a, b) in enumerate(zip(starts, starts[1:]), 1):
        body = "\n".join(lines[a + 1:b])
        words = re.findall(r"[^\W\d_]+", body.lower(), flags=re.UNICODE)
        chunks = [words[i:i + 200] for i in range(0, len(words), 200)]
        if chunks and len(chunks[-1]) < 100:
            chunks.pop()
        if len(chunks) < 2:
            raise RuntimeError(
                f"STOP: original chapter {n} has fewer than two 200-word units: {len(chunks)}"
            )
        label = f"chapter-{n:03d}"
        counts[label] = len(chunks)
        for j, chunk in enumerate(chunks):
            pages.append({"id": f"{label}-unit-{j+1:03d}",
                          "section": label, "words": chunk})
    return pages, counts


def build_vectors(pages: list[dict]):
    vectors = []
    for page in pages:
        counts = Counter(page["words"])
        total = sum(counts.values())
        vectors.append((page["section"], counts, total, set(counts)))
    return vectors


def pair_matrices(vectors):
    n = len(vectors)
    wj = [[0.0] * n for _ in range(n)]
    jac = [[0.0] * n for _ in range(n)]
    for i in range(n):
        ci, ni, si = vectors[i][1], vectors[i][2], vectors[i][3]
        for j in range(i):
            cj, nj, sj = vectors[j][1], vectors[j][2], vectors[j][3]
            keys = ci.keys() | cj.keys()
            inter = sum(min(ci.get(k, 0) / ni, cj.get(k, 0) / nj) for k in keys)
            union = sum(max(ci.get(k, 0) / ni, cj.get(k, 0) / nj) for k in keys)
            wj[i][j] = wj[j][i] = inter / union if union else 0.0
            size = len(si | sj)
            jac[i][j] = jac[j][i] = len(si & sj) / size if size else 0.0
    return wj, jac


def aggregate(matrix, labels):
    total = 0.0
    pairs = 0
    for i in range(len(labels)):
        for j in range(i):
            if labels[i] == labels[j]:
                total += matrix[i][j]
                pairs += 1
    if pairs == 0:
        raise RuntimeError("STOP: no within-section page pairs")
    return total / pairs


def stream_u64(seed: int, hand: str, rep: int, counter: int) -> int:
    msg = f"{seed}|{hand}|{rep}|{counter}".encode("ascii")
    return int.from_bytes(hashlib.sha256(msg).digest()[:8], "big")


def rand_below(n: int, seed: int, hand: str, rep: int, counter: int):
    space = 1 << 64
    limit = (space // n) * n
    while True:
        value = stream_u64(seed, hand, rep, counter)
        counter += 1
        if value < limit:
            return value % n, counter


def shuffle_labels(labels, seed, hand, rep):
    shuffled = list(labels)
    counter = 0
    for i in range(len(shuffled) - 1, 0, -1):
        j, counter = rand_below(i + 1, seed, hand, rep, counter)
        shuffled[i], shuffled[j] = shuffled[j], shuffled[i]
    return shuffled


def quantile(values, q):
    xs = sorted(values)
    return xs[max(0, min(len(xs) - 1, math.ceil(q * len(xs)) - 1))]


def evaluate(pages, stream_key):
    vectors = build_vectors(pages)
    wj_matrix, jac_matrix = pair_matrices(vectors)
    labels = [v[0] for v in vectors]
    observed = {"WJ": aggregate(wj_matrix, labels),
                "Jaccard": aggregate(jac_matrix, labels)}
    null = {"WJ": [], "Jaccard": []}
    for rep in range(1, N_PERM + 1):
        shuffled = shuffle_labels(labels, SEED, stream_key, rep)
        null["WJ"].append(aggregate(wj_matrix, shuffled))
        null["Jaccard"].append(aggregate(jac_matrix, shuffled))
    stats = {}
    for metric, values in null.items():
        p_upper = (1 + sum(x >= observed[metric] for x in values)) / (N_PERM + 1)
        stats[metric] = {
            "observed": observed[metric],
            "null_median": quantile(values, 0.5),
            "null_p95": quantile(values, 0.95),
            "p_upper": p_upper,
            "rank_percentile": 100.0 * sum(x <= observed[metric] for x in values) / N_PERM,
            "null_min": min(values),
            "null_max": max(values),
        }
    return stats, null


def write_json(path: Path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
                    encoding="utf-8", newline="\n")


def main():
    # Run the four-value input gate before any control or manuscript calculation.
    pages, register = load_manuscript_pages()

    # Run the positive control before calculating any manuscript pairwise statistic.
    qpath = ROOT / "corpora/es_quijote.txt"
    qraw = qpath.read_bytes()
    if git_blob_sha1(qraw) != QUIJOTE_GIT_BLOB:
        raise RuntimeError("STOP: Don Quijote positive-control Git blob SHA mismatch")
    qpages, qcounts = split_quijote(qraw.decode("utf-8"))
    qstats, _ = evaluate(qpages, "POSITIVE-CONTROL")
    qpass = (qstats["WJ"]["p_upper"] <= THRESHOLD and
             qstats["Jaccard"]["observed"] > qstats["Jaccard"]["null_median"])
    qresult = {
        "protocol": "H6-b",
        "control": "Don Quijote, one book, original chapter boundaries",
        "source_git_blob_sha1": QUIJOTE_GIT_BLOB,
        "unit_size_words": 200,
        "discard_tail_below_words": 100,
        "seed": SEED,
        "permutations": N_PERM,
        "chapter_unit_counts": qcounts,
        "total_units": len(qpages),
        "statistics": qstats,
        "pass": qpass,
    }
    write_json(OUT / "positive-control.json", qresult)
    (OUT / "positive-control.log").write_text(
        f"positive_control_pass={qpass}\nunits={len(qpages)}\nchapters={len(qcounts)}\n",
        encoding="utf-8", newline="\n")
    if not qpass:
        raise RuntimeError("STOP: positive control failed; no manuscript WJ/Jaccard calculated")

    result = {
        "protocol": "H6-b",
        "input_sha256": {
            "ZL3b-n.txt": ZL_SHA256,
            "section-map-pages.csv": MAP_SHA256,
            "records-split-ab-table.csv": SPLIT_SHA256,
        },
        "seed": SEED,
        "permutations_per_hand": N_PERM,
        "page_register": register,
        "page_counts_by_hand_and_section": register["section_page_counts"],
        "positive_control": qresult,
        "hands": {},
    }
    all_null = {}
    for hand in ("A", "B"):
        hand_pages = [{"id": pid, **page} for pid, page in pages.items()
                      if page["hand"] == hand]
        stats, null = evaluate(hand_pages, hand)
        result["hands"][hand] = stats
        all_null[hand] = null
    result["decision"] = {
        "WJ_pass_A_and_B": all(
            result["hands"][h]["WJ"]["p_upper"] <= THRESHOLD for h in ("A", "B")
        ),
        "Jaccard_positive_A_and_B": all(
            result["hands"][h]["Jaccard"]["observed"] >
            result["hands"][h]["Jaccard"]["null_median"] for h in ("A", "B")
        ),
    }
    write_json(OUT / "result.json", result)
    with (OUT / "permutations.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["hand", "replicate", "WJ", "Jaccard"])
        for hand in ("A", "B"):
            for i in range(N_PERM):
                writer.writerow([
                    hand, i + 1,
                    format(all_null[hand]["WJ"][i], ".17g"),
                    format(all_null[hand]["Jaccard"][i], ".17g"),
                ])
    report = [
        "# H6-b result", "", "Positive control passed.", "",
        "| Hand | Metric | Observed | Null median | Null p95 | p upper |",
        "|---|---|---:|---:|---:|---:|",
    ]
    for hand in ("A", "B"):
        for metric in ("WJ", "Jaccard"):
            stat = result["hands"][hand][metric]
            report.append(
                f"| {hand} | {metric} | {stat['observed']:.8f} | "
                f"{stat['null_median']:.8f} | {stat['null_p95']:.8f} | "
                f"{stat['p_upper']:.6f} |"
            )
    (OUT / "report.md").write_text("\n".join(report) + "\n",
                                   encoding="utf-8", newline="\n")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(2)
