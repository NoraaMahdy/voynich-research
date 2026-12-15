#!/usr/bin/env python3
"""Section vocabulary: which words belong to which section, and how much is shared core."""
import re, json
from collections import Counter, defaultdict
import numpy as np
src=open('/downloads/ZL3b-n-7b351ee4.txt',encoding='utf-8',errors='replace').read().splitlines()
pages=[]; cur=None
for raw in src:
    m=re.match(r"^<([^>]+)>\s*(.*)$",raw)
    if not m: continue
    tag,body=m.groups(); t=tag.strip()
    if re.match(r"^f\d+[rv]\d*$",t):
        g=lambda k:(re.search(r"\$"+k+r"=([A-Za-z0-9]*)",body).group(1) if re.search(r"\$"+k+r"=([A-Za-z0-9]*)",body) else None)
        cur={'tag':t,'Q':g('Q'),'I':g('I'),'lines':[]}; pages.append(cur); continue
    if cur is None: continue
    if not re.search(r"(?:^|,)(@P0|\+P0)(?:$|,)",tag): continue
    b=re.sub(r"\[([^:\]]*):[^\]]*\]",r"\1",body)
    b=re.sub(r"\{[^}]*\}","",b); b=re.sub(r"<[^>]*>","",b)
    b=re.sub(r"@\d+;?","",b); b=re.sub(r"\d+","",b); b=re.sub(r"[.,\-]"," ",b)
    b=re.sub(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]","",b)
    w=" ".join(b.split()).split()
    if len(w)>=4: cur['lines'].append(w)
pages=[p for p in pages if p['lines']]
byq=defaultdict(set)
for p in pages: byq[p['Q']].add(p['I'])
mixed={q for q,s in byq.items() if len(s)>1}
def wc(sub):
    c=Counter(); n=0
    for p in sub:
        for L in p['lines']:
            for w in L: c[w]+=1; n+=1
    return c,n
allc,alln=wc(pages)
out={'sections':{},'core':{}}
for dom in ('H','B','S','P'):
    ins=[p for p in pages if p['I']==dom]
    outs=[p for p in pages if p['I']!=dom]
    ci,ni=wc(ins); co,no=wc(outs)
    rows=[]
    for w,c in ci.items():
        if c<10: continue
        pi=c/ni; po=(co.get(w,0)+0.5)/(no+1)
        rows.append((pi/po,w,c,round(1000*pi,2),round(1000*po,2)))
    rows.sort(reverse=True)
    out['sections'][dom]=dict(words=ni,pages=len(ins),
        top=[[w,c,ri,ro,round(l,1)] for l,w,c,ri,ro in rows[:12]])
    # same-quire control for the top 8
    ctl=[]
    for l,w,c,ri,ro in rows[:8]:
        a,b2=wc([p for p in pages if p['Q'] in mixed and p['I']==dom])
        cc,dd=wc([p for p in pages if p['Q'] in mixed and p['I']!=dom])
        ctl.append([w,a.get(w,0),b2,cc.get(w,0),dd])
    out['sections'][dom]['control']=ctl
print("== أهم الكلمات في كل قسم (تكرار | لكل ألف في القسم | لكل ألف في باقي المخطوط | الرفع) ==")
for dom in ('H','B','S','P'):
    d=out['sections'][dom]
    print(f"\n{dom}: {d['pages']} صفحة · {d['words']:,} كلمة")
    print("  "+" | ".join(f"{w} ×{c} ({ri}‰/{ro}‰ ×{l})" for w,c,ri,ro,l in d['top'][:8]))
# core vocabulary: words appearing in >=3 of the 4 sections
sec_counts={}
for dom in ('H','B','S','P'):
    c,_=wc([p for p in pages if p['I']==dom]); sec_counts[dom]=c
def present(w): return sum(1 for dom in sec_counts if sec_counts[dom].get(w,0)>=3)
core=sum(1 for w in allc if present(w)>=3)
coretok=sum(allc[w] for w in allc if present(w)>=3)
spec=[w for w in allc if present(w)<=1 and allc[w]>=5]
spectok=sum(allc[w] for w in spec)
print(f"\nكلمات في ٣ أقسام أو أكتر: {core:,} نوع ({100*coretok/alln:.1f}% من الكلمات)")
print(f"كلمات في قسم واحد بس (٥ مرات أو أكتر): {len(spec):,} نوع ({100*spectok/alln:.1f}% من الكلمات)")
out['core']=dict(types=core,share=round(100*coretok/alln,1),spec_types=len(spec),spec_share=round(100*spectok/alln,1))
json.dump(out,open('/downloads/work/verify27.json','w'),ensure_ascii=False,indent=1)
