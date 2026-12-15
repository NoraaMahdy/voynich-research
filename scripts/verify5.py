#!/usr/bin/env python3
"""Hold-out test of the 20x15 slot table: pick the top 20 prefixes and 15 suffixes
on one half, build the allowed cells from that half, measure coverage on the other half.
Same definition as verify2.py (words >=4 units, prefix2 x suffix2)."""
import sys, json, random
from collections import Counter
sys.path.insert(0,'/downloads/scripts')
from invariants import su, load_zl, gut

def combos_of(words,target=None,seed=20261215):
    rng=random.Random(seed); toks=list(words)
    if target and len(toks)>target: toks=rng.sample(toks,target)
    return [(''.join(u[:2]),''.join(u[-2:])) for u in (su(w) for w in toks) if len(u)>=4]

def holdout(pairs, P=20, S=15, seed=7):
    rng=random.Random(seed); idx=list(range(len(pairs))); rng.shuffle(idx)
    half=len(idx)//2; A=[pairs[i] for i in idx[:half]]; B=[pairs[i] for i in idx[half:]]
    cp=Counter(p for p,s in A); cs=Counter(s for p,s in A)
    topP=[p for p,_ in cp.most_common(P)]; topS=[s for s,_ in cs.most_common(S)]
    cellA=Counter(A)
    allowed={(p,s) for p in topP for s in topS if cellA[(p,s)]>0}
    hit=sum(1 for c in B if c in allowed)
    # also: coverage on A itself (in-sample) for comparison
    hitA=sum(1 for c in A if c in allowed)
    return dict(nA=len(A), nB=len(B), allowed_cells=len(allowed), of=len(topP)*len(topS),
                covA=round(100*hitA/len(A),2), covB=round(100*hit/len(B),2),
                topP=topP, topS=topS)

zl=load_zl('/downloads/ZL3b-n-7b351ee4.txt'); mz=gut('/downloads/manzoni_1840_clean_D-76233f8f.txt'); da=gut('/downloads/dante_petrocchi_commedia_clean_D-aa74330e.txt')
out={}
for name,w in (('ZL3b',zl),('Manzoni',mz),('Dante',da)):
    pairs=combos_of(w)
    r=holdout(pairs)
    out[name]=r
    print(name, {k:v for k,v in r.items() if k not in ('topP','topS')})
    print('   topP:', ','.join(r['topP']))
    print('   topS:', ','.join(r['topS']))
# baseline: same table size but prefixes/suffixes chosen at random (not by mass)
def baseline(pairs,P=20,S=15,seed=11):
    rng=random.Random(seed); idx=list(range(len(pairs))); rng.shuffle(idx)
    half=len(idx)//2; A=[pairs[i] for i in idx[:half]]; B=[pairs[i] for i in idx[half:]]
    pre=sorted({p for p,s in A}); suf=sorted({s for p,s in A})
    topP=rng.sample(pre,min(P,len(pre))); topS=rng.sample(suf,min(S,len(suf)))
    cellA=Counter(A); allowed={(p,s) for p in topP for s in topS if cellA[(p,s)]>0}
    return round(100*sum(1 for c in B if c in allowed)/len(B),2)
for name,w in (('ZL3b',zl),('Manzoni',mz),('Dante',da)):
    print(f"{name} random-edge baseline hold-out coverage: {baseline(combos_of(w))}%")
json.dump(out,open('/downloads/work/verify5.json','w'),ensure_ascii=False,indent=1)
