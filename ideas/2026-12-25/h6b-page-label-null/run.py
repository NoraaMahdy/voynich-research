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
MAP_SHA256 = "937b22e8e51334b6e9b95be6c4b9324cdc7b166859eb409ccb0fcb106d85833d"
QUIJOTE_GIT_BLOB = "e162c5cedfeb6818471523efe6bdac5c35396cb7"

EXPECTED = {
    "A": {"text-only": 1, "herbal": 95, "recipes": 2, "pharmaceutical": 16},
    "B": {"herbal": 32, "text-only": 5, "biological": 19, "cosmological": 4, "recipes": 23},
}

def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def git_blob_sha1(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()

def clean_voynich_words(body: str) -> list[str]:
    b = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", body)
    b = re.sub(r"\{[^}]*\}", "", b)
    b = re.sub(r"<[^>]*>", "", b)
    b = re.sub(r"@\d+;?", "", b)
    b = re.sub(r"\d+", "", b)
    b = re.sub(r"[.,\-]", " ", b)
    b = re.sub(r"""[!?;:'"()\[\]{}%$&*+=_\/\\|~^#]""", "", b)
    return [w for w in b.strip().split() if w]

def load_manuscript_pages() -> tuple[dict[str, dict], dict]:
    zpath = ROOT / "inputs/ZL3b-n.txt"
    mpath = ROOT / "inputs/section-map-pages.csv"
    zraw, mraw = zpath.read_bytes(), mpath.read_bytes()
    if len(zraw) != 411671 or sha256(zraw) != ZL_SHA256:
        raise RuntimeError("STOP: ZL3b-n.txt size/SHA-256 mismatch")
    if sha256(mraw) != MAP_SHA256:
        raise RuntimeError("STOP: section-map-pages.csv SHA-256 mismatch")

    page_meta = {}
    page_words = defaultdict(list)
    for line in zraw.decode("utf-8").splitlines():
        h = re.match(r"^<([^,>]+)>\s*<!\s*(.*?)>", line)
        if h:
            lm = re.search(r"\$L=(\S+)", h.group(2))
            page_meta[h.group(1)] = {"hand": lm.group(1) if lm else "UNKNOWN"}
            continue
        m = re.match(r"^<([^,>]+),([^>]+)>\s*(.*)", line)
        if not m:
            continue
        locus, row_type, body = m.groups()
        if row_type not in ("@P0", "+P0"):
            continue
        words = clean_voynich_words(body)
        if len(words) < 4:
            continue
        page_words[locus.split(".")[0]].extend(words)

    page_map = {}
    for row in csv.DictReader(mraw.decode("utf-8").splitlines()):
        page_map[row["page"]] = row["section"]

    pages = {}
    for page, section in page_map.items():
        meta = page_meta.get(page)
        if not meta:
            raise RuntimeError(f"STOP: page header missing: {page}")
        hand = meta["hand"]
        if hand not in ("A", "B"):
            continue
        words = page_words.get(page, [])
        if not words:
            raise RuntimeError(f"STOP: no valid words for mapped page: {page}")
        pages[page] = {"hand": hand, "section": section, "words": words}

    actual = {h: dict(Counter(p["section"] for p in pages.values() if p["hand"] == h))
              for h in ("A", "B")}
    for h in ("A", "B"):
        if actual[h] != EXPECTED[h]:
            raise RuntimeError(f"STOP: {h} page/section counts mismatch: {actual[h]}")
    return pages, actual

def split_quijote(text: str) -> tuple[list[dict], dict]:
    # Section labels are the original, sequential chapter boundaries.
    heading = re.compile(r"(?i)^\s*capítulo\s+(?:primero|[ivxlcdm]+)\.\s*.*$")
    lines = text.splitlines()
    starts = [i for i, line in enumerate(lines) if heading.match(line)]
    if len(starts) < 3:
        raise RuntimeError("STOP: fewer than three independently headed Quijote chapters")
    starts.append(len(lines))
    pages = []
    counts = {}
    for n, (a, b) in enumerate(zip(starts, starts[1:]), 1):
        body = "\n".join(lines[a + 1:b])
        words = re.findall(r"[^\W\d_]+", body.lower(), flags=re.UNICODE)
        chunks = [words[i:i + 200] for i in range(0, len(words), 200)]
        if chunks and len(chunks[-1]) < 100:
            chunks.pop()
        counts[f"chapter-{n:03d}"] = len(chunks)
        for j, chunk in enumerate(chunks):
            pages.append({"id": f"chapter-{n:03d}-unit-{j+1:03d}",
                          "section": f"chapter-{n:03d}", "words": chunk})
    pages = [p for p in pages if p["words"]]
    counts = {k: v for k, v in counts.items() if v}
    if len(counts) < 3 or any(v < 2 for v in counts.values()):
        raise RuntimeError(f"STOP: positive control chapter-unit counts invalid: {counts}")
    return pages, counts

def build_vectors(pages: list[dict]):
    vectors = []
    for p in pages:
        c = Counter(p["words"])
        n = sum(c.values())
        vectors.append((p["section"], c, n, set(c)))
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
            u = len(si | sj)
            jac[i][j] = jac[j][i] = len(si & sj) / u if u else 0.0
    return wj, jac

def aggregate(matrix, labels):
    sums = 0.0
    pairs = 0
    for i in range(len(labels)):
        for j in range(i):
            if labels[i] == labels[j]:
                sums += matrix[i][j]
                pairs += 1
    if pairs == 0:
        raise RuntimeError("STOP: no within-section page pairs")
    return sums / pairs

def stream_u64(seed: int, hand: str, rep: int, counter: int) -> int:
    msg = f"{seed}|{hand}|{rep}|{counter}".encode("ascii")
    return int.from_bytes(hashlib.sha256(msg).digest()[:8], "big")

def rand_below(n: int, seed: int, hand: str, rep: int, counter: int):
    space = 1 << 64
    limit = (space // n) * n
    while True:
        x = stream_u64(seed, hand, rep, counter)
        counter += 1
        if x < limit:
            return x % n, counter

def shuffle_labels(labels, seed, hand, rep):
    out = list(labels)
    counter = 0
    for i in range(len(out) - 1, 0, -1):
        j, counter = rand_below(i + 1, seed, hand, rep, counter)
        out[i], out[j] = out[j], out[i]
    return out

def quantile(values, q):
    xs = sorted(values)
    return xs[max(0, min(len(xs) - 1, math.ceil(q * len(xs)) - 1))]

def evaluate(pages, hand_key):
    vectors = build_vectors(pages)
    wj_matrix, jac_matrix = pair_matrices(vectors)
    labels = [v[0] for v in vectors]
    observed = {"WJ": aggregate(wj_matrix, labels),
                "Jaccard": aggregate(jac_matrix, labels)}
    null = {"WJ": [], "Jaccard": []}
    for rep in range(1, N_PERM + 1):
        shuffled = shuffle_labels(labels, SEED, hand_key, rep)
        null["WJ"].append(aggregate(wj_matrix, shuffled))
        null["Jaccard"].append(aggregate(jac_matrix, shuffled))
    stats = {}
    for metric in ("WJ", "Jaccard"):
        vals = null[metric]
        p = (1 + sum(x >= observed[metric] for x in vals)) / (N_PERM + 1)
        stats[metric] = {
            "observed": observed[metric],
            "null_median": quantile(vals, 0.5),
            "null_p95": quantile(vals, 0.95),
            "p_upper": p,
            "rank_percentile": 100.0 * sum(x <= observed[metric] for x in vals) / N_PERM,
            "null_min": min(vals),
            "null_max": max(vals),
        }
    return stats, null

def write_json(path: Path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
                    encoding="utf-8", newline="\n")

def main():
    # The positive control is fully evaluated before manuscript pairwise metrics.
    qpath = ROOT / "corpora/es_quijote.txt"
    qraw = qpath.read_bytes()
    if git_blob_sha1(qraw) != QUIJOTE_GIT_BLOB:
        raise RuntimeError("STOP: Don Quijote positive-control Git blob SHA mismatch")
    qpages, qcounts = split_quijote(qraw.decode("utf-8"))
    qstats, qnull = evaluate(qpages, "POSITIVE-CONTROL")
    qpass = (qstats["WJ"]["p_upper"] <= THRESHOLD and
             qstats["Jaccard"]["observed"] > qstats["Jaccard"]["null_median"])
    qresult = {
        "protocol": "H6-b",
        "control": "Don Quijote, original chapter boundaries",
        "source_git_blob_sha1": QUIJOTE_GIT_BLOB,
        "seed": SEED, "permutations": N_PERM,
        "page_units_per_chapter": qcounts,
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

    pages, actual = load_manuscript_pages()
    result = {
        "protocol": "H6-b",
        "input_sha256": {"ZL3b-n.txt": ZL_SHA256, "section-map-pages.csv": MAP_SHA256},
        "seed": SEED, "permutations_per_hand": N_PERM,
        "page_counts_by_hand_and_section": actual,
        "positive_control": qresult,
        "hands": {},
    }
    all_null = {}
    for hand in ("A", "B"):
        hp = [{"id": pid, **p} for pid, p in pages.items() if p["hand"] == hand]
        stats, null = evaluate(hp, hand)
        result["hands"][hand] = stats
        all_null[hand] = null
    result["decision"] = {
        "WJ_pass_A_and_B": all(result["hands"][h]["WJ"]["p_upper"] <= THRESHOLD for h in ("A", "B")),
        "Jaccard_positive_A_and_B": all(result["hands"][h]["Jaccard"]["observed"] >
                                         result["hands"][h]["Jaccard"]["null_median"] for h in ("A", "B")),
    }
    write_json(OUT / "result.json", result)
    with (OUT / "permutations.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["hand", "replicate", "WJ", "Jaccard"])
        for hand in ("A", "B"):
            for i in range(N_PERM):
                w.writerow([hand, i + 1, format(all_null[hand]["WJ"][i], ".17g"),
                            format(all_null[hand]["Jaccard"][i], ".17g")])
    report = ["# H6-b result", "", "Positive control passed.", "",
              "| Hand | Metric | Observed | Null median | Null p95 | p upper |",
              "|---|---|---:|---:|---:|---:|"]
    for hand in ("A", "B"):
        for metric in ("WJ", "Jaccard"):
            s = result["hands"][hand][metric]
            report.append(f"| {hand} | {metric} | {s['observed']:.8f} | {s['null_median']:.8f} | {s['null_p95']:.8f} | {s['p_upper']:.6f} |")
    (OUT / "report.md").write_text("\n".join(report) + "\n", encoding="utf-8", newline="\n")

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(2)
