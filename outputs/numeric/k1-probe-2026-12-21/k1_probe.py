#!/usr/bin/env python3
# k1_probe.py (v2) -- corrected PROBE TOOL only. Not part of the official run; touches no manuscript data.
# Tokenization as in the official script: table = line.split(); ledger = re.split(r"[,\s]+", line.strip()).
# Units of a token = its own characters, tuple(w). No cleaning function. Inventories as recorded in the official run.
# coverage = parsed / (tokens with >= 1 inventory unit);  parsed = <= 8 digit units, no two separators in a row,
# every separator at an edge or between two digit units.   Usage: python3 k1_probe.py DIR
import sys, os, re, collections
D = sys.argv[1] if len(sys.argv) > 1 else "."
SRC = {
  "numeric-table.txt":  dict(k=7,  rule="additive", inv={"0": 2, "1": 6, "2": 3, "4": 1, "6": 0, "=": 5, "x": 4},
                             split=lambda l: l.split(), expect=(575, 575, 1.000000)),
  "numeric-ledger.txt": dict(k=10, rule="additive", inv={"-": 7, "0": 5, "1": 9, "2": 6, "3": 0, "4": 8, "5": 3, "6": 1, "8": 2, "9": 4},
                             split=lambda l: re.split(r"[,\s]+", l.strip()), expect=(170, 230, 0.739130)),
}
def check(units, inv):
    d = [u in inv for u in units]; nd = sum(d)
    if nd == 0: return None                                   # outside the denominator
    why = []
    if nd > 8: why.append("more than 8 digits")
    if any(not d[i] and not d[i + 1] for i in range(len(d) - 1)): why.append("two separators in a row")
    if any(not d[i] and i not in (0, len(d) - 1) and not (d[i - 1] and d[i + 1]) for i in range(len(d))): why.append("separator not at an edge or between two digits")
    return why
for name, c in SRC.items():
    toks = [w for l in open(os.path.join(D, name), encoding="utf-8").read().splitlines() for w in c["split"](l)]
    den = num = 0; fails = collections.Counter(); ex = {}
    for w in toks:
        r = check(tuple(w), c["inv"])
        if r is None: continue
        den += 1
        if not r: num += 1
        for why in r: fails[why] += 1; ex.setdefault(why, w)
    cov = num / den if den else float("nan"); e = c["expect"]
    print("%s | k=%d %s | inventory %s" % (name, c["k"], c["rule"], " ".join("%s:%d" % kv for kv in sorted(c["inv"].items()))))
    print("  tokens %d | outside the denominator %d | parsed/denominator = %d/%d (%.6f)" % (len(toks), len(toks) - den, num, den, cov))
    print("  expected                                          = %d/%d (%.6f) -> %s" % (e[0], e[1], e[2], "MATCH" if (num, den) == (e[0], e[1]) and abs(cov - e[2]) < 5e-7 else "NO MATCH"))
    print("  failures by reason:", dict(fails), "| first example per reason:", ex)
 
