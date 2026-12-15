#!/usr/bin/env python3
"""Quire as the unit: no drift inside a quire, a drift between quires."""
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
        qq=re.search(r"\$Q=([A-Z])",body); cur['Q']=qq.group(1) if qq else None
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
byq=defaultdict(list); words=defaultdict(int); cnt=defaultdict(Counter)
for p in pages:
    c=Counter(); n=0
    for L in p['lines']:
        for w in L:
            u=su(w)
            if len(u)>=2: n+=1; c[''.join(u[-2:])]+=1
    if n<40: continue
    byq[p['Q']].append({k:c.get(k,0)/n for k in CATS})
    words[p['Q']]+=n; cnt[p['Q']].update(c)
def sp(a,b):
    a=np.asarray(a,float); b=np.asarray(b,float)
    if len(a)<5 or a.std()==0 or b.std()==0: return None
    return float(np.corrcoef(np.argsort(np.argsort(a)),np.argsort(np.argsort(b)))[0,1])
out={'within':{},'between':{}}
for k in CATS:
    rs=[]; rng=np.random.default_rng(3); N=1000
    for q in sorted(byq):
        v=[s[k] for s in byq[q]]
        if len(v)<6: continue
        r=sp(range(len(v)),v)
        if r is not None: rs.append(r)
    obs=float(np.mean(rs)); c=0
    for _ in range(N):
        perm=[]
        for q in sorted(byq):
            v=[s[k] for s in byq[q]]
            if len(v)<6: continue
            v=list(v); rng.shuffle(v)
            r=sp(range(len(v)),v)
            if r is not None: perm.append(r)
        if abs(np.mean(perm))>=abs(obs): c+=1
    out['within'][k]=dict(mean=round(obs,3),p=round(c/N,3),quires=len(rs))
# between-quire: use quires with >=500 words
qs=[q for q in sorted(byq) if words[q]>=500]
ey=[100*cnt[q]['ey']/words[q] for q in qs]
obs=sp(range(len(qs)),ey); rng=np.random.default_rng(5); c=0; N=20000
for _ in range(N):
    yy=list(ey); rng.shuffle(yy)
    if abs(sp(range(len(yy)),yy))>=abs(obs): c+=1
loo=[sp(range(len(ey)-1),[v for j,v in enumerate(ey) if j!=i]) for i in range(len(ey))]
out['between']['ey']=dict(quires=qs,vals=[round(v,1) for v in ey],rho=round(obs,3),p=round(c/N,4),
                          loo=[round(min(loo),3),round(max(loo),3)],
                          first7=round(float(np.mean(ey[:7])),1),last7=round(float(np.mean(ey[-7:])),1))
print(json.dumps(out,ensure_ascii=False,indent=1))
json.dump(out,open('/downloads/work/verify21.json','w'),ensure_ascii=False,indent=1)
