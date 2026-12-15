#!/usr/bin/env python3
"""Quire signatures: which cells distinguish each quire, and do quires group?"""
import sys, json, re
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
pages=[p for p in pages if p['lines'] and p['Q']]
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
byq=defaultdict(Counter); lang=defaultdict(set)
for Q,Lg,L in allL:
    byq[Q].update([code(w) for w in L])
    if Lg: lang[Q].add(Lg)
glob=Counter()
for c in byq.values(): glob.update(c)
N=sum(glob.values()); base={k:v/N for k,v in glob.items()}
rows=[]
for q,c in byq.items():
    n=sum(c.values())
    if n<500: continue
    contrib=[]
    for cell,v in c.items():
        if cell=='OUT': continue
        p=v/n; g=base.get(cell,0)
        contrib.append((p-g,cell,round(100*p,2),round(100*g,2),round(p/g,2) if g else None))
    contrib.sort(reverse=True)
    rows.append(dict(quire=q,words=n,langs=''.join(sorted(lang[q])),
                     top=[[c,rq,rg,lift] for d,c,rq,rg,lift in contrib[:5]]))
rows.sort(key=lambda r:r['quire'])
for r in rows:
    print(r['quire'], r['langs'], r['words'], ' | '.join(f"{c} {rq}%/{rg}% ×{lift}" for c,rq,rg,lift in r['top']))
# pairwise TV between quires
qs=[r['quire'] for r in rows]
def tv(c1,c2):
    n1=sum(c1.values()); n2=sum(c2.values())
    p1={k:v/n1 for k,v in c1.items() if k!='OUT'}; p2={k:v/n2 for k,v in c2.items() if k!='OUT'}
    s1=sum(p1.values()); s2=sum(p2.values())
    p1={k:v/s1 for k,v in p1.items()}; p2={k:v/s2 for k,v in p2.items()}
    keys=set(p1)|set(p2); return 0.5*sum(abs(p1.get(k,0)-p2.get(k,0)) for k in keys)
print("\npairwise TV (core cells only):")
print("     "+" ".join(f"{q:>6s}" for q in qs))
for a in qs:
    print(f"{a:>4s} "+" ".join(f"{tv(byq[a],byq[b]):6.3f}" for b in qs))
json.dump(rows,open('/downloads/work/verify12.json','w'),ensure_ascii=False,indent=1)
