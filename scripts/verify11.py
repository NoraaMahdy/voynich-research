#!/usr/bin/env python3
"""Within-language quire variation: after removing the A/B effect, do quires still differ?
Null: shuffle lines among quires of the same language."""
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
        cur={'Q':None,'L':None,'lines':[]}
        qq=re.search(r"\$Q=([A-Z])",body); ll=re.search(r"\$L=([AB])",body)
        cur['Q']=qq.group(1) if qq else None; cur['L']=ll.group(1) if ll else None
        pages.append(cur); continue
    if cur is None: continue
    if not re.search(r"(?:^|,)(@P0|\+P0)(?:$|,)",tag): continue
    b=re.sub(r"\[([^:\]]*):[^\]]*\]",r"\1",body)
    b=re.sub(r"\{[^}]*\}","",b); b=re.sub(r"<[^>]*>","",b)
    b=re.sub(r"@\d+;?","",b); b=re.sub(r"\d+","",b); b=re.sub(r"[.,\-]"," ",b)
    b=re.sub(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]","",b)
    w=" ".join(b.split()).split()
    if len(w)>=4: cur['lines'].append(w)
pages=[p for p in pages if p['lines'] and p['Q'] and p['L']]
allL=[(p['Q'],p['L'],L) for p in pages for L in p['lines']]
half=len(allL)//2
cp=Counter(); cs=Counter()
for Q,Lg,L in allL[:half]:
    for w in L:
        u=su(w)
        if len(u)>=4: cp[''.join(u[:2])]+=1; cs[''.join(u[-2:])]+=1
allowed={(p,s) for p in [x for x,_ in cp.most_common(20)] for s in [x for x,_ in cs.most_common(20)]}
def code(w):
    u=su(w)
    if len(u)<4: return 'OUT'
    p,s=''.join(u[:2]),''.join(u[-2:])
    return p+'|'+s if (p,s) in allowed else 'OUT'
data=[(Q,Lg,[code(w) for w in L]) for Q,Lg,L in allL]
def tv(p,q):
    keys=set(p)|set(q); return 0.5*sum(abs(p.get(k,0)-q.get(k,0)) for k in keys)
def within_language(rows, minwords=500, trials=200, seed=5):
    res={}
    for lang in ('A','B'):
        sub=[r for r in rows if r[1]==lang]
        glob=Counter(c for Q,L,codes in sub for c in codes if c!='OUT'); N=sum(glob.values())
        base={k:v/N for k,v in glob.items()}
        byq=defaultdict(Counter)
        for Q,L,codes in sub: byq[Q].update([c for c in codes if c!='OUT'])
        def stat(assign):
            acc=0.0; tot=0
            bq=defaultdict(Counter)
            for (Q,L,codes),lab in zip(sub,assign): bq[lab].update([c for c in codes if c!='OUT'])
            for q,c in bq.items():
                n=sum(c.values())
                if n<minwords: continue
                acc+=n*tv({k:v/n for k,v in c.items()},base); tot+=n
            return acc/tot if tot else 0.0
        real=stat([Q for Q,L,codes in sub])
        labels=[Q for Q,L,codes in sub]
        rng=random.Random(seed); sims=[]
        for _ in range(trials):
            lab=labels[:]; rng.shuffle(lab); sims.append(stat(lab))
        sims.sort()
        quires=[(q,sum(c.values()),round(tv({k:v/sum(c.values()) for k,v in c.items()},base),4)) for q,c in byq.items() if sum(c.values())>=minwords]
        quires.sort(key=lambda r:-r[2])
        res[lang]=dict(n_lines=len(sub),words=N,real=round(real,4),null_mean=round(sum(sims)/len(sims),4),
                       null_p95=round(sims[int(.95*len(sims))],4),null_max=round(sims[-1],4),quires=quires)
        print(lang, res[lang]['n_lines'],'lines', res[lang]['words'],'words')
        print(f"  real={real:.4f} null mean={sum(sims)/len(sims):.4f} p95={sims[int(.95*len(sims))]:.4f} max={sims[-1]:.4f} above={real>sims[-1]}")
        print("  quires:", quires)
    return res
res=within_language(data)
json.dump(res,open('/downloads/work/verify11_coreonly.json','w'),ensure_ascii=False,indent=1)
