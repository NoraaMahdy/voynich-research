#!/usr/bin/env python3
"""Is the suffix drift real inside each language, or only the A/B split?"""
import sys, json, re
import numpy as np
from collections import Counter
sys.path.insert(0,'/downloads/scripts')
from invariants import su
d=json.load(open('/downloads/work/verify14.json'))
P=d['pages']
CATS=['dy','ol','ey','al','ar']
pos=np.array([p['pos'] for p in P]); X=np.array([p['vec'] for p in P])
Q=[p['Q'] for p in P]; Lg=[p['L'] for p in P]
def sp(a,b):
    a=np.asarray(a,float); b=np.asarray(b,float)
    if len(a)<8 or a.std()==0 or b.std()==0: return float('nan')
    ra=np.argsort(np.argsort(a)); rb=np.argsort(np.argsort(b))
    return float(np.corrcoef(ra,rb)[0,1])
print("Spearman(page position, ending share):")
ALLC={}
for i,k in enumerate(CATS):
    print(f"  {k}: all {sp(pos,X[:,i]):+.3f}  | A-pages {sp(pos[[j for j in range(len(Q)) if Lg[j]=='A']],X[[j for j in range(len(Q)) if Lg[j]=='A'],i]):+.3f}  | B-pages {sp(pos[[j for j in range(len(Q)) if Lg[j]=='B']],X[[j for j in range(len(Q)) if Lg[j]=='B'],i]):+.3f}  | AB {sp(pos[[j for j in range(len(Q)) if Lg[j] not in ('A','B')]],X[[j for j in range(len(Q)) if Lg[j] not in ('A','B')],i]):+.3f}")
# permutation null for the within-language correlations (shuffle positions inside each language)
rng=np.random.default_rng(7)
print("\nnull (1000 shuffles of position inside each language):")
for i,k in enumerate(CATS):
    obs=sp(pos,X[:,i])
    cnt=0; N=1000
    for _ in range(N):
        pp=pos.copy()
        for lang in ('A','B'):
            idx=[j for j in range(len(Q)) if Lg[j]==lang]
            vals=pp[idx].copy(); rng.shuffle(vals); pp[idx]=vals
        if abs(sp(pp,X[:,i]))>=abs(obs): cnt+=1
    print(f"  {k}: obs {obs:+.3f}  p={cnt/N:.3f}")
# same within-language only statistic: average of A and B correlations
def wl(pp,col):
    vals=[]
    for lang in ('A','B'):
        idx=[j for j in range(len(Q)) if Lg[j]==lang]
        vals.append(sp(pp[idx],X[idx,col]))
    return np.nanmean(vals)
RES={}
print("\nwithin-language mean rho and its null:")
for i,k in enumerate(CATS):
    obs=wl(pos,i); cnt=0; N=500
    for _ in range(N):
        pp=pos.copy()
        for lang in ('A','B'):
            idx=[j for j in range(len(Q)) if Lg[j]==lang]
            vals=pp[idx].copy(); rng.shuffle(vals); pp[idx]=vals
        if abs(wl(pp,i))>=abs(obs): cnt+=1
    print(f"  {k}: within-lang rho {obs:+.3f}  p={cnt/N:.3f}")
    RES[k]=dict(rho=round(obs,4),p=round(cnt/N,3))

# recompute per-language rhos for the table
import json as _j
out={}
for i,k in enumerate(CATS):
    d={}
    for lang in ('A','B'):
        idx=[j for j in range(len(Q)) if Lg[j]==lang]
        d[lang]=round(sp(pos[idx],X[idx,i]),3)
    d['all']=round(sp(pos,X[:,i]),3)
    d['within']=RES[k]['rho']; d['p']=RES[k]['p']
    out[k]=d
_j.dump(out,open('/downloads/work/verify15.json','w'),ensure_ascii=False,indent=1)
print('json ok',out)
