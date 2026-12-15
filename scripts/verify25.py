#!/usr/bin/env python3
"""Same-quire control: is a section-bound phrase about the content, or just its position?"""
import re, json
from collections import Counter, defaultdict
src=open('/downloads/ZL3b-n-7b351ee4.txt',encoding='utf-8',errors='replace').read().splitlines()
pages=[]; cur=None
for raw in src:
    m=re.match(r"^<([^>]+)>\s*(.*)$",raw)
    if not m: continue
    tag,body=m.groups(); t=tag.strip()
    if re.match(r"^f\d+[rv]\d*$",t):
        g=lambda k:(re.search(r"\$"+k+r"=([A-Za-z0-9]*)",body).group(1) if re.search(r"\$"+k+r"=([A-Za-z0-9]*)",body) else None)
        cur={'tag':t,'Q':g('Q'),'I':g('I'),'lines':[]}; pages.append(cur); continue
    if cur is None: continue
    if not re.search(r"(?:^|,)(@P0|\+P0)(?:$|,)",tag): continue
    b=re.sub(r"\[([^:\]]*):[^\]]*\]",r"\1",body)
    b=re.sub(r"\{[^}]*\}","",b); b=re.sub(r"<[^>]*>","",b)
    b=re.sub(r"@\d+;?","",b); b=re.sub(r"\d+","",b); b=re.sub(r"[.,\-]"," ",b)
    b=re.sub(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]","",b)
    w=" ".join(b.split()).split()
    if len(w)>=4: cur['lines'].append(w)
pages=[p for p in pages if p['lines']]
# which quires contain more than one illustration type
byq=defaultdict(set)
for p in pages: byq[p['Q']].add(p['I'])
mixed=[q for q,s in byq.items() if len(s)>1]
print("quires:",len(byq),"| mixed-type quires:",len(mixed),sorted(mixed))
def counts(sub):
    c=Counter(); n=0
    for p in sub:
        for L in p['lines']:
            n+=len(L)
            for i in range(len(L)-1): c[(L[i],L[i+1])]+=1
    return c,n
targets=['chol daiin','ol shedy','shedy qokedy','ol chedy','chedy qokeey','chedy qokain','ar al','qol chedy']
print("\nالتسلسل | في صفحات النوع (نفس الكراسة) | في باقي صفحات نفس الكراسة")
for g in targets:
    key=tuple(g.split())
    for dom in ('H','B','S'):
        sub=[p for p in pages if p['Q'] in mixed and p['I']==dom]
        rest=[p for p in pages if p['Q'] in mixed and p['I']!=dom]
        if not sub or not rest: continue
        c1,n1=counts(sub); c2,n2=counts(rest)
        if c1[key]+c2[key]<6: continue
        r1=c1[key]/n1*1000; r2=c2[key]/n2*1000
        print(f"  {g:<16s} {dom}: {c1[key]:3d} في {n1:6d} كلمة ({r1:5.2f}‰)  |  {c2[key]:3d} في {n2:6d} ({r2:5.2f}‰)  → ×{(r1/r2 if r2 else float('inf')):.1f}")
