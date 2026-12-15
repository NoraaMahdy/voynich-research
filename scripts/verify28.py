#!/usr/bin/env python3
"""Section vocabulary, controlled for Currier language."""
import re, json
from collections import Counter, defaultdict
src=open('/downloads/ZL3b-n-7b351ee4.txt',encoding='utf-8',errors='replace').read().splitlines()
pages=[]; cur=None
for raw in src:
    m=re.match(r"^<([^>]+)>\s*(.*)$",raw)
    if not m: continue
    tag,body=m.groups(); t=tag.strip()
    if re.match(r"^f\d+[rv]\d*$",t):
        g=lambda k:(re.search(r"\$"+k+r"=([A-Za-z0-9]*)",body).group(1) if re.search(r"\$"+k+r"=([A-Za-z0-9]*)",body) else None)
        cur={'tag':t,'Q':g('Q'),'I':g('I'),'L':g('L'),'lines':[]}; pages.append(cur); continue
    if cur is None: continue
    if not re.search(r"(?:^|,)(@P0|\+P0)(?:$|,)",tag): continue
    b=re.sub(r"\[([^:\]]*):[^\]]*\]",r"\1",body)
    b=re.sub(r"\{[^}]*\}","",b); b=re.sub(r"<[^>]*>","",b)
    b=re.sub(r"@\d+;?","",b); b=re.sub(r"\d+","",b); b=re.sub(r"[.,\-]"," ",b)
    b=re.sub(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]","",b)
    w=" ".join(b.split()).split()
    if len(w)>=4: cur['lines'].append(w)
pages=[p for p in pages if p['lines']]
def wc(sub):
    c=Counter(); n=0
    for p in sub:
        for L in p['lines']:
            for w in L: c[w]+=1; n+=1
    return c,n
out={}
for Lg,pair in (('A',('H','P')),('B',('B','S'))):
    a,b=pair
    pa=[p for p in pages if p['L']==Lg and p['I']==a]
    pb=[p for p in pages if p['L']==Lg and p['I']==b]
    ca,na=wc(pa); cb,nb=wc(pb)
    print(f"\n== داخل اللغة {Lg}: {a} ({len(pa)} صفحة، {na:,} كلمة) ضد {b} ({len(pb)} صفحة، {nb:,} كلمة) ==")
    rows=[]
    for w,c in ca.items():
        if c<8: continue
        rows.append((c/na/((cb.get(w,0)+0.5)/(nb+1)),w,c,round(1000*c/na,2),round(1000*cb.get(w,0)/nb,2)))
    rows.sort(reverse=True)
    print(f"  كلمات {a} الغالبة: "+" | ".join(f"{w} ({ri}‰/{ro}‰ ×{round(l,1)})" for l,w,c,ri,ro in rows[:8]))
    rows2=[]
    for w,c in cb.items():
        if c<8: continue
        rows2.append((c/nb/((ca.get(w,0)+0.5)/(na+1)),w,c,round(1000*c/nb,2),round(1000*ca.get(w,0)/na,2)))
    rows2.sort(reverse=True)
    print(f"  كلمات {b} الغالبة: "+" | ".join(f"{w} ({ri}‰/{ro}‰ ×{round(l,1)})" for l,w,c,ri,ro in rows2[:8]))
    out[Lg]=dict(a=a,b=b,pages_a=len(pa),pages_b=len(pb),words_a=na,words_b=nb,
                 top_a=[[w,c,ri,ro,round(l,1)] for l,w,c,ri,ro in rows[:10]],
                 top_b=[[w,c,ri,ro,round(l,1)] for l,w,c,ri,ro in rows2[:10]])
json.dump(out,open('/downloads/work/verify28.json','w'),ensure_ascii=False,indent=1)
