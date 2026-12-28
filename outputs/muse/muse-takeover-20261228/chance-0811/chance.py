import csv, json, statistics
from collections import Counter, defaultdict
from pathlib import Path

base = Path(__file__).parent
rows = list(csv.DictReader(open(base / "inputs/pairs-final-0711.csv", newline="", encoding="utf-8")))
named = [r for r in rows if r["a_label"] != "NC" and r["b_label"] != "NC"]
dis = [r for r in named if r["a_label"] != r["b_label"]]
agr = [r for r in named if r["a_label"] == r["b_label"]]
assert (len(rows), len(named), len(agr), len(dis)) == (662, 304, 115, 189), "BASE_GATE_FAIL"

# Step 1: expected agreement by chance from marginals
ca, cb = Counter(r["a_label"] for r in named), Counter(r["b_label"] for r in named)
n = len(named)
expected = sum((ca[k] / n) * (cb[k] / n) for k in set(ca) | set(cb))
observed = len(agr) / n
verdict1 = "ABOVE_CHANCE" if observed - expected > 0.10 else "AT_OR_NEAR_CHANCE"

# Step 2: disagreement rate per page among named pairs
per_page = defaultdict(lambda: [0, 0])
for r in named:
    per_page[r["page"]][0] += 1
    per_page[r["page"]][1] += 1 if r["a_label"] != r["b_label"] else 0
rates = {p: d / t for p, (t, d) in per_page.items()}
spread = max(rates.values()) - min(rates.values())
verdict2 = "PAGE_HETEROGENEOUS" if spread > 0.20 else "PAGE_UNIFORM"

# Step 3: disagreement rate by a_idx position vs median
med = statistics.median(int(r["a_idx"]) for r in named)
low = [r for r in named if int(r["a_idx"]) <= med]
high = [r for r in named if int(r["a_idx"]) > med]
rate_low = sum(1 for r in low if r["a_label"] != r["b_label"]) / len(low)
rate_high = sum(1 for r in high if r["a_label"] != r["b_label"]) / len(high)
verdict3 = "POSITION_LINKED" if abs(rate_low - rate_high) > 0.15 else "NOT_POSITION_LINKED"

out = {
    "rows_total": len(rows), "named": n, "agreement": len(agr), "disagreement": len(dis),
    "step1": {"observed_agreement_rate": round(observed, 4),
              "expected_agreement_rate": round(expected, 4),
              "difference": round(observed - expected, 4),
              "labels_a": dict(sorted(ca.items())), "labels_b": dict(sorted(cb.items())),
              "verdict": verdict1},
    "step2": {"pages": {p: {"named": t, "disagreement": d, "rate": round(d / t, 4)}
                        for p, (t, d) in sorted(per_page.items())},
              "max_rate": round(max(rates.values()), 4), "min_rate": round(min(rates.values()), 4),
              "spread": round(spread, 4), "verdict": verdict2},
    "step3": {"median_a_idx": med,
              "at_or_below": {"named": len(low), "disagreement_rate": round(rate_low, 4)},
              "above": {"named": len(high), "disagreement_rate": round(rate_high, 4)},
              "rate_difference": round(abs(rate_low - rate_high), 4), "verdict": verdict3},
}
text = json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
print(text, end="")
(base / "chance-0811.json").write_text(text, encoding="utf-8")
