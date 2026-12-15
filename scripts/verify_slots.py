#!/usr/bin/env python3
"""Verify the slot-chain claims myself: inventory, entropy, conditional entropy,
with a shuffled control. Every number here is computed by this script."""
import sys, math, json, numpy as np
from collections import Counter
sys.path.insert(0,'/downloads/scripts')
from invariants import su, load_zl, gut

def H(c):
    n=sum(c.values()); 
    return -sum((v/n)*math.log2(v/n) for v in c.values() if v)

def cond_H(pairs):
    """H(Y|X) from list of (x,y)"""
    from collections import defaultdict
    d=defaultdict(Counter)
    for x,y in pairs: d[x][y]+=1
    n=len(pairs); tot=0.0
    for x,c in d.items():
        s=sum(c.values()); tot += (s/n)*H(c)
    return tot

def cover(cov, n, frac):
    run=0
    for i,(t,v) in enumerate(cov.most_common(),1):
        run+=v
        if run/n>=frac: return i
    return len(cov)

def stats(words,label):
    units=[su(w) for w in words]
    types=Counter(words); ntok=len(words); ntypes=len(types)
    suf2=[(''.join(u[-2:]) if len(u)>=2 else '') for u in units]
    pre2=[(''.join(u[:2]) if len(u)>=2 else '') for u in units]
    # stem = middle after removing prefix2 and suffix2
    stems=[]
    for u in units:
        stems.append(''.join(u[2:-2]) if len(u)>4 else ''.join(u))
    cs=Counter(suf2); cp=Counter(pre2); cst=Counter(stems)
    out=dict(label=label,tokens=ntok,types=ntypes,stems=len(cst),
             words_per_stem=round(ntypes/len(cst),3),
             suf2_types=len(cs), suf2_cov50=cover(cs,ntok,.5), suf2_cov80=cover(cs,ntok,.8), suf2_cov90=cover(cs,ntok,.9),
             suf2_H=round(H(cs),4), pre2_types=len(cp),
             pre2_cov80=cover(cp,ntok,.8), pre2_H=round(H(cp),4))
    # conditional entropy of suffix2 given previous suffix2
    pairs=list(zip(suf2[:-1],suf2[1:]))
    out['suf2_Hcond']=round(cond_H(pairs),4)
    out['suf2_ratio']=round(out['suf2_Hcond']/out['suf2_H'],4)
    out['suf2_MI']=round(out['suf2_H']-out['suf2_Hcond'],4)
    # shuffled control
    rng=np.random.default_rng(3)
    ratios=[]
    for _ in range(3):
        p=suf2.copy(); rng.shuffle(p)
        hc=cond_H(list(zip(p[:-1],p[1:]))); ratios.append(hc/H(cs))
    out['suf2_ratio_shuffled']=round(float(np.mean(ratios)),4)
    out['suf2_order_gain']=round(out['suf2_ratio_shuffled']-out['suf2_ratio'],4)
    # word-level, restricted to frequent words (>=5 occurrences) for a fair estimate
    freq={w:c for w,c in types.items() if c>=5}
    seq=[w if w in freq else '<other>' for w in words]
    cw=Counter(seq); pairs_w=list(zip(seq[:-1],seq[1:]))
    out['w_H']=round(H(cw),4); out['w_Hcond']=round(cond_H(pairs_w),4)
    out['w_ratio']=round(out['w_Hcond']/out['w_H'],4)
    out['w_types_ge5']=len(freq)
    rng=np.random.default_rng(4); wr=[]
    for _ in range(3):
        p=seq.copy(); rng.shuffle(p)
        wr.append(cond_H(list(zip(p[:-1],p[1:])))/H(Counter(p)))
    out['w_ratio_shuffled']=round(float(np.mean(wr)),4)
    out['w_order_gain']=round(out['w_ratio_shuffled']-out['w_ratio'],4)
    return out

zl=load_zl('/downloads/ZL3b-n-7b351ee4.txt')
mz=gut('/downloads/manzoni_1840_clean_D-76233f8f.txt')
da=gut('/downloads/dante_petrocchi_commedia_clean_D-aa74330e.txt')
res=[]
for w,l in ((zl,'ZL3b'),(mz,'Manzoni'),(da,'Dante')):
    r=stats(w,l); res.append(r)
    print(json.dumps(r,ensure_ascii=False))
json.dump(res,open('/downloads/work/verify_slots.json','w'),ensure_ascii=False,indent=1)
