import csv, json
from collections import defaultdict
from pathlib import Path

base = Path(__file__).parent
rows = list(csv.DictReader(open(base / "inputs/pairs-final-0711.csv", newline="", encoding="utf-8")))
named = [r for r in rows if r["a_label"] != "NC" and r["b_label"] != "NC"]
dis = [r for r in named if r["a_label"] != r["b_label"]]
agr = [r for r in named if r["a_label"] == r["b_label"]]
assert (len(rows), len(named), len(agr), len(dis)) == (662, 304, 115, 189), "BASE_GATE_FAIL"

# Step 1: within-page position effect, median a_idx = 24 locked from previous chain
pages = {}
same_direction = 0
for page in sorted({r["page"] for r in named}):
    low = [r for r in named if r["page"] == page and int(r["a_idx"]) <= 24]
    high = [r for r in named if r["page"] == page and int(r["a_idx"]) > 24]
    rate_low = sum(1 for r in low if r["a_label"] != r["b_label"]) / len(low) if low else None
    rate_high = sum(1 for r in high if r["a_label"] != r["b_label"]) / len(high) if high else None
    direction = rate_low is not None and rate_high is not None and rate_low > rate_high
    same_direction += 1 if direction else 0
    pages[page] = {"low_named": len(low), "low_disagreement_rate": round(rate_low, 4) if rate_low is not None else None,
                   "high_named": len(high), "high_disagreement_rate": round(rate_high, 4) if rate_high is not None else None,
                   "low_worse": direction}
verdict1 = "WITHIN_PAGE_POSITION" if same_direction >= 3 else "PAGE_CONFOUND"

# Step 2: agreement rate per a_label among named pairs
per_label = defaultdict(lambda: [0, 0])
for r in named:
    per_label[r["a_label"]][0] += 1
    per_label[r["a_label"]][1] += 1 if r["a_label"] == r["b_label"] else 0
label_rates = {k: a / t for k, (t, a) in per_label.items()}
spread = max(label_rates.values()) - min(label_rates.values())
verdict2 = "LABEL_HETEROGENEOUS" if spread > 0.30 else "LABEL_UNIFORM"

# Step 3: NC asymmetry over all pairs
a_nc_b_named = sum(1 for r in rows if r["a_label"] == "NC" and r["b_label"] != "NC")
a_named_b_nc = sum(1 for r in rows if r["a_label"] != "NC" and r["b_label"] == "NC")
both_nc = sum(1 for r in rows if r["a_label"] == "NC" and r["b_label"] == "NC")
asym = abs(a_nc_b_named - a_named_b_nc) / (a_nc_b_named + a_named_b_nc)
verdict3 = "NC_ASYMMETRIC" if asym > 0.20 else "NC_SYMMETRIC"

out = {
    "rows_total": len(rows), "named": len(named), "agreement": len(agr), "disagreement": len(dis),
    "step1": {"median_a_idx_locked": 24, "pages": pages, "pages_low_worse": same_direction,
              "pages_total": len(pages), "verdict": verdict1},
    "step2": {"labels": {k: {"named": t, "agreement": a, "agreement_rate": round(a / t, 4)}
                         for k, (t, a) in sorted(per_label.items())},
              "max_rate": round(max(label_rates.values()), 4), "min_rate": round(min(label_rates.values()), 4),
              "spread": round(spread, 4), "verdict": verdict2},
    "step3": {"a_nc_b_named": a_nc_b_named, "a_named_b_nc": a_named_b_nc, "both_nc": both_nc,
              "asymmetry_ratio": round(asym, 4), "verdict": verdict3},
}
text = json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
print(text, end="")
(base / "position-0826.json").write_text(text, encoding="utf-8")
