#!/usr/bin/env python3
# k1_probe.py -- READ-ONLY. Applies the frozen BPS-1 cleaning (package text) and the 4-word line rule to the two
# numeric calibration sources. Touches no manuscript data. Usage: python3 k1_probe.py DIR
import sys, os, re, json, collections
D = sys.argv[1] if len(sys.argv) > 1 else "."
pk = json.load(open(os.path.join(D, "bps1-package.json")))
ns = {"re": re, "LIG": ("cth", "ckh", "cph", "cfh", "ch", "sh")}; exec(pk["cleaning_function_text"], ns)
for name in ("numeric-table.txt", "numeric-ledger.txt"):
    lines = open(os.path.join(D, name), encoding="utf-8").read().splitlines()
    W = [ns["clean_words"](l) for l in lines]; kept = [w for w in W if len(w) >= 4]
    print("%s: raw lines %d | words per line after cleaning: %s | lines with >=4 words (kept): %d | words in kept lines: %d"
          % (name, len(lines), dict(collections.Counter(len(w) for w in W)), len(kept), sum(len(w) for w in kept)))
    print("  distinct cleaned words over all lines:", sorted({x for w in W for x in w}))
print("rules_json numbers rule:", json.loads(pk["rules_json"])["numbers"])
 
