#!/usr/bin/env python3
"""Where do the block-confined frequent words live?"""
import sys, re, json
from collections import Counter, defaultdict
src=open('/downloads/ZL3b-n-7b351ee4.txt',encoding='utf-8',errors='replace').read().splitlines()
pages=[]; cur=None
for raw in src:
    m=re.match(r"^<([^>]+)>\s*(.*)$",raw)
    if not m: continue
    tag,body=m.groups(); t=tag.strip()
    if re.match(r"^f\d+[rv]\d*$",t):
        g=lambda k:(re.search(r"\$"+k+r"=([A-Za-z0-9]*)",body).group(1) if re.search(r"\$"+k+r"=([A-Za-z0-9]*)",body) else None)
        cur={'tag':t,'I':g('I'),'Q':g('Q'),'lines':[]}; pages.append(cur); continue
    if cur is None: continue
    if not re.search(r"(?:^|,)(@P0|\+P0)(?:$|,)",tag): continue
    b=re.sub(r"\[([^:\]]*):[^\]]*\]",r"\1",body)
    b=re.sub(r"\{[^}]*\}","",b); b=re.sub(r"<[^>]*>","",b)
    b=re.sub(r"@\d+;?","",b); b=re.sub(r"\d+","",b); b=re.sub(r"[.,\-]"," ",b)
    b=re.sub(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]","",b)
    w=" ".join(b.split()).split()
    if len(w)>=4: cur['lines'].append(w)
pages=[p for p in pages if p['lines']]
seq=[]  # (page index, word)
for pi,p in enumerate(pages):
    for L in p['lines']:
        for w in L: seq.append((pi,w))
lines=[L for p in pages for L in p['lines']]
bs=40; blocks=[lines[i:i+bs] for i in range(0,len(lines)-bs+1,bs)]
bc=[Counter(w for L in b for w in L) for b in blocks]
spec=[]
for bi,c in enumerate(bc):
    for w,n in c.items():
        if n<5: continue
        if sum(1 for d in bc if d.get(w,0)>=5)==1: spec.append((w,bi))
occ=defaultdict(list)
for pi,w in seq: occ[w].append(pi)
print(f"{'word':10s} {'n':>3s} {'block':>5s} {'pages':>12s} {'span':>5s} {'types'}")
rows=[]
for w,bi in sorted(spec,key=lambda x:-len(occ[x[0]]))[:18]:
    ps=occ[w]; span=max(ps)-min(ps)+1
    types=Counter(pages[pi]['I'] for pi in ps)
    print(f"{w:10s} {len(ps):3d} {bi:5d} {min(ps):5d}-{max(ps):<5d} {span:5d} {dict(types)}")
    rows.append(dict(word=w,n=len(ps),block=bi,lo=min(ps),hi=max(ps),span=span,types=dict(types)))
json.dump(rows,open('/downloads/work/verify38.json','w'),ensure_ascii=False,indent=1)
