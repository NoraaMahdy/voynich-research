#!/usr/bin/env python3
"""Fair split test: table built on ZL3b first half, applied to ZL3b second half and to the generator's text."""
import sys, json
from collections import Counter
sys.path.insert(0,'/downloads/scripts')
from invariants import su, load_zl, entropy
def cells(words):
    return [(''.join(u[:2]),''.join(u[-2:])) for u in (su(w) for w in words) if len(u)>=4]
zl=load_zl('/downloads/ZL3b-n-7b351ee4.txt')
half=len(zl)//2
tr,te=zl[:half],zl[half:]
cp=Counter(p for p,s in cells(tr)); cs=Counter(s for p,s in cells(tr))
topP=[p for p,_ in cp.most_common(20)]; topS=[s for s,_ in cs.most_common(15)]
allowed={(p,s) for p in topP for s in topS}
def cov(words):
    c=cells(words); hit=sum(1 for x in c if x in allowed)
    return round(100*hit/len(c),2), len(c)
def h(words):
    st=[u for w in words for u in su(w)]
    H0=entropy(st,0); H1=entropy(st,1)
    return round(H0,3),round(H1,3),round(H1/H0,3)
gen=open('/downloads/gen_s61_trunc32396-041fda22.txt',encoding='utf-8',errors='replace').read().split()
genf=open('/downloads/workshop_k2_s61-0b395979.txt',encoding='utf-8',errors='replace').read().split()
rows=[('ZL3b (اختبار، النص التاني)',te),('ZL3b (كله)',zl),('نص المولد s61',gen),('نص المولد s61 كامل',genf)]
out={}
for lab,w in rows:
    H0,H1,r=h(w); c,n=cov(w)
    out[lab]=dict(words=len(w),H0=H0,H1=H1,ratio=r,cov=c,cells=n)
    print(f"{lab:28s} words={len(w):6d} H0={H0:.3f} H1={H1:.3f} H1/H0={r:.3f} cov={c:5.2f}% (n={n})")
json.dump(out,open('/downloads/work/verify31.json','w'),ensure_ascii=False,indent=1)
