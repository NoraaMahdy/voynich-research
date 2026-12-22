#!/usr/bin/env python3
"""Word position in line vs word class. Stdlib only. Definitions in lock.md."""
import csv, json, random, re
from collections import Counter, defaultdict
from pathlib import Path

ZL = Path.home() / "workspace/voynich/test13/ZL3b-n.txt"
OUT = Path(__file__).parent
LIG = ("cth", "ckh", "cph", "cfh", "ch", "sh")
DIGITS = {"o": 6, "y": 5, "e": 4, "ch": 3, "i": 2, "a": 1, "d": 0}
CLASSES = ["0", "1", "2", "3", "4", "5", "6", "X"]
SHUFFLES, SEED = 200, 20261222

def units(w):
    out, i = [], 0
    while i < len(w):
        for g in LIG:
            if w.startswith(g, i):
                out.append(g); i += len(g); break
        else:
            out.append(w[i]); i += 1
    return out

def word_class(w):
    digits, prev_sep = 0, False
    for u in units(w):
        if u in DIGITS:
            digits += 1; prev_sep = False
        else:
            if prev_sep:
                return "X"
            prev_sep = True
    if digits == 0 or digits > 8:
        return "X"
    return str(min(digits, 6))

def parse():
    page = {}
    lines = []  # (section, currier, [classes])
    excluded_pages = 0
    cur = None
    for raw in ZL.read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.match(r"^<([^>,]+)>\s*<!\s*(.*)>", raw)
        if m:
            hdr = dict(re.findall(r"\$(\w)=(\S+)", m.group(2)))
            cur = (hdr.get("I", "?"), hdr.get("L"))
            if cur[1] not in ("A", "B"):
                excluded_pages += 1
            continue
        m = re.match(r"^<([^>]+)>\s*(.*)$", raw)
        if not m or cur is None or cur[1] not in ("A", "B"):
            continue
        tag, body = m.groups()
        locus, _, ltype = tag.partition(",")
        if ltype.strip() not in ("@P0", "+P0"):
            continue
        body = re.sub(r"<[^>]*>|\[[^\]]*\]|\{[^}]*\}", "", body)
        toks = [t for t in re.split(r"[.,;=]", body) if t]
        toks = [t for t in toks if len(units(t)) >= 2]
        if toks:
            lines.append((cur[0], cur[1], [word_class(t) for t in toks]))
    return lines, excluded_pages

def chi2(table):
    rows = [sum(r.values()) for r in table]
    cols = {c: sum(r[c] for r in table) for c in CLASSES}
    n = sum(rows)
    if n == 0:
        return 0.0
    s = 0.0
    for r, rt in zip(table, rows):
        for c in CLASSES:
            e = rt * cols[c] / n
            if e > 0:
                s += (r[c] - e) ** 2 / e
    return s

def stat(group_lines, rng=None):
    table = [Counter() for _ in range(4)]
    for classes in group_lines:
        cs = list(classes)
        if rng is not None:
            rng.shuffle(cs)
        L = len(cs)
        for i, c in enumerate(cs):
            table[min(3, 4 * i // L)][c] += 1
    return chi2(table), table

def main():
    lines, excluded = parse()
    groups = defaultdict(list)
    for sec, cur, classes in lines:
        groups[(sec, cur)].append(classes)
        groups[("ALL", cur)].append(classes)
    rng = random.Random(SEED)
    rows = []
    for (sec, cur) in sorted(groups):
        gl = groups[(sec, cur)]
        obs, table = stat(gl)
        sh = sorted(stat(gl, rng)[0] for _ in range(SHUFFLES))
        p95 = sh[int(0.95 * SHUFFLES) - 1]
        rows.append({
            "section": sec, "currier": cur, "lines": len(gl),
            "words": sum(len(x) for x in gl),
            "chi2_observed": obs, "shuffle_mean": sum(sh) / len(sh),
            "shuffle_p95": p95, "shuffle_max": sh[-1],
            "above_p95": obs > p95,
            "quartile_table": [{c: table[q][c] for c in CLASSES} for q in range(4)],
        })
    # first/middle/last descriptive per Currier
    fml = {}
    for cur in ("A", "B"):
        t = {k: Counter() for k in ("first", "middle", "last")}
        for sec, c2, classes in lines:
            if c2 != cur or not classes:
                continue
            t["first"][classes[0]] += 1
            t["last"][classes[-1]] += 1
            for c in classes[1:-1]:
                t["middle"][c] += 1
        fml[cur] = {k: {c: t[k][c] for c in CLASSES} for k in t}
    summary = {"excluded_pages_no_L": excluded, "total_lines": len(lines),
               "total_words": sum(len(c) for _, _, c in lines),
               "rows": rows, "first_middle_last": fml}
    (OUT / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    with open(OUT / "raw_results.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["section", "currier", "lines", "words", "chi2_observed",
                    "shuffle_mean", "shuffle_p95", "shuffle_max", "above_p95"])
        for r in rows:
            w.writerow([r["section"], r["currier"], r["lines"], r["words"],
                        r["chi2_observed"], r["shuffle_mean"], r["shuffle_p95"],
                        r["shuffle_max"], r["above_p95"]])
    for r in rows:
        print(r["section"], r["currier"], "lines", r["lines"], "words", r["words"],
              "chi2", round(r["chi2_observed"], 3), "p95", round(r["shuffle_p95"], 3),
              "above_p95", r["above_p95"])
    print("excluded_pages_no_L", excluded, "total_lines", len(lines),
          "total_words", summary["total_words"])

if __name__ == "__main__":
    main()
