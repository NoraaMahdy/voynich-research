#!/usr/bin/env python3
"""Repetition: repeated word sequences, where they occur, and how they compare to natural text."""
import sys, re, json
import numpy as np
from collections import Counter, defaultdict
src=open('/downloads/ZL3b-n-7b351ee4.txt',encoding='utf-8',errors='replace').read().splitlines()
pages=[]; cur=None
for raw in src:
    m=re.match(r"^<([^>]+)>\s*(.*)$",raw)
    if not m: continue
    tag,body=m.groups(); t=tag.strip()
    if re.match(r"^f\d+[rv]\d*$",t):
        g=lambda k:(re.search(r"\$"+k+r"=([A-Za-z0-9]*)",body).group(1) if re.search(r"\$"+k+r"=([A-Za-z0-9]*)",body) else None)
        cur={'tag':t,'Q':g('Q'),'I':g('I'),'H':g('H'),'lines':[]}; pages.append(cur); continue
    if cur is None: continue
    if not re.search(r"(?:^|,)(@P0|\+P0)(?:$|,)",tag): continue
    b=re.sub(r"\[([^:\]]*):[^\]]*\]",r"\1",body)
    b=re.sub(r"\{[^}]*\}","",b); b=re.sub(r"<[^>]*>","",b)
    b=re.sub(r"@\d+;?","",b); b=re.sub(r"\d+","",b); b=re.sub(r"[.,\-]"," ",b)
    b=re.sub(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]","",b)
    w=" ".join(b.split()).split()
    if len(w)>=4: cur['lines'].append(w)
pages=[p for p in pages if p['lines']]
def ngrams(lines,n):
    out=[]
    for li,L in enumerate(lines):
        for i in range(len(L)-n+1):
            out.append(tuple(L[i:i+n]))
    return out
def stats(seqs,n,label,words=None):
    c=Counter(seqs)
    tot=len(seqs); rep=sum(v for v in c.values() if v>1)
    print(f"{label}: {words or tot} كلمة | {tot} تسلسل {n}-كلمة | أنواع {len(c)} | "
          f"نسبة التسلسلات المتكررة {100*rep/max(tot,1):.1f}% | أعلى تكرار {c.most_common(1)[0][1] if c else 0}")
    return c
wl=[w for p in pages for L in p['lines'] for w in L]
print("== المخطوط ==")
c2=stats([g for p in pages for g in ngrams(p['lines'],2)],2,'2-gram',len(wl))
c3=stats([g for p in pages for g in ngrams(p['lines'],3)],3,'3-gram',len(wl))
c4=stats([g for p in pages for g in ngrams(p['lines'],4)],4,'4-gram',len(wl))
print("\nأكتر 12 تسلسل ثنائي تكررًا (وهل بيرتبط بنوع صفحة):")
where=defaultdict(list)
for p in pages:
    for g in ngrams(p['lines'],2): where[g].append((p['tag'],p['I'],p['Q']))
for g,n in c2.most_common(12):
    locs=where[g]; pages_n=len({x[0] for x in locs}); types=Counter(x[1] for x in locs)
    print(f"  {' '.join(g):<14s} ×{n:<4d} صفحات {pages_n:<3d} أنواع {dict(types)}")
# controls, same word count
N=len(wl)
def load(path):
    t=open(path,encoding='utf-8',errors='replace').read().lower()
    return [x for x in re.findall(r"[a-zàèéìòù']+",t)][:N]
for lab,path in (('مانزوني','/downloads/manzoni_1840_clean_A-72b9cfd3.txt'),('دانتي','/downloads/dante_petrocchi_commedia_clean_A-e198a8da.txt')):
    w=load(path)
    print(f"\n== {lab} (نفس عدد الكلمات) ==")
    stats([tuple(w[i:i+2]) for i in range(len(w)-1)],2,'2-gram',len(w))
    stats([tuple(w[i:i+3]) for i in range(len(w)-2)],3,'3-gram',len(w))
    stats([tuple(w[i:i+4]) for i in range(len(w)-3)],4,'4-gram',len(w))
json.dump({'voy':{'w':len(wl),'c2':len(c2),'c3':len(c3),'c4':len(c4)},
           'top2':[[' '.join(g),n] for g,n in c2.most_common(30)]},
          open('/downloads/work/verify23.json','w'),ensure_ascii=False,indent=1)
