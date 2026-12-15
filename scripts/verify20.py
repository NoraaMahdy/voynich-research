#!/usr/bin/env python3
"""Drift inside single quires: is the change continuous at the finest scale?"""
import sys, json, re
import numpy as np
from collections import Counter, defaultdict
sys.path.insert(0,'/downloads/scripts')
from invariants import su
src=open('/downloads/ZL3b-n-7b351ee4.txt',encoding='utf-8',errors='replace').read()
pages=[]; cur=None
for raw in src.splitlines():
    m=re.match(r"^<([^>]+)>\s*(.*)$",raw)
    if not m: continue
    tag,body=m.groups(); t=tag.strip()
    if re.match(r"^f\d+[rv]\d*$",t):
        cur={'Q':None,'lines':[]}
        qq=re.search(r"\$Q=([A-Z])",body)
        cur['Q']=qq.group(1) if qq else None
        pages.append(cur); continue
    if cur is None: continue
    if not re.search(r"(?:^|,)(@P0|\+P0)(?:$|,)",tag): continue
    b=re.sub(r"\[([^:\]]*):[^\]]*\]",r"\1",body)
    b=re.sub(r"\{[^}]*\}","",b); b=re.sub(r"<[^>]*>","",b)
    b=re.sub(r"@\d+;?","",b); b=re.sub(r"\d+","",b); b=re.sub(r"[.,\-]"," ",b)
    b=re.sub(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]","",b)
    w=" ".join(b.split()).split()
    if len(w)>=4: cur['lines'].append(w)
pages=[p for p in pages if p['lines'] and p['Q']]
CATS=['ey','al']
def share(p):
    c=Counter(); n=0
    for L in p['lines']:
        for w in L:
            u=su(w)
            if len(u)>=2: n+=1; c[''.join(u[-2:])]+=1
    return {k:c.get(k,0)/max(n,1) for k in CATS},n
byq=defaultdict(list)
for p in pages:
    s,n=share(p)
    if n>=40: byq[p['Q']].append(s)
def sp(a,b):
    a=np.asarray(a,float); b=np.asarray(b,float)
    if len(a)<5 or a.std()==0 or b.std()==0: return None
    return float(np.corrcoef(np.argsort(np.argsort(a)),np.argsort(np.argsort(b)))[0,1])
print("quire  pages  rho(ey)  rho(al)")
for k in ('ey','al'):
    rs=[]; print(f"\n-- {k}")
    for q in sorted(byq):
        v=[s[k] for s in byq[q]]
        if len(v)<6: continue
        r=sp(range(len(v)),v)
        if r is None: continue
        rs.append(r)
        print(f"  {q:>3s} {len(v):5d}  {r:+.3f}")
    print(f"  mean over {len(rs)} quires: {np.mean(rs):+.3f}")
    rng=np.random.default_rng(3); cnt=0; N=1000
    obs=np.mean(rs)
    for _ in range(N):
        perm=[]
        for q in sorted(byq):
            v=[s[k] for s in byq[q]]
            if len(v)<6: continue
            v=list(v); rng.shuffle(v)
            r=sp(range(len(v)),v)
            if r is not None: perm.append(r)
        if abs(np.mean(perm))>=abs(obs): cnt+=1
    print(f"  null p={cnt/N:.3f}")
