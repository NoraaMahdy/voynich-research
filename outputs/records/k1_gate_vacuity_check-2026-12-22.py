#!/usr/bin/env python3
# k1_gate_vacuity_check.py -- 2026-12-22
# Purpose: show that K1 candidate 2 ("closed-position-only coverage") cannot fail
# on the positive-control record, i.e. it is not a test of anything.
# Reads only the positive-control record. Touches no manuscript data.
import csv, collections, random, sys

PATH = sys.argv[1] if len(sys.argv) > 1 else "positive-control-record-20261221-c3664058.csv"

rows = [[x.strip() for x in r] for r in csv.reader(open(PATH, encoding="utf-8"))]
rows = [r for r in rows if any(r)][1:]          # drop header / blank lines

def inventory80(values):
    c = collections.Counter(values); tot = sum(c.values()); cum = 0; keep = []
    for v, n in sorted(c.items(), key=lambda kv: (-kv[1], kv[0])):
        keep.append(v); cum += n
        if cum / tot >= 0.80:
            break
    return keep

def score(learn, sel):
    lens = collections.Counter(len(r) for r in learn)
    best = max(lens.values()); Ls = min(l for l, c in lens.items() if c == best)
    inv = {p: inventory80([r[p] for r in learn if len(r) == Ls]) for p in range(Ls)}
    closed = [p for p in inv if len(inv[p]) <= 30]
    N = D = 0
    for r in sel:
        for p in closed:
            D += 1
            if p < len(r) and r[p] in inv[p]:
                N += 1
    return Ls, closed, inv, N, D

print("file:", PATH, "| rows:", len(rows))
for p in range(len(rows[0])):
    c = collections.Counter(r[p] for r in rows)
    print(f"  position {p+1}: distinct={len(c)}  top={c.most_common(3)}")

print("\n-- split sensitivity (238 learn / 102 selection, as in the recorded run) --")
Ls, closed, inv, N, D = score(rows[:238], rows[238:340])
print(f"  ordered split      L*={Ls} closed={[p+1 for p in closed]} "
      f"inventory_sizes={[len(inv[p]) for p in closed]} -> {N}/{D} = {N/D:.6f}")
for seed in (1, 7, 42, 12345):
    rr = rows[:]; random.Random(seed).shuffle(rr)
    Ls, closed, inv, N, D = score(rr[:238], rr[238:340])
    print(f"  shuffled seed={seed:<5} L*={Ls} closed={[p+1 for p in closed]} "
          f"inventory_sizes={[len(inv[p]) for p in closed]} -> {N}/{D} = {N/D:.6f}")

print("\n-- why it cannot fail --")
for p in closed:
    vals = collections.Counter(r[p] for r in rows)
    tot = sum(vals.values()); run = 0; need = 0
    for v, n in sorted(vals.items(), key=lambda kv: (-kv[1], kv[0])):
        run += n; need += 1
        if run / tot >= 0.80:
            break
    print(f"  position {p+1}: {len(vals)} distinct values; the 80% prefix needs {need} of them "
          f"-> inventory80 covers {need}/{len(vals)} of the value set")
    if need == len(vals):
        print(f"    => inventory80 = the ENTIRE value set. Every row matches by construction. "
              f"Score = 1.0 regardless of split.")
