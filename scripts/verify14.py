#!/usr/bin/env python3
"""Suffix mix along the manuscript: where does the dialect change?"""
import sys, json, re
import numpy as np
from collections import Counter
sys.path.insert(0,'/downloads/scripts')
from invariants import su
src=open('/downloads/ZL3b-n-7b351ee4.txt',encoding='utf-8',errors='replace').read()
pages=[]; cur=None
for raw in src.splitlines():
    m=re.match(r"^<([^>]+)>\s*(.*)$",raw)
    if not m: continue
    tag,body=m.groups(); t=tag.strip()
    if re.match(r"^f\d+[rv]\d*$",t):
        cur={'tag':t,'Q':None,'L':None,'lines':[]}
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
pages=[p for p in pages if p['lines']]
CATS=['dy','ol','ey','al','ar']
data=[]
for i,p in enumerate(pages):
    c=Counter(); n=0
    for L in p['lines']:
        for w in L:
            u=su(w)
            if len(u)<2: continue
            n+=1; c[''.join(u[-2:])]+=1
    if n<40: continue
    v=np.array([c.get(k,0)/n for k in CATS])
    data.append(dict(pos=i,tag=p['tag'],Q=p['Q'],L=p['L'],n=n,vec=[round(x,4) for x in v]))
X=np.array([d['vec'] for d in data]); pos=np.array([d['pos'] for d in data])
print("pages used:",len(data))
def sse(a,b):
    if len(a)<2 or len(b)<2: return 1e9
    return ((a-a.mean(0))**2).sum()+((b-b.mean(0))**2).sum()
def best_cuts(k):
    n=len(X); best=None
    if k==1:
        for i in range(3,n-3):
            s=sse(X[:i],X[i:])
            if best is None or s<best[0]: best=(s,[i])
    elif k==2:
        for i in range(3,n-6):
            for j in range(i+3,n-3):
                s=sse(X[:i],X[i:j])+sse(X[j:j+1],X[j:j+1])*0
                s=sse(X[:i],X[i:j])+sse(X[j:],X[j:])
                if best is None or s<best[0]: best=(s,[i,j])
    return best
tot=((X-X.mean(0))**2).sum()
out={}
for k in (1,2):
    s,cuts=best_cuts(k)
    frac=1-s/tot
    print(f"k={k} cuts at page-index {cuts} (tags {[data[c]['tag'] for c in cuts]}) share of variance explained={frac:.3f}")
    out[f'k{k}']=dict(cuts=cuts,tags=[data[c]['tag'] for c in cuts],r2=round(frac,4))
json.dump(dict(pages=data,cuts=out),open('/downloads/work/verify14.json','w'),ensure_ascii=False,indent=1)
# print a compact table of 20-page blocks
print("\nblock profile (20 pages each):")
for s in range(0,len(data),20):
    blk=X[s:s+20]
    if len(blk)<5: continue
    m=blk.mean(0)
    print(f"{data[s]['tag']:>8s}-{data[min(s+19,len(data)-1)]['tag']:<8s} "+" ".join(f"{k}={100*m[i]:5.1f}" for i,k in enumerate(CATS)))
