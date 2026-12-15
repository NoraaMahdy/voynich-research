#!/usr/bin/env python3
"""Stratified control for Muse's word x drawing-feature associations: does it survive inside quires?"""
import sys, re, json
from collections import Counter, defaultdict
import math
FEATS=['single_plant','multi_plant','roots','flowers','humans','tubes','stars_circles']
code={}
for line in open('/downloads/codes-2705dcce.txt',encoding='utf-8',errors='replace'):
    p=line.split()
    if len(p)==2 and re.match(r'^f\d+[rv]',p[0]): code[p[0]]=p[1]
pages=[]; cur=None
for raw in open('/downloads/ZL3b-n-7b351ee4.txt',encoding='utf-8',errors='replace').read().splitlines():
    m=re.match(r"^<([^>]+)>\s*(.*)$",raw)
    if not m: continue
    tag,body=m.groups(); t=tag.strip()
    if re.match(r"^f\d+[rv]\d*$",t):
        g=lambda k:(re.search(r"\$"+k+r"=([A-Za-z0-9]*)",body).group(1) if re.search(r"\$"+k+r"=([A-Za-z0-9]*)",body) else None)
        cur={'tag':t,'Q':g('Q'),'words':[]}; pages.append(cur); continue
    if cur is None: continue
    if not re.search(r"(?:^|,)(@P0|\+P0)(?:$|,)",tag): continue
    b=re.sub(r"\[([^:\]]*):[^\]]*\]",r"\1",body)
    b=re.sub(r"\{[^}]*\}","",b); b=re.sub(r"<[^>]*>","",b)
    b=re.sub(r"@\d+;?","",b); b=re.sub(r"\d+","",b); b=re.sub(r"[.,\-]"," ",b)
    b=re.sub(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]","",b)
    w=" ".join(b.split()).split()
    if len(w)>=4: cur['words'].extend(w)
pages=[p for p in pages if p['words'] and p['tag'] in code]
print("pages matched:",len(pages),"of",len(code))
def test(word,feat):
    fi=FEATS.index(feat)
    tot_in=tot_out=0; w_in=w_out=0
    strat_exp=0.0; strat_obs=0; strat_var=0.0
    byq=defaultdict(lambda:[0,0,0,0])  # words_in, words_out, w_in, w_out
    for p in pages:
        has=code[p['tag']][fi]=='1'
        n=len(p['words']); k=sum(1 for x in p['words'] if x==word)
        q=p['Q'] or '?'
        if has: byq[q][0]+=n; byq[q][2]+=k
        else: byq[q][1]+=n; byq[q][3]+=k
        if has: tot_in+=n; w_in+=k
        else: tot_out+=n; w_out+=k
    for q,(ni,no,ki,ko) in byq.items():
        if ni==0 or no==0: continue
        n=ni+no; k=ki+ko
        if n==0: continue
        e=k*ni/n; strat_exp+=e; strat_obs+=ki
        p=k/n; strat_var+=ni*(n-ni)/n*p*(1-p)
    rate_in=1000*w_in/max(tot_in,1); rate_out=1000*w_out/max(tot_out,1)
    z=(strat_obs-strat_exp)/math.sqrt(strat_var) if strat_var>0 else 0.0
    return dict(word=word,feat=feat,rate_in=round(rate_in,2),rate_out=round(rate_out,2),
                raw_ratio=round(rate_in/max(rate_out,1e-9),2),
                strat_obs=strat_obs,strat_exp=round(strat_exp,1),z=round(z,2),
                n_in=tot_in,n_out=tot_out)
rows=[]
for word,feat in [('daiin','single_plant'),('chol','single_plant'),('s','single_plant'),
                  ('daiin','roots'),('chol','roots'),('daiin','flowers'),
                  ('chedy','humans'),('ol','tubes'),('shedy','tubes'),('aiin','stars_circles'),('ar','stars_circles'),
                  ('daiin','stars_circles'),('daiin','humans')]:
    r=test(word,feat); rows.append(r)
    print(f"{word:7s} x {feat:14s} in={r['rate_in']:6.2f}‰ out={r['rate_out']:6.2f}‰ ratio={r['raw_ratio']:5.2f} | داخل الكراسات: obs={r['strat_obs']:4d} exp={r['strat_exp']:6.1f} z={r['z']:+6.2f}")
json.dump(rows,open('/downloads/work/verify40.json','w'),ensure_ascii=False,indent=1)
