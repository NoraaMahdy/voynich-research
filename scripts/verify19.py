#!/usr/bin/env python3
"""Control: does a natural text also 'drift' along its length in suffix mix?"""
import sys, json, re
import numpy as np
from collections import Counter
sys.path.insert(0,'/downloads/scripts')
from invariants import su
def sp(a,b):
    a=np.asarray(a,float); b=np.asarray(b,float)
    if len(a)<8 or a.std()==0 or b.std()==0: return float('nan')
    return float(np.corrcoef(np.argsort(np.argsort(a)),np.argsort(np.argsort(b)))[0,1])
def paginate(words,per=170):
    return [words[i:i+per] for i in range(0,len(words)-per+1,per)]
def analyse(name,words,topn=8):
    pgs=paginate(words)
    cnt=Counter()
    for p in pgs:
        for w in p:
            u=su(w)
            if len(u)>=2: cnt[''.join(u[-2:])]+=1
    tops=[k for k,_ in cnt.most_common(topn)]
    series={k:[] for k in tops}
    for p in pgs:
        c=Counter()
        for w in p:
            u=su(w)
            if len(u)>=2: c[''.join(u[-2:])]+=1
        n=sum(c.values()) or 1
        for k in tops: series[k].append(c.get(k,0)/n)
    pos=list(range(len(pgs)))
    res={k:round(sp(pos,series[k]),3) for k in tops}
    print(f"\n{name}: {len(pgs)} pages of 170 words")
    print("  "+"  ".join(f"{k}={v:+.3f}" for k,v in res.items()))
    print(f"  max |rho| = {max(abs(v) for v in res.values()):.3f}")
    return res,len(pgs)
out={}
zl=open('/downloads/ZL3b-n-7b351ee4.txt',encoding='utf-8',errors='replace').read()
w=re.findall(r"[a-z]+",zl.lower())
r,n=analyse('ZL3b (Voynich, raw words)',w); out['ZL3b']=dict(rho=r,pages=n)
mz=open('/downloads/manzoni_1840_clean_A-72b9cfd3.txt',encoding='utf-8',errors='replace').read().lower()
w=[x for x in re.findall(r"[a-zàèéìòù]+",mz)]
r,n=analyse('Manzoni 1840',w); out['Manzoni']=dict(rho=r,pages=n)
dt=open('/downloads/dante_petrocchi_commedia_clean_A-e198a8da.txt',encoding='utf-8',errors='replace').read().lower()
w=[x for x in re.findall(r"[a-zàèéìòù]+",dt)]
r,n=analyse('Dante (Petrocchi)',w); out['Dante']=dict(rho=r,pages=n)
json.dump(out,open('/downloads/work/verify19.json','w'),ensure_ascii=False,indent=1)
