#!/usr/bin/env python3
"""Are singleton prefix|suffix combos built from common or rare edges?
Same definition as verify2.py: words with >=4 units, prefix2 x suffix2, matched 32,396 tokens."""
import sys, json, random
from collections import Counter
sys.path.insert(0,'/downloads/scripts')
from invariants import su, load_zl, gut

def pct_ranks(counter):
    """percentile rank by mass, 0 = most common"""
    items=counter.most_common(); n=len(items)
    return {t: 100.0*i/n for i,(t,v) in enumerate(items)}

def run(words,label,target=32396,seed=20261215):
    rng=random.Random(seed); toks=list(words)
    if len(toks)>target: toks=rng.sample(toks,target)
    U=[su(w) for w in toks]
    combos=[(''.join(u[:2]),''.join(u[-2:])) for u in U if len(u)>=4]
    cp=Counter(p for p,s in combos); cs=Counter(s for p,s in combos)
    rp=pct_ranks(cp); rs=pct_ranks(cs)
    cc=Counter(combos)
    sing=[c for c,v in cc.items() if v==1]; rep=[c for c,v in cc.items() if v>=2]
    def stat(group):
        if not group: return None
        pr=sorted(rp[p] for p,s in group); sr=sorted(rs[s] for p,s in group)
        med=lambda a: a[len(a)//2]
        top25=sum(1 for p,s in group if rp[p]<=25 and rs[s]<=25)/len(group)*100
        return dict(n=len(group), med_prefix=round(med(pr),1), med_suffix=round(med(sr),1),
                    both_top25=round(top25,2))
    a=stat(sing); b=stat(rep)
    return dict(label=label, tokens=len(toks), combos=len(combos), types=len(cc),
                sing_pct=round(100*len(sing)/len(cc),2),
                singleton=a, repeated=b,
                diff_prefix=round(a['med_prefix']-b['med_prefix'],2),
                diff_suffix=round(a['med_suffix']-b['med_suffix'],2),
                prefix_types=len(cp), suffix_types=len(cs))

zl=load_zl('/downloads/ZL3b-n-7b351ee4.txt')
mz=gut('/downloads/manzoni_1840_clean_D-76233f8f.txt')
da=gut('/downloads/dante_petrocchi_commedia_clean_D-aa74330e.txt')
out=[run(zl,'ZL3b'),run(mz,'Manzoni'),run(da,'Dante')]
for r in out: print(json.dumps(r,ensure_ascii=False))
json.dump(out,open('/downloads/work/verify3.json','w'),ensure_ascii=False,indent=1)
