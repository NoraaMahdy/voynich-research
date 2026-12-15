#!/usr/bin/env python3
"""Canonical recomputation (definition = words with >=2 units, same rule as invariants.edge_stats)
for: suffix/prefix inventory, order dependence, and prefix x suffix combination inventory.
Every number printed here is computed by this script."""
import sys, math, json, random
from collections import Counter, defaultdict
sys.path.insert(0,'/downloads/scripts')
from invariants import su, load_zl, gut, edge_stats

def H(c):
    n=sum(c.values()); return -sum((v/n)*math.log2(v/n) for v in c.values() if v)

def condH(pairs):
    d=defaultdict(Counter)
    for x,y in pairs: d[x][y]+=1
    n=len(pairs); tot=0.0
    for x,c in d.items():
        s=sum(c.values()); tot+=(s/n)*H(c)
    return tot

def cov_counts(seq,frac):
    c=Counter(seq); n=len(seq); run=0
    for i,(t,v) in enumerate(c.most_common(),1):
        run+=v
        if run/n>=frac: return i
    return len(c)

def analyze(words,label,target=None,seed=0):
    rng=random.Random(seed)
    toks=list(words)
    if target and len(toks)>target:
        toks=rng.sample(toks,target)
    U=[su(w) for w in toks]
    ok=[u for u in U if len(u)>=2]
    suf=[''.join(u[-2:]) for u in ok]; pre=[''.join(u[:2]) for u in ok]
    cs=Counter(suf); cp=Counter(pre)
    out=dict(label=label,n_tokens=len(toks),n_used=len(ok),
             suf_types=len(cs),suf_c50=cov_counts(suf,.5),suf_c80=cov_counts(suf,.8),suf_c90=cov_counts(suf,.9),
             suf_H=round(H(cs),4),suf_top10_pct=round(100*sum(v for _,v in cs.most_common(10))/len(suf),1),
             pre_types=len(cp),pre_c50=cov_counts(pre,.5),pre_c80=cov_counts(pre,.8),pre_H=round(H(cp),4))
    # order dependence on suffixes
    pairs=list(zip(suf[:-1],suf[1:]))
    hc=condH(pairs); out['suf_Hcond']=round(hc,4); out['suf_MI']=round(out['suf_H']-hc,4)
    out['suf_ratio']=round(hc/out['suf_H'],4)
    rr=[]
    for s in range(3):
        p=suf[:]; random.Random(100+s).shuffle(p)
        rr.append(condH(list(zip(p[:-1],p[1:])))/H(cs))
    out['suf_ratio_shuf']=round(sum(rr)/3,4)
    out['suf_order_gain']=round(out['suf_ratio_shuf']-out['suf_ratio'],4)
    # word level, types seen >=5
    cnt=Counter(toks); freq={w for w,c in cnt.items() if c>=5}
    seq=[w if w in freq else '<other>' for w in toks]
    cw=Counter(seq); wc=condH(list(zip(seq[:-1],seq[1:])))
    out['w_ratio']=round(wc/H(cw),4); out['w_types_ge5']=len(freq)
    wr=[]
    for s in range(3):
        p=seq[:]; random.Random(200+s).shuffle(p)
        wr.append(condH(list(zip(p[:-1],p[1:])))/H(Counter(p)))
    out['w_ratio_shuf']=round(sum(wr)/3,4); out['w_order_gain']=round(out['w_ratio_shuf']-out['w_ratio'],4)
    # combination inventory (prefix2 x suffix2), words with >=4 units so prefix and suffix don't overlap
    combos=[(p,s) for u in ok if len(u)>=4 for p,s in [(''.join(u[:2]),''.join(u[-2:]))]]
    cc=Counter(combos); n=len(combos)
    out['combo_n']=n; out['combo_types']=len(cc)
    out['combo_possible']=len(cp)*len(cs)
    out['combo_coverage_pct']=round(100*len(cc)/out['combo_possible'],2)
    out['combo_single_pct']=round(100*sum(1 for v in cc.values() if v==1)/len(cc),2)
    out['combo_top251_pct']=round(100*sum(v for _,v in cc.most_common(251))/n,2)
    out['combo_top10_pct']=round(100*sum(v for _,v in cc.most_common(10))/n,2)
    out['combo_top5']=[[f"{p}|{s}",v] for (p,s),v in cc.most_common(5)]
    return out

zl=load_zl('/downloads/ZL3b-n-7b351ee4.txt')
mz=gut('/downloads/manzoni_1840_clean_D-76233f8f.txt')
da=gut('/downloads/dante_petrocchi_commedia_clean_D-aa74330e.txt')
full=[analyze(zl,'ZL3b'),analyze(mz,'Manzoni'),analyze(da,'Dante')]
print("=== FULL SIZE ===")
for r in full: print(json.dumps(r,ensure_ascii=False))
matched=[analyze(zl,'ZL3b',target=32396,seed=1),analyze(mz,'Manzoni',target=32396,seed=1),analyze(da,'Dante',target=32396,seed=1)]
print("=== MATCHED 32,396 TOKENS ===")
for r in matched: print(json.dumps(r,ensure_ascii=False))
json.dump({'full':full,'matched':matched},open('/downloads/work/verify2.json','w'),ensure_ascii=False,indent=1)
