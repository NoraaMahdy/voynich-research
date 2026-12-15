#!/usr/bin/env python3
"""Suffix profile per quire: do sections differ in their grammatical endings?"""
import sys, json, re
from collections import Counter, defaultdict
sys.path.insert(0,'/downloads/scripts')
from invariants import su
src=open('/downloads/ZL3b-n-7b351ee4.txt',encoding='utf-8',errors='replace').read()
pages=[]; cur=None
for raw in src.splitlines():
    m=re.match(r"^<([^>]+)>\s*(.*)$",raw)
    if not m: continue
    tag,body=m.groups(); t=tag.strip()
    if re.match(r"^f\d+[rv]\d*$",t):
        cur={'Q':None,'L':None,'lines':[]}
        qq=re.search(r"\$Q=([A-Z])",body); ll=re.search(r"\$L=([AB])",body)
        cur['Q']=qq.group(1) if qq else None; cur['L']=ll.group(1) if ll else None
        pages.append(cur); continue
    if cur is None: continue
    if not re.search(r"(?:^|,)(@P0|\+P0)(?:$|,)",tag): continue
    b=re.sub(r"\[([^:\]]*):[^\]]*\]",r"\1",body)
    b=re.sub(r"\{[^}]*\}","",b); b=re.sub(r"<[^>]*>","",b)
    b=re.sub(r"@\d+;?","",b); b=re.sub(r"\d+","",b); b=re.sub(r"[.,\-]"," ",b)
    b=re.sub(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]","",b)
    w=" ".join(b.split()).split()
    if len(w)>=4: cur['lines'].append(w)
pages=[p for p in pages if p['lines'] and p['Q']]
byq=defaultdict(Counter); langq=defaultdict(set)
for p in pages:
    for L in p['lines']:
        for w in L:
            u=su(w)
            if len(u)>=2:
                byq[p['Q']]['|'.join(u[-2:])]+=1
                if p['L']: langq[p['Q']].add(p['L'])
glob=Counter()
for c in byq.values(): glob.update(c)
N=sum(glob.values())
tops=[s for s,_ in glob.most_common(10)]
print("suffix profile (% of tokens) per quire:")
print("quire lang words  "+" ".join(f"{s:>7s}" for s in tops))
rows={}
for q in sorted(byq):
    c=byq[q]; n=sum(c.values())
    if n<500: continue
    row={s:round(100*c.get(s,0)/n,1) for s in tops}
    rows[q]=dict(lang=''.join(sorted(langq[q])),words=n,prof=row)
    print(f"{q:>5s} {''.join(sorted(langq[q])):>4s} {n:5d}  "+" ".join(f"{row[s]:7.1f}" for s in tops))
print("\nglobal:            "+" ".join(f"{100*glob[s]/N:7.1f}" for s in tops))
json.dump(dict(tops=tops,quires=rows,global_pct={s:round(100*glob[s]/N,1) for s in tops}),
          open('/downloads/work/verify13.json','w'),ensure_ascii=False,indent=1)
