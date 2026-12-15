#!/usr/bin/env python3
"""Sweep definitions of the section-vocabulary layer."""
import sys, re, json, random
from collections import Counter
sys.path.insert(0,'/downloads/scripts')
from invariants import su
def zl_lines(path):
    out=[]
    for line in open(path,encoding='utf-8',errors='replace').read().splitlines():
        m=re.match(r"^<([^>]+)>\s*(.*)$",line)
        if not m: continue
        tag,body=m.groups()
        if not re.search(r"(?:^|,)(@P0|\+P0)(?:$|,)",tag): continue
        b=re.sub(r"\[([^:\]]*):[^\]]*\]",r"\1",body)
        b=re.sub(r"\{[^}]*\}","",b); b=re.sub(r"<[^>]*>","",b)
        b=re.sub(r"@\d+;?","",b); b=re.sub(r"\d+","",b); b=re.sub(r"[.,\-]"," ",b)
        b=re.sub(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]","",b)
        w=" ".join(b.split()).split()
        if len(w)>=4: out.append(w)
    return out
def gen_lines(path):
    return [l.split() for l in open(path,encoding='utf-8',errors='replace').read().splitlines() if len(l.split())>=4]
def layer(lines,bs,minc,bytype):
    blocks=[lines[i:i+bs] for i in range(0,len(lines)-bs+1,bs)]
    bc=[Counter(w for L in b for w in L) for b in blocks]
    tot=0; spec=0
    for c in bc:
        for w,n in c.items():
            if n<minc: continue
            cnt=1 if bytype else n
            tot+=cnt
            if sum(1 for d in bc if d.get(w,0)>=minc)==1: spec+=cnt
    return 100*spec/max(tot,1)
def null(lines,bs,minc,bytype,trials=15,seed=7):
    rng=random.Random(seed); v=[]
    for _ in range(trials):
        l=list(lines); rng.shuffle(l); v.append(layer(l,bs,minc,bytype))
    return sum(v)/len(v)

L={'ZL3b':zl_lines('/downloads/ZL3b-n-7b351ee4.txt'),
   'gen61':gen_lines('/downloads/gen_s61_trunc32396-041fda22.txt'),
   'gen61full':gen_lines('/downloads/workshop_k2_s61-0b395979.txt')}
def layer_off(lines,bs,minc,off):
    l=lines[off:]
    blocks=[l[i:i+bs] for i in range(0,len(l)-bs+1,bs)]
    bc=[Counter(w for L2 in b for w in L2) for b in blocks]
    tot=0; spec=0
    for c in bc:
        for w,n in c.items():
            if n<minc: continue
            tot+=n
            if sum(1 for d in bc if d.get(w,0)>=minc)==1: spec+=n
    return 100*spec/max(tot,1)
print("minc=5, blocks of 40 lines, offsets 0..35")
print(f"{'off':>4} | "+" | ".join(f"{k:>9s}" for k in L))
res={}
for off in (0,5,10,15,20,25,30,35):
    row=[]
    for k,lines in L.items():
        v=layer_off(lines,40,5,off); row.append(v); res.setdefault(k,[]).append(round(v,2))
    print(f"{off:4d} | "+" | ".join(f"{v:8.2f}%" for v in row))
print()
for k,v in res.items(): print(f"{k:10s} max={max(v):.2f}%  mean={sum(v)/len(v):.2f}%")
json.dump(res,open('/downloads/work/verify34.json','w'),indent=1)
