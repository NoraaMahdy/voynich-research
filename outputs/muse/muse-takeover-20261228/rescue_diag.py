#!/usr/bin/env python3
"""CHAIN-20261228-0411: optimistic class-merging bound + simple boundary rule check.
Reads only existing files in this directory. Criteria locked in CHAIN-20261228-0411.md.
"""
import csv, hashlib, json, statistics
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXPECTED = {
    "agreement-pairs-20261228-0356.csv": "7f37af1bf3c69fcbb6b91abc96fe7eeacadd64251f291450ddfcd08a14b59172",
    "letters.csv": "7f34813d315260e268548cc4649de4a96d3db11e85dbcf483fad44addd54ad7e",
    "letters-b.csv": "a8a422d943dbb633cd9479649eb7d064366252a8eb0c189c07cdf4c1fc43158f",
}

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def rows(name):
    with open(HERE / name, newline="") as f:
        return list(csv.DictReader(f))

out = {"hashes": {}, "step1": {}, "step2": {}, "step3": {}}
for name, exp in EXPECTED.items():
    got = sha(HERE / name)
    out["hashes"][name] = {"expected": exp, "got": got, "match": got == exp}
if not all(v["match"] for v in out["hashes"].values()):
    out["verdict"] = "KILLED_HASH_MISMATCH"
    print(json.dumps(out, indent=2, sort_keys=True)); raise SystemExit(1)

pairs = rows("agreement-pairs-20261228-0356.csv")
named = [p for p in pairs if p["a_label"] != "NC" and p["b_label"] != "NC"]
agree = [p for p in named if p["a_label"] == p["b_label"]]
out["step1"] = {"pairs": len(pairs), "both_named": len(named), "agree_named": len(agree),
                "conditional_agreement": len(agree) / len(named)}
if not (len(pairs) == 756 and len(named) == 469 and len(agree) == 109):
    out["verdict"] = "KILLED_COUNT_MISMATCH"
    print(json.dumps(out, indent=2, sort_keys=True)); raise SystemExit(1)

# Step 2: greedy in-sample merging of largest unordered confusion pairs (union-find).
conf = Counter()
for p in named:
    if p["a_label"] != p["b_label"]:
        conf[tuple(sorted((p["a_label"], p["b_label"])))] += 1
ranked = sorted(conf.items(), key=lambda kv: (-kv[1], kv[0]))
out["step2"]["top_confusions"] = [{"pair": list(k), "n": v} for k, v in ranked[:10]]

parent = {}
def find(x):
    parent.setdefault(x, x)
    while parent[x] != x:
        parent[x] = parent[parent[x]]; x = parent[x]
    return x
def union(a, b):
    ra, rb = find(a), find(b)
    if ra != rb: parent[rb] = ra

merges = []
results = {}
for k in range(1, 6):
    (a, b), n = ranked[k - 1]
    union(a, b); merges.append({"k": k, "pair": [a, b], "confusions": n})
    if k in (1, 2, 3, 5):
        ok = sum(1 for p in named if find(p["a_label"]) == find(p["b_label"]))
        results[str(k)] = {"agree_after_merge": ok, "conditional_agreement": ok / len(named)}
out["step2"]["merges"] = merges
out["step2"]["by_k"] = results
labels = sorted({p["a_label"] for p in named} | {p["b_label"] for p in named})
out["step2"]["classes_before"] = len(labels)
out["step2"]["classes_after_k5"] = len({find(x) for x in labels})
k5 = results["5"]["conditional_agreement"]
out["step2"]["verdict"] = ("MERGE_RESCUE_DEAD" if k5 < 0.40 else
                           "MERGE_CANDIDATE_NEEDS_FRESH_CHECK" if k5 >= 0.60 else "UNRESOLVED")

# Step 3: unmatched vs matched width / NC share per reader.
def reader_stats(fname, idx_key):
    marks = rows(fname)
    matched_keys = {(p["page"], int(p["line"]), int(p[idx_key])) for p in pairs}
    matched, unmatched = [], []
    for m in marks:
        key = (m["page"], int(m["line"]), int(m["idx"]))
        (matched if key in matched_keys else unmatched).append(m)
    def summ(ms):
        widths = [int(m["x1"]) - int(m["x0"]) for m in ms]
        nc = sum(1 for m in ms if m["label"] == "NC")
        return {"n": len(ms), "median_width": statistics.median(widths) if widths else None,
                "nc": nc, "nc_share": nc / len(ms) if ms else None}
    sm, su = summ(matched), summ(unmatched)
    return {"matched": sm, "unmatched": su,
            "width_ratio_unmatched_over_matched": su["median_width"] / sm["median_width"],
            "nc_share_diff_pp": 100 * (su["nc_share"] - sm["nc_share"])}

out["step3"]["A"] = reader_stats("letters.csv", "a_idx")
out["step3"]["B"] = reader_stats("letters-b.csv", "b_idx")
target = any(out["step3"][r]["width_ratio_unmatched_over_matched"] < 0.60
             or abs(out["step3"][r]["nc_share_diff_pp"]) >= 20 for r in "AB")
no_simple = all(out["step3"][r]["width_ratio_unmatched_over_matched"] >= 0.85
                and abs(out["step3"][r]["nc_share_diff_pp"]) < 20 for r in "AB")
out["step3"]["verdict"] = ("BOUNDARY_TARGET_FOUND" if target else
                           "NO_SIMPLE_WIDTH_NC_RULE" if no_simple else "UNRESOLVED")
out["verdict"] = out["step2"]["verdict"] + " + " + out["step3"]["verdict"]

text = json.dumps(out, indent=2, sort_keys=True)
(HERE / "rescue-diag-20261228-0411.json").write_text(text + "\n")
print(text)
