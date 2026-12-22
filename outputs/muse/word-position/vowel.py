#!/usr/bin/env python3
"""Unified vowel class word-position, book vs Dante. Stdlib only. Lock: lock.md unified section."""
import csv, json, random, re, hashlib
from collections import Counter, defaultdict
from pathlib import Path
import importlib.util
spec = importlib.util.spec_from_file_location("run", Path(__file__).parent / "run.py")
run = importlib.util.module_from_spec(spec); spec.loader.exec_module(run)
OUT = Path(__file__).parent
CLASSES = ["0","1","2","3","4","5","6"]
SHUFFLES, SEED = 200, 20261222
VOWELS = set("aeiou")

def vclass(tok):
    return str(min(sum(ch in VOWELS for ch in tok.lower()), 6))

def chi2(table):
    rows=[sum(r.values()) for r in table]; cols={c:sum(r[c] for r in table) for c in CLASSES}; n=sum(rows)
    if n==0: return 0.0
    s=0.0
    for r,rt in zip(table,rows):
        for c in CLASSES:
            e=rt*cols[c]/n
            if e>0: s+=(r[c]-e)**2/e
    return s

def stat(group, rng=None):
    table=[Counter() for _ in range(4)]
    for classes in group:
        cs=list(classes)
        if rng is not None: rng.shuffle(cs)
        L=len(cs)
        for i,c in enumerate(cs): table[min(3,4*i//L)][c]+=1
    return chi2(table)

def book_lines():
    lines=[]; cur=None
    for raw in run.ZL.read_text(encoding="utf-8",errors="replace").splitlines():
        m=re.match(r"^<([^>,]+)>\s*<!\s*(.*)>",raw)
        if m:
            hdr=dict(re.findall(r"\$(\w)=(\S+)",m.group(2))); cur=(hdr.get("I","?"),hdr.get("L")); continue
        m=re.match(r"^<([^>]+)>\s*(.*)$",raw)
        if not m or cur is None or cur[1] not in ("A","B"): continue
        tag,body=m.groups()
        if tag.partition(",")[2].strip() not in ("@P0","+P0"): continue
        body=re.sub(r"<[^>]*>|\[[^\]]*\]|\{[^}]*\}","",body)
        toks=[t for t in re.split(r"[.,;=]",body) if t and len(run.units(t))>=2]
        if toks: lines.append((cur[0],cur[1],[vclass(t) for t in toks]))
    return lines

def dante_lines():
    p=Path.home()/"workspace/user/files/dante_clean_v1.txt"; out=[]
    for raw in p.read_text(encoding="utf-8",errors="replace").splitlines():
        toks=[t for t in re.findall(r"[a-z]+",raw.lower()) if len(t)>=2]
        if toks: out.append([vclass(t) for t in toks])
    return out, hashlib.sha256(p.read_bytes()).hexdigest()

def row(sec,cur,gl,rng):
    obs=stat(gl); sh=sorted(stat(gl,rng) for _ in range(SHUFFLES)); p95=sh[int(0.95*SHUFFLES)-1]
    words=sum(len(x) for x in gl)
    return {"section":sec,"currier":cur,"lines":len(gl),"words":words,"chi2":obs,
            "shuffle_mean":sum(sh)/len(sh),"p95":p95,"max":sh[-1],"above_p95":obs>p95,
            "ratio":obs/p95,"chi2_per1000":1000*obs/words}

def main():
    groups=defaultdict(list)
    for sec,cur,classes in book_lines():
        groups[(sec,cur)].append(classes); groups[("ALL",cur)].append(classes)
    rng=random.Random(SEED); rows=[row(sec,cur,groups[(sec,cur)],rng) for sec,cur in sorted(groups)]
    dl,dhash=dante_lines(); dante=row("DANTE","-",dl,random.Random(SEED)); dante["sha256"]=dhash
    summary={"rows":rows,"dante":dante}
    (OUT/"vowel-summary.json").write_text(json.dumps(summary,ensure_ascii=False,indent=1),encoding="utf-8")
    with open(OUT/"vowel-raw.csv","w",newline="",encoding="utf-8") as f:
        w=csv.writer(f); w.writerow(["section","currier","lines","words","chi2","shuffle_mean","p95","max","above_p95","ratio","chi2_per1000"])
        for r in rows+[dante]: w.writerow([r[k] for k in ["section","currier","lines","words","chi2","shuffle_mean","p95","max","above_p95","ratio","chi2_per1000"]])
    for r in rows+[dante]:
        print(r["section"],r["currier"],"lines",r["lines"],"words",r["words"],"chi2",round(r["chi2"],3),"p95",round(r["p95"],3),"above",r["above_p95"],"ratio",round(r["ratio"],3),"per1000",round(r["chi2_per1000"],3))

if __name__=="__main__": main()
