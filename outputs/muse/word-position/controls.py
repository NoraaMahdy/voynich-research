#!/usr/bin/env python3
"""Length + Dante controls for word-position. Stdlib only. Lock: lock.md controls section."""
import csv, json, random, re, hashlib
from collections import Counter, defaultdict
from pathlib import Path
import importlib.util
spec = importlib.util.spec_from_file_location("run", Path(__file__).parent / "run.py")
run = importlib.util.module_from_spec(spec); spec.loader.exec_module(run)
OUT = Path(__file__).parent
CLASSES = run.CLASSES; SHUFFLES, SEED = 200, 20261222

def parse_tokens():
    lines, cur = [], None
    for raw in run.ZL.read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.match(r"^<([^>,]+)>\s*<!\s*(.*)>", raw)
        if m:
            hdr = dict(re.findall(r"\$(\w)=(\S+)", m.group(2)))
            cur = (hdr.get("I", "?"), hdr.get("L")); continue
        m = re.match(r"^<([^>]+)>\s*(.*)$", raw)
        if not m or cur is None or cur[1] not in ("A", "B"): continue
        tag, body = m.groups()
        if tag.partition(",")[2].strip() not in ("@P0", "+P0"): continue
        body = re.sub(r"<[^>]*>|\[[^\]]*\]|\{[^}]*\}", "", body)
        toks = [t for t in re.split(r"[.,;=]", body) if t and len(run.units(t)) >= 2]
        if toks:
            lines.append((cur[0], cur[1], [(run.word_class(t), min(len(run.units(t)), 9)) for t in toks]))
    return lines

def stratified_stat(group, rng=None):
    tables = defaultdict(lambda: [Counter() for _ in range(4)])
    for items in group:
        it = list(items)
        if rng is not None: rng.shuffle(it)
        L = len(it)
        for i, (c, ln) in enumerate(it):
            tables[ln][min(3, 4 * i // L)][c] += 1
    return sum(run.chi2(t) for t in tables.values())

def dante_lines():
    p = Path.home() / "workspace/user/files/dante_clean_v1.txt"
    out = []
    for raw in p.read_text(encoding="utf-8", errors="replace").splitlines():
        toks = [t for t in re.findall(r"[a-z]+", raw.lower()) if len(t) >= 2]
        if toks:
            out.append([str(min(sum(ch in "aeiou" for ch in t), 6)) for t in toks])
    return out, hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    lines = parse_tokens()
    groups = defaultdict(list)
    for sec, cur, items in lines:
        groups[(sec, cur)].append(items); groups[("ALL", cur)].append(items)
    raw = {(r["section"], r["currier"]): r for r in json.loads((OUT/"summary.json").read_text())["rows"]}
    rng = random.Random(SEED); rows = []
    for (sec, cur) in sorted(groups):
        gl = groups[(sec, cur)]
        obs = stratified_stat(gl)
        sh = sorted(stratified_stat(gl, rng) for _ in range(SHUFFLES))
        p95 = sh[int(0.95*SHUFFLES)-1]
        r = raw[(sec, cur)]
        rows.append({"section": sec, "currier": cur, "lines": len(gl),
                     "words": sum(len(x) for x in gl),
                     "raw_chi2": r["chi2_observed"], "raw_p95": r["shuffle_p95"],
                     "raw_ratio": r["chi2_observed"]/r["shuffle_p95"],
                     "raw_chi2_per1000": 1000*r["chi2_observed"]/r["words"],
                     "length_chi2": obs, "length_shuffle_mean": sum(sh)/len(sh),
                     "length_p95": p95, "length_max": sh[-1],
                     "length_ratio": obs/p95, "length_above_p95": obs > p95})
    dl, dhash = dante_lines()
    dobs, _ = run.stat(dl)
    rng2 = random.Random(SEED)
    dsh = sorted(run.stat(dl, rng2)[0] for _ in range(SHUFFLES))
    dp95 = dsh[int(0.95*SHUFFLES)-1]; dwords = sum(len(x) for x in dl)
    dante = {"lines": len(dl), "words": dwords, "chi2": dobs,
             "shuffle_mean": sum(dsh)/len(dsh), "p95": dp95, "max": dsh[-1],
             "ratio": dobs/dp95, "chi2_per1000": 1000*dobs/dwords,
             "above_p95": dobs > dp95, "sha256": dhash}
    summary = {"rows": rows, "dante": dante}
    (OUT/"controls-summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    with open(OUT/"controls-raw.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["section","currier","lines","words","raw_chi2","raw_p95","raw_ratio","raw_chi2_per1000","length_chi2","length_p95","length_ratio","length_above_p95"])
        for r in rows:
            w.writerow([r[k] for k in ["section","currier","lines","words","raw_chi2","raw_p95","raw_ratio","raw_chi2_per1000","length_chi2","length_p95","length_ratio","length_above_p95"]])
        w.writerow(["DANTE","-",dante["lines"],dante["words"],dante["chi2"],dante["p95"],dante["ratio"],dante["chi2_per1000"],"","","",dante["above_p95"]])
    for r in rows:
        print(r["section"], r["currier"], "raw", round(r["raw_chi2"],3), "/", round(r["raw_p95"],3),
              "len", round(r["length_chi2"],3), "/", round(r["length_p95"],3), r["length_above_p95"])
    print("DANTE", dante)

if __name__ == "__main__":
    main()
