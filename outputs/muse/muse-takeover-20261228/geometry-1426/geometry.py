#!/usr/bin/env python3
import csv, json, hashlib, pathlib
base = pathlib.Path(__file__).parent
inp = base / "inputs" / "pairs-final-0711.csv"
rows = list(csv.DictReader(inp.open(newline="")))
named = [r for r in rows if r["a_label"] != "NC" and r["b_label"] != "NC"]

def feats(r):
    ax0, ax1, bx0, bx1 = (float(r[k]) for k in ("a_x0", "a_x1", "b_x0", "b_x1"))
    aw, bw = ax1 - ax0, bx1 - bx0
    ac, bc = (ax0 + ax1) / 2, (bx0 + bx1) / 2
    inter = max(0.0, min(ax1, bx1) - max(ax0, bx0))
    union = max(ax1, bx1) - min(ax0, bx0)
    iou = inter / union if union > 0 else 0.0
    return {
        "width_diff_le3": abs(aw - bw) <= 3,
        "centre_diff_le3": abs(ac - bc) <= 3,
        "iou_ge_0p5": iou >= 0.5,
    }

for r in named:
    r["_f"] = feats(r)
    r["_f"]["combined_all3"] = all(r["_f"].values())

def score(subset, key):
    agree = [r for r in subset if r["agree"] == "1"]
    disagree = [r for r in subset if r["agree"] != "1"]
    tp = sum(1 for r in agree if r["_f"][key])
    tn = sum(1 for r in disagree if not r["_f"][key])
    tpr = tp / len(agree) if agree else None
    tnr = tn / len(disagree) if disagree else None
    ba = (tpr + tnr) / 2 if tpr is not None and tnr is not None else None
    return {"n": len(subset), "agree": len(agree), "disagree": len(disagree),
            "tp": tp, "tn": tn, "tpr": tpr, "tnr": tnr, "balanced_accuracy": ba}

keys = ["width_diff_le3", "centre_diff_le3", "iou_ge_0p5"]
step1 = {k: score(named, k) for k in keys}
passing = [k for k in keys if step1[k]["balanced_accuracy"] >= 0.65]
verdict1 = "GEOMETRY_FEATURE_PREDICTS" if passing else "GEOMETRY_FEATURES_FAIL"

pages = sorted({r["page"] for r in named})
step2 = {p: {k: score([r for r in named if r["page"] == p], k) for k in keys} for p in pages}
stable = [k for k in passing if all(step2[p][k]["balanced_accuracy"] >= 0.60 for p in pages)]
verdict2 = "GEOMETRY_PAGE_STABLE" if stable else "GEOMETRY_NOT_PAGE_STABLE"

step3 = score(named, "combined_all3")
verdict3 = "GEOMETRY_COMBINED_PREDICTS" if step3["balanced_accuracy"] >= 0.65 else "GEOMETRY_COMBINED_FAIL"

out = {
    "input": "inputs/pairs-final-0711.csv",
    "input_sha256": hashlib.sha256(inp.read_bytes()).hexdigest(),
    "total_pairs": len(rows), "named_pairs": len(named),
    "named_agree": sum(1 for r in named if r["agree"] == "1"),
    "named_disagree": sum(1 for r in named if r["agree"] != "1"),
    "step1": step1, "passing_features": passing, "verdict1": verdict1,
    "step2_by_page": step2, "stable_features": stable, "verdict2": verdict2,
    "step3_combined": step3, "verdict3": verdict3,
}
text = json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
(base / "geometry-1426.json").write_text(text)
(base / "geometry-output-1426.txt").write_text(text)
print(text, end="")
