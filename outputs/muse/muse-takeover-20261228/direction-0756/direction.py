import csv, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path

base = Path(__file__).parent
rows = list(csv.DictReader(open(base / "inputs/pairs-final-0711.csv", newline="", encoding="utf-8")))
named = [r for r in rows if r["a_label"] != "NC" and r["b_label"] != "NC"]
dis = [r for r in named if r["a_label"] != r["b_label"]]
agr = [r for r in named if r["a_label"] == r["b_label"]]

# Step 1: direction for top-3 unordered confusion pairs (locked in CHAIN)
top3 = [("9", "c"), ("c", "o"), ("9", "o")]
step1 = {}
for x, y in top3:
    fwd = sum(1 for r in dis if r["a_label"] == x and r["b_label"] == y)
    rev = sum(1 for r in dis if r["a_label"] == y and r["b_label"] == x)
    total = fwd + rev
    dom = max(fwd, rev) / total if total else 0.0
    step1[f"{x}|{y}"] = {"a_to_b": fwd, "b_to_a": rev, "total": total,
                         "dominant_share": round(dom, 4),
                         "verdict": "DIRECTIONAL_SHIFT" if dom > 0.75 else "NO_DIRECTIONAL_SHIFT"}
verdict1 = "DIRECTIONAL_SHIFT" if any(v["dominant_share"] > 0.75 for v in step1.values()) else "NO_DIRECTIONAL_SHIFT"

# Step 2: width A median, disagreement vs named agreement
w_dis = [int(r["a_x1"]) - int(r["a_x0"]) for r in dis]
w_agr = [int(r["a_x1"]) - int(r["a_x0"]) for r in agr]
med_dis, med_agr = statistics.median(w_dis), statistics.median(w_agr)
rel = abs(med_dis - med_agr) / med_agr if med_agr else 0.0
verdict2 = "WIDTH_LINKED" if rel > 0.20 else "NOT_WIDTH_LINKED"

# Step 3: line concentration over all (page,line) in file
lines = sorted({(r["page"], r["line"]) for r in rows})
per_line = Counter((r["page"], r["line"]) for r in dis)
k = math.ceil(0.20 * len(lines))
topk = sorted(per_line.values(), reverse=True)[:k]
share = sum(topk) / len(dis) if dis else 0.0
verdict3 = "LINE_CONCENTRATED" if share > 0.50 else "LINE_DIFFUSE"

out = {
    "rows_total": len(rows), "named": len(named),
    "disagreement": len(dis), "agreement": len(agr),
    "step1_pairs": step1, "step1_verdict": verdict1,
    "step2": {"median_width_disagreement": med_dis, "median_width_agreement": med_agr,
              "relative_median_difference": round(rel, 4), "verdict": verdict2},
    "step3": {"lines_total": len(lines), "lines_with_disagreement": len(per_line),
              "top20pct_line_count": k, "top20pct_disagreements": sum(topk),
              "top20pct_share": round(share, 4), "verdict": verdict3,
              "top_lines": [[f"{p}:{l}", c] for (p, l), c in per_line.most_common(10)]},
}
print(json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True))
(base / "direction-0756.json").write_text(json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
