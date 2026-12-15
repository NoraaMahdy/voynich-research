#!/usr/bin/env python3
"""Which repeated phrases belong to one section, and which are everywhere?"""
import sys, re, json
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
tok=Counter(); tot=0
for p in pages:
    n=sum(len(L) for L in p['lines']); tok[p['I']]+=n; tot+=n
base={k:v/tot for k,v in tok.items()}
occ=defaultdict(list)
for p in pages:
    for L in p['lines']:
        for i in range(len(L)-1): occ[(L[i],L[i+1])].append(p['I'])
rows=[]
for g,lst in occ.items():
    if len(lst)<8: continue
    c=Counter(lst); dom,dn=c.most_common(1)[0]
    rows.append((len(lst),dom,dn/len(lst),base.get(dom,0),' '.join(g),len(set(lst))))
rows.sort(reverse=True)
print("أعلى 20 تسلسل متكرر: التكرار | النوع الغالب | نسبته داخل التسلسل | نسبته في المخطوط")
for n,dom,share,b,g,np_ in rows[:20]:
    print(f"  {g:<16s} ×{n:<3d}  {dom}  {100*share:5.1f}%  مقابل {100*b:4.1f}% في المخطوط")
top=[r for r in rows[:50]]
conc=[r for r in top if r[3]>0 and r[2]>=2*r[3] and r[0]>=10]
print(f"\nمن أعلى 50 تسلسل متكرر (٨ مرات أو أكتر): {len(conc)} مركزين في نوع واحد بضعف نسبته أو أكتر")
spread=[r for r in top if r[3]>0 and r[2]<1.5*r[3]]
print(f"ومنتشرين على الأنواع: {len(spread)}")
json.dump(dict(rows=[[n,dom,round(share,3),round(b,3),g] for n,dom,share,b,g,_ in rows[:60]],
               concentrated=len(conc),spread=len(spread),top50=len(top),
               base={k:round(v,3) for k,v in base.items()},tokens=dict(tok)),
          open('/downloads/work/verify24.json','w'),ensure_ascii=False,indent=1)
