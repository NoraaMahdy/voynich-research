#!/usr/bin/env python3
"""Does cell usage vary by quire more than chance? (topical/sectional structure)
Null: shuffle lines across quires, keeping each line's cells intact."""
import sys, json, random, re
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
allL=[(p['Q'],L) for p in pages for L in p['lines']]
half=len(allL)//2  # grid still from first half of lines (out-of-sample words for 2nd half)
cp=Counter(); cs=Counter()
for Q,L in allL[:half]:
    for w in L:
        u=su(w)
        if len(u)>=4: cp[''.join(u[:2])]+=1; cs[''.join(u[-2:])]+=1
allowed={(p,s) for p in [x for x,_ in cp.most_common(20)] for s in [x for x,_ in cs.most_common(20)]}
def code(w):
    u=su(w)
    if len(u)<4: return 'OUT'
    p,s=''.join(u[:2]),''.join(u[-2:])
    return p+'|'+s if (p,s) in allowed else 'OUT'
test=[(Q,[code(w) for w in L]) for Q,L in allL]
glob=Counter(c for Q,codes in test for c in codes); N=sum(glob.values())
base={k:v/N for k,v in glob.items()}
def tv(p,q):
    keys=set(p)|set(q); return 0.5*sum(abs(p.get(k,0)-q.get(k,0)) for k in keys)
def stat(assign):
    byq=defaultdict(Counter); tot=0; acc=0.0
    for (Q,codes),lab in zip(test,assign):
        byq[lab].update(codes)
    for q,c in byq.items():
        n=sum(c.values())
        if n<200: continue
        acc+= n*tv({k:v/n for k,v in c.items()},base); tot+=n
    return acc/tot if tot else 0.0
real=stat([Q for Q,codes in test])
labels=[Q for Q,codes in test]
rng=random.Random(77); sims=[]
for _ in range(200):
    lab=labels[:]; rng.shuffle(lab); sims.append(stat(lab))
sims.sort()
print(f"real mean weighted TV = {real:.4f}")
print(f"null: mean={sum(sims)/len(sims):.4f} p95={sims[int(.95*len(sims))]:.4f} max={sims[-1]:.4f}")
print(f"real above all nulls: {real>sims[-1]}")
# quire sizes and their distance from global
byq=defaultdict(Counter)
for Q,codes in test: byq[Q].update(codes)
rows=[]
for q,c in sorted(byq.items(), key=lambda x:-sum(x[1].values())):
    n=sum(c.values())
    if n<200: continue
    rows.append((q,n,round(tv({k:v/n for k,v in c.items()},base),4),round(100*c['OUT']/n,1)))
print("quire  words  TV_from_global  OUT%")
for r in rows: print(r)
json.dump(dict(real=real,null_mean=sum(sims)/len(sims),null_p95=sims[int(.95*len(sims))],null_max=sims[-1],
               quires=[list(r) for r in rows]),open('/downloads/work/verify10.json','w'),ensure_ascii=False,indent=1)
