#!/usr/bin/env python3
"""MI(prefix2 ; suffix2): is the template free to recombine, or are the two edges locked together?"""
import sys, json, random, math
from collections import Counter
sys.path.insert(0,'/downloads/scripts')
from invariants import su, load_zl, gut
def H(c):
    n=sum(c.values()); return -sum((v/n)*math.log2(v/n) for v in c.values() if v)
def MI(pairs):
    n=len(pairs); cxy=Counter(pairs); cx=Counter(p for p,s in pairs); cy=Counter(s for p,s in pairs)
    return sum((v/n)*math.log2((v/n)/((cx[p]/n)*(cy[s]/n))) for (p,s),v in cxy.items())
def run(words,label,target=32396,seed=20261215):
    rng=random.Random(seed); toks=list(words)
    if len(toks)>target: toks=rng.sample(toks,target)
    pairs=[(''.join(u[:2]),''.join(u[-2:])) for u in toks for u in [su(u)] if len(u)>=4]
    m=MI(pairs); hx=H(Counter(p for p,s in pairs)); hy=H(Counter(s for p,s in pairs))
    return dict(label=label,n=len(pairs),MI=round(m,4),H_prefix=round(hx,4),H_suffix=round(hy,4),
                MI_over_Hsuffix=round(m/hy,4), MI_over_Hprefix=round(m/hx,4),
                cells=len(set(pairs)), possible=len(set(p for p,s in pairs))*len(set(s for p,s in pairs)),
                MI_ceiling_indep=round(min(hx,hy),4))
zl=load_zl('/downloads/ZL3b-n-7b351ee4.txt'); mz=gut('/downloads/manzoni_1840_clean_D-76233f8f.txt'); da=gut('/downloads/dante_petrocchi_commedia_clean_D-aa74330e.txt')
out=[run(zl,'ZL3b'),run(mz,'Manzoni'),run(da,'Dante')]
for r in out: print(json.dumps(r,ensure_ascii=False))
json.dump(out,open('/downloads/work/verify4.json','w'),ensure_ascii=False,indent=1)
